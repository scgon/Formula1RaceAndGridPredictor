"""Comment on pull requests when the site deploys, or fails to.

    python3 scripts/comment_on_deploy.py            # run by the comment job
    python3 scripts/comment_on_deploy.py --dry-run  # print instead of posting

The comment job in .github/workflows/refresh-data.yml runs this after every
deploy, the six-hourly ones included. It posts only when there is news:

- After a deploy, every merged pull request that is in it for the first time
  gets one comment. What counts is the commit the export checked out, not the
  one that started the run: a run can be replaced by a newer one, and changes
  to data/ alone start none, so a pull request often goes live in a later run.
- After a failure, the newest merged pull request in that commit gets one,
  whether the pull request caused it or not. It is not repeated while the
  site stays broken, but a newer pull request that fails to go live gets its
  own. The next deploy that works marks it as fixed, by editing it.

A failed deploy is one where the export or the deploy job failed or ran out
of time. A failed refresh is not: the site still deploys, with the data there
is. Nor is a deploy skipped for want of the Cloudflare secrets.

There is no state besides the comments, which carry a hidden MARKER line.
Pull requests merged before this file existed never get a "live" comment.

Standard library, git and the GitHub CLI only, so the job installs nothing.
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = "scripts/comment_on_deploy.py"
SITE = "https://f1-predictions.scgon.workers.dev"
BOT = "github-actions[bot]"  # anyone can write a marker; only the bot's count
MARKER = "<!-- site-deploy: {} -->"
LIVE, FAILED, FIXED = (MARKER.format(kind) for kind in ("live", "failed", "fixed"))
BROKEN = ("failure", "cancelled")  # cancelled: the job ran out of time
STAGES = {"export": "exporting the predictions", "deploy": "publishing to Cloudflare"}


def api(path, method="GET", body=None):
    """The answer of a GitHub API call; a GET returns the items of all pages."""
    command = ["gh", "api", "--method", method, path]
    command += ["--paginate", "--slurp"] if body is None else ["--input", "-"]
    result = subprocess.run(command, input=body and json.dumps(body), text=True,
                            stdout=subprocess.PIPE, check=True)
    answer = json.loads(result.stdout)
    return [item for page in answer for item in page] if body is None else answer


def git_ok(*arguments):
    return subprocess.run(["git", *arguments], cwd=ROOT,
                          stderr=subprocess.DEVNULL).returncode == 0


def outcome(export, deploy, deployed):
    """"live", the stage that failed, or None when nothing was deployed.

    `export` and `deploy` are job results, `deployed` the deploy step's
    outcome: a deploy job without the secrets succeeds but skips that step."""
    if deployed == "success":
        return "live"
    if export in BROKEN:
        return "export"
    return "deploy" if deploy in BROKEN else None


def merged_pulls(repo, branch, commit):
    """The latest pull requests that `commit` contains, oldest merge first."""
    pulls = api(f"repos/{repo}/pulls?state=closed&base={branch}"
                "&sort=updated&direction=desc&per_page=100")
    merged = [pull for pull in pulls if pull["merged_at"]
              and git_ok("merge-base", "--is-ancestor", pull["merge_commit_sha"], commit)]
    return sorted(merged, key=lambda pull: pull["merged_at"])


def bot_comments(repo, since):
    """This script's comments since then: [{id, pull, body}]."""
    comments = api(f"repos/{repo}/issues/comments?since={since}&per_page=100")
    return [{"id": comment["id"], "body": comment["body"],
             "pull": int(comment["issue_url"].rsplit("/", 1)[1])}
            for comment in comments
            if comment["user"] and comment["user"]["login"] == BOT
            and comment["body"].startswith((LIVE, FAILED, FIXED))]


def live_body(commit, run, now):
    return (f"{LIVE}\nThis pull request is live on {SITE}\n\n"
            f"Deployed {now} from {commit[:7]} ([run]({run})).")


def failed_body(stage, was_live, run, now):
    effect = ("This pull request was already live, so it may not be the cause."
              if was_live else "This pull request isn't live yet.")
    return (f"{FAILED}\n**The site failed to deploy.** {effect} "
            "Visitors still see the last version that worked.\n\n"
            f"It stopped while {STAGES[stage]}, {now} ([run]({run})). The next "
            "scheduled run tries again. You won't get another comment here "
            "while it stays broken.")


def fixed_body(body, run, now):
    return f"{body.replace(FAILED, FIXED)}\n\n**Fixed:** the site deployed again {now} ([run]({run}))."


def plan(result, pulls, comments, commit, run, now):
    """What to write: [(method, "issues/...", body)]."""
    live = {comment["pull"] for comment in comments if comment["body"].startswith(LIVE)}
    waiting = [pull["number"] for pull in pulls if pull["number"] not in live
               and git_ok("cat-file", "-e", f"{pull['merge_commit_sha']}:{SELF}")]
    broken = [comment for comment in comments if comment["body"].startswith(FAILED)]
    if result == "live":
        return ([("POST", f"issues/{number}/comments", live_body(commit, run, now))
                 for number in waiting]
                + [("PATCH", f"issues/comments/{comment['id']}",
                    fixed_body(comment["body"], run, now)) for comment in broken])
    if not pulls:
        return []
    newest = pulls[-1]["number"]
    if newest in {comment["pull"] for comment in broken}:
        return []
    return [("POST", f"issues/{newest}/comments",
             failed_body(result, newest not in waiting, run, now))]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true",
                        help="print the comments instead of posting them")
    dry_run = parser.parse_args().dry_run
    env = os.environ
    result = outcome(env.get("EXPORT_RESULT"), env.get("DEPLOY_RESULT"), env.get("DEPLOYED"))
    if result is None:
        print("Nothing was deployed and nothing failed: no comment")
        return 0
    repo = env["GITHUB_REPOSITORY"]
    # an export that failed before its checkout names no commit
    commit = env.get("EXPORTED_COMMIT") or env["GITHUB_SHA"]
    run = f"{env.get('GITHUB_SERVER_URL', 'https://github.com')}/{repo}/actions/runs/{env['GITHUB_RUN_ID']}"
    now = f"{datetime.now(timezone.utc):on %b %d at %H:%M UTC}"

    pulls = merged_pulls(repo, env.get("GITHUB_REF_NAME", "main"), commit)
    comments = bot_comments(repo, pulls[0]["merged_at"]) if pulls else []
    writes = plan(result, pulls, comments, commit, run, now)
    print(f"{result} at {commit[:7]}: {len(writes)} comment(s) to write")
    failures = 0
    for method, path, body in writes:
        print(f"{method} {path}" + (f"\n{body}\n" if dry_run else ""))
        if dry_run:
            continue
        try:
            api(f"repos/{repo}/{path}", method, {"body": body})
        except subprocess.CalledProcessError as error:  # gh printed why
            print(f"::warning::{method} {path} failed ({error.returncode})")
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
