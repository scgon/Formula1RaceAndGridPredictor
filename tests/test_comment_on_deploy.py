"""Offline tests for the deploy comments: a real git repository in tmp_path
and a GitHub that keeps its pull requests and comments in lists."""

import subprocess
from pathlib import Path

import pytest

import comment_on_deploy as script

WORKFLOW = Path(__file__).resolve().parent.parent / ".github/workflows/refresh-data.yml"


class GitHub:
    """The repository, its pull requests and their comments."""

    def __init__(self, path):
        self.path, self.pulls, self.comments, self.refuse = path, [], [], set()
        self.git("init", "-q", "-b", "main")
        self.commit("start")

    def git(self, *arguments):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", *arguments],
            cwd=self.path, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def merge(self, number, merged=True):
        """Pull request `number`, merged as the branch's next commit."""
        self.pulls.append({
            "number": number, "merge_commit_sha": self.commit(f"#{number}"),
            "merged_at": f"2026-12-30T00:{number:02}:00Z" if merged else None})
        return self.pulls[-1]["merge_commit_sha"]

    def add_script(self):
        (self.path / "scripts").mkdir()
        (self.path / script.SELF).write_text("")
        self.git("add", ".")

    def write(self, pull, body, login=script.BOT):
        self.comments.append({
            "id": 100 + len(self.comments), "body": body, "user": {"login": login},
            "issue_url": f"https://api.github.com/repos/o/r/issues/{pull}"})

    def api(self, path, method="GET", body=None):
        path = path.removeprefix("repos/o/r/")
        if method == "GET":
            # newest update first, as GitHub sorts them
            return self.pulls[::-1] if path.startswith("pulls") else list(self.comments)
        number = int(path.split("/")[1 if method == "POST" else 2])
        if number in self.refuse:
            raise subprocess.CalledProcessError(1, "gh")
        if method == "POST":
            self.write(number, body["body"])
        else:
            next(c for c in self.comments if c["id"] == number)["body"] = body["body"]

    def kinds(self):
        """[(pull request, "live" / "failed" / "fixed")] in posting order."""
        names = {script.LIVE: "live", script.FAILED: "failed", script.FIXED: "fixed"}
        return [(int(c["issue_url"].rsplit("/", 1)[1]), names[c["body"].splitlines()[0]])
                for c in self.comments if c["user"]["login"] == script.BOT]


@pytest.fixture
def github(tmp_path, monkeypatch):
    """Pull requests 1 and 2 are older than the script, 3 adds it."""
    hub = GitHub(tmp_path)
    hub.merge(1)
    hub.merge(2)
    hub.add_script()
    hub.merge(3)
    monkeypatch.setattr(script, "ROOT", tmp_path)
    monkeypatch.setattr(script, "api", hub.api)
    monkeypatch.setattr("sys.argv", ["comment_on_deploy.py"])
    for name, value in {"GITHUB_REPOSITORY": "o/r", "GITHUB_REF_NAME": "main",
                        "GITHUB_RUN_ID": "7", "GITHUB_SHA": hub.pulls[0]["merge_commit_sha"],
                        "GITHUB_SERVER_URL": "https://github.com"}.items():
        monkeypatch.setenv(name, value)

    def run(commit=None, export="success", deploy="success", deployed="success"):
        for name, value in {"EXPORT_RESULT": export, "DEPLOY_RESULT": deploy, "DEPLOYED": deployed,
                            "EXPORTED_COMMIT": hub.git("rev-parse", "HEAD") if commit is None else commit}.items():
            monkeypatch.setenv(name, value)
        return script.main()

    hub.run = run
    hub.fail_export = lambda commit=None: run(commit, "failure", "skipped", "")
    hub.fail_deploy = lambda commit=None: run(commit, "success", "failure", "failure")
    return hub


@pytest.mark.parametrize("results, expected", [
    (("success", "success", "success"), "live"),
    (("success", "failure", "success"), "live"),  # published, then a later step failed
    (("failure", "skipped", ""), "export"),
    (("cancelled", "skipped", ""), "export"),  # out of time
    (("success", "failure", "failure"), "deploy"),
    (("success", "failure", "skipped"), "deploy"),  # an earlier step failed
    (("success", "success", "skipped"), None),  # no Cloudflare secrets
    (("skipped", "skipped", ""), None),
])
def test_outcome(results, expected):
    assert script.outcome(*results) == expected


