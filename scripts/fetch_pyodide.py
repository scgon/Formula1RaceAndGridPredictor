"""Download Pyodide (Python for the browser) for the site's custom race page.

    python scripts/fetch_pyodide.py     # into site/pyodide/v<version>/, ~40 MB

The page runs the custom-race pipeline in the visitor's browser. The site
serves Pyodide itself, so no visitor's browser contacts another host. Every
file is checked against a SHA-256: the core files against CORE below, the
packages against Pyodide's own lock file, which CORE covers. Files that are
already there and intact are not downloaded again.

To update: change VERSION here and in site/custom-worker.js, and CORE to the
hashes of the files in the npm package `pyodide` of that version.
"""

import hashlib
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERSION = "314.0.8"
SOURCE = f"https://cdn.jsdelivr.net/pyodide/v{VERSION}/full/"
TARGET = Path(__file__).resolve().parent.parent / "site" / "pyodide" / f"v{VERSION}"
PACKAGES = ("pandas", "scikit-learn")  # with everything they depend on
LOCK = "pyodide-lock.json"
CORE = {
    LOCK: "5dc2fc119108bc148c7457dc86e7675b5c87e1cafd420b9c34c1eaef7b36c010",
    "pyodide.mjs": "1bb8cc14f9405aaa7cd4e00c12edd0a8539de9cc026618d6ee5a9663f367dc70",
    "pyodide.asm.mjs": "22514b8be6980e28a02c8b1d6387ce8dfe666fc4edf8d547cff5dce29ff4d972",
    "pyodide.asm.wasm": "e14d49ceca9b4a0e274ea918f3a898de2d3880b6e5573a6cfe1a2267ecc70329",
    "python_stdlib.zip": "2bd3394a145bfbbe5bbc9d9d6ab9136abbb986c6fef6c142b3a2962227aa5c28",
}
ATTEMPTS = 3


def package_files(lock, packages=PACKAGES):
    """{file name: sha256} of the packages and all their dependencies."""
    files, todo, seen = {}, [name.lower() for name in packages], set()
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        package = lock["packages"][name]
        files[package["file_name"]] = package["sha256"]
        todo += [dependency.lower() for dependency in package["depends"]]
    return files


def fetch(name, sha256):
    """Put one verified file in TARGET; returns the bytes downloaded."""
    path = TARGET / name
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == sha256:
        return 0
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(SOURCE + name, timeout=60) as response:
                content = response.read()
            break
        except OSError:
            if attempt == ATTEMPTS:
                raise
            time.sleep(5 * attempt)
    if hashlib.sha256(content).hexdigest() != sha256:
        raise ValueError(f"{name}: the download does not match its SHA-256")
    tmp = path.with_name(name + ".tmp")
    tmp.write_bytes(content)
    tmp.replace(path)
    return len(content)


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    loaded = fetch(LOCK, CORE[LOCK])
    files = {**CORE, **package_files(json.loads((TARGET / LOCK).read_text(encoding="utf-8")))}
    with ThreadPoolExecutor(4) as pool:
        loaded += sum(pool.map(fetch, files, files.values()))
    print(f"Pyodide {VERSION}: {len(files)} files in {TARGET}, {loaded / 1e6:.1f} MB downloaded")


if __name__ == "__main__":
    sys.exit(main())
