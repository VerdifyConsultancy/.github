#!/usr/bin/env bash
# Local profile check: branch/index/worktree whitespace against origin/main,
# conflict markers, profile content and links, JSON syntax, forbidden agent files.
# Needs bash, git, Python 3 and curl. Link requests follow at most five redirects,
# connect within five seconds and finish within twenty seconds each.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git rev-parse --verify origin/main >/dev/null
git diff --check origin/main HEAD
git diff --cached --check origin/main
git diff --check origin/main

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

profile = Path("profile/README.md")
if not profile.is_file() or not profile.read_text().strip():
    fail("profile/README.md must exist and contain text")


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


try:
    json.loads(Path("version-register.json").read_text(), parse_constant=invalid_constant)
except (OSError, ValueError) as error:
    fail(f"version-register.json: {error}")

# The profile uses simple absolute HTTP(S) URLs (inline/reference links,
# autolinks and HTML attributes); check each distinct URL once.
urls = sorted(set(re.findall(r'https?://[^\s<>"\[\])]+', profile.read_text())))
if not urls:
    fail("profile/README.md must contain an HTTP(S) link")


def check_link(url):
    result = subprocess.run(
        ["curl", "-q", "--silent", "--show-error", "--location",
         "--proto", "=http,https", "--proto-redir", "=http,https",
         "--connect-timeout", "5", "--max-time", "20", "--max-redirs", "5",
         "--output", "/dev/null", "--write-out", "%{http_code}", "--url", url],
        capture_output=True, text=True, timeout=25,
    )
    if result.returncode or result.stdout != "200":
        return f"{url}: expected HTTP 200, got {result.stdout or 'no response'} {result.stderr.strip()}"


with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    errors = [error for error in pool.map(check_link, urls) if error]
if errors:
    fail("\n".join(errors))
PY