def test_only_the_pull_request_that_adds_the_script_is_announced_first(github):
    assert github.run() == 0
    assert github.kinds() == [(3, "live")]
    assert script.SITE in github.comments[0]["body"]
    assert "https://github.com/o/r/actions/runs/7" in github.comments[0]["body"]


def test_scheduled_deploys_stay_quiet(github):
    github.run()
    github.commit("Refresh bundled season data [skip ci]")
    github.run()
    github.run()
    assert github.kinds() == [(3, "live")]


def test_one_deploy_announces_all_it_contains_and_nothing_later(github):
    github.run()
    github.merge(4)
    exported = github.merge(5)
    github.merge(6)  # merged while the export ran
    github.merge(7, merged=False)
    github.run(exported)
    assert github.kinds() == [(3, "live"), (4, "live"), (5, "live")]
    github.run()
    assert github.kinds()[3:] == [(6, "live")]


def test_a_lasting_failure_is_reported_once_then_marked_fixed(github):
    github.run()
    github.merge(4)
    github.fail_export()
    github.commit("Refresh bundled season data [skip ci]")
    github.fail_deploy()
    assert github.kinds() == [(3, "live"), (4, "failed")]
    assert "isn't live yet" in github.comments[1]["body"]
    assert "exporting the predictions" in github.comments[1]["body"]
    github.run()
    assert github.kinds() == [(3, "live"), (4, "fixed"), (4, "live")]
    assert "**Fixed:**" in github.comments[1]["body"]
    github.run()
    assert len(github.comments) == 3


def test_a_failure_with_nothing_new_goes_to_the_newest_live_one(github):
    github.run()
    github.fail_deploy()
    github.fail_deploy()
    assert github.kinds() == [(3, "live"), (3, "failed")]
    assert "was already live" in github.comments[1]["body"]
    github.run()
    github.fail_deploy()  # broken again: news again
    assert github.kinds() == [(3, "live"), (3, "fixed"), (3, "failed")]


def test_a_fix_that_fails_too_gets_its_own_comment(github):
    github.fail_export()
    github.merge(4)
    github.fail_export()
    assert github.kinds() == [(3, "failed"), (4, "failed")]
    github.run()
    assert github.kinds() == [(3, "fixed"), (4, "fixed"), (3, "live"), (4, "live")]


def test_an_export_without_a_commit_falls_back_to_the_run_s_own(github):
    github.fail_export("")
    assert github.kinds() == [(1, "failed")]


def test_other_people_s_markers_do_not_count(github):
    github.write(3, script.LIVE, login="someone")
    github.run()
    assert github.kinds() == [(3, "live")]


def test_nothing_deployed_asks_github_nothing(github, monkeypatch):
    monkeypatch.setattr(script, "api", None)
    assert github.run(deployed="skipped") == 0


def test_a_refused_comment_does_not_stop_the_others_and_is_retried(github):
    github.merge(4)
    github.refuse.add(3)
    assert github.run() == 1
    assert github.kinds() == [(4, "live")]
    github.refuse.clear()
    assert github.run() == 0
    assert github.kinds() == [(4, "live"), (3, "live")]


def test_dry_run_posts_nothing(github, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["comment_on_deploy.py", "--dry-run"])
    assert github.run() == 0
    assert github.comments == []
    assert "This pull request is live" in capsys.readouterr().out


def test_the_job_is_harmless_to_the_deploy():
    job = WORKFLOW.read_text().split("\n  comment:\n")[1]
    assert "continue-on-error: true" in job
    assert "CLOUDFLARE" not in job and "secrets." not in job
    assert [line.split("#")[0].strip() for line in job.splitlines() if ": write" in line] \
        == ["pull-requests: write"]
    for name in ("EXPORT_RESULT", "DEPLOY_RESULT", "DEPLOYED", "EXPORTED_COMMIT", "GH_TOKEN"):
        assert f"{name}: ${{{{" in job
