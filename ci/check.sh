#!/usr/bin/env bash
# Local profile check: branch/index/worktree whitespace since branching from main,
# conflict markers, profile content and links, JSON syntax, forbidden agent files.
# Needs bash, git, Python 3 and curl. Link requests follow at most five redirects,
# connect within five seconds and finish within twenty seconds each.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
base=$(git merge-base origin/main HEAD)
git diff --check "$base" HEAD
git diff --cached --check "$base"
git diff --check "$base"

python3 - <<'PY'
import concurrent.futures
import json
from pathlib import Path
import re
import subprocess
import sys


def fail(message):
    sys.exit(message)


def git_paths(*args):
    result = subprocess.check_output(["git", "ls-files", "-z", *args])
    return [Path(name.decode()) for name in result.split(b"\0") if name]


tracked = git_paths()
if any(path.name == "CLAUDE.md" for path in tracked):
    fail("CLAUDE.md must not be tracked; use AGENTS.md")

# Scan current tracked and non-ignored new text files, including Markdown.
for path in sorted(set(tracked + git_paths("--others", "--exclude-standard"))):
    if not path.is_file():
        continue
    content = path.read_bytes()
    if b"\0" not in content and re.search(
        rb"^(?:<{7}|={7}\r?$|>{7}|\|{7})", content, re.MULTILINE
    ):
        fail(f"{path}: conflict markers found")

def invalid_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def versions(name):
    path = Path(name)
    if path not in tracked:
        fail(f"{name} must be tracked")
    if not path.is_file():
        fail(f"{name} must exist and contain text")
    index = subprocess.check_output(["git", "show", f":{name}"]).decode()
    return [("index", index), ("worktree", path.read_text())]


for state, content in versions("version-register.json"):
    try:
        json.loads(content, parse_constant=invalid_constant)
    except ValueError as error:
        fail(f"version-register.json: {state}: {error}")

# The profile uses simple absolute HTTP(S) URLs (inline/reference links,
# autolinks and double-quoted HTML attributes); check each distinct URL once.
urls = set()
for state, content in versions("profile/README.md"):
    if not content.strip():
        fail(f"profile/README.md must exist and contain text ({state})")
    if re.search(r"^(?:<{7}|={7}\r?$|>{7}|\|{7})", content, re.MULTILINE):
        fail(f"profile/README.md: {state}: conflict markers found")
    links = re.findall(r'https?://[^\s<>"\[\])]+', content)
    if not links:
        fail(f"profile/README.md must contain an HTTP(S) link ({state})")
    urls.update(links)


def check_link(url):
    result = subprocess.run(
        ["curl", "-q", "--globoff", "--silent", "--show-error", "--location",
         "--proto", "=http,https", "--proto-redir", "=http,https",
         "--connect-timeout", "5", "--max-time", "20", "--max-redirs", "5",
         "--output", "/dev/null", "--write-out", "%{http_code}", "--url", url],
        capture_output=True, text=True, timeout=25,
    )
    if result.returncode or result.stdout != "200":
        return f"{url}: expected HTTP 200, got {result.stdout or 'no response'} {result.stderr.strip()}"


with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    errors = [error for error in pool.map(check_link, sorted(urls)) if error]
if errors:
    fail("\n".join(errors))
PY
