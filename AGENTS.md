# VerdifyConsultancy/.github

Source of the VerdifyConsultancy organization profile: GitHub renders `profile/README.md` at https://github.com/VerdifyConsultancy. The repository is public and runs nothing; a merge to `main` is the whole release.

`AGENTS.md` is the one agent instruction file here. Do not add a `CLAUDE.md` at any depth (`.gitignore` refuses it).

## This repository

- It owns `profile/README.md`, the public landing page of the organization. [`OWNERSHIP.md`](OWNERSHIP.md) lists the items.
- `ci/check.sh` is a local check. The repository has no GitHub Actions workflows and no required check.

## Track work

- The maintainers track work on this repository in its list on their task board, https://tasks.vallery.net/projects/148 (sign-in needed). That list is the system of record. Do not open a GitHub issue for this work.
- Without access to the board, write on the pull request.
- People outside the team may still open GitHub issues; answer those on GitHub. Nothing from a task, its link included, belongs in this repository or on its GitHub pages.

## Change, check and publish

- Take wording, service names and links from the live site, https://verdify.ai. Do not write new marketing copy here, and never add a claim the site does not make.
- Work on a branch and open a pull request against `main`; `main` requires linear history, so merge by squash or rebase. Revert and merge to undo a change.
- Run `ci/check.sh` before staging and committing, with a fetched `origin/main`. It checks branch, index and worktree whitespace against the merge base with that ref; scans tracked and non-ignored new text files for conflict markers, Markdown included; requires a tracked, nonempty profile with HTTP(S) links; parses tracked `version-register.json`; and rejects any tracked `CLAUDE.md`. Profile content and links and register syntax are checked in both the index and worktree. Each distinct profile URL must return HTTP 200 after at most five redirects, with a five-second connection timeout and a twenty-second request timeout. It needs Bash, Git, Python 3 and curl; it does not parse YAML. Run `python3 ci/test_check.py` for regression fixtures. Review the profile diff and changed link destinations for wording and meaning too.
- Prove it live: `gh api repos/VerdifyConsultancy/.github/contents/profile/README.md --jq .sha` equals `git rev-parse origin/main:profile/README.md`, the page at https://github.com/VerdifyConsultancy renders, and every profile link returns 200 from `curl -sL -o /dev/null -w '%{http_code}\n' <url>`.

## Hazards

- The repository is public: every commit, commit message, branch and pull request is readable by anyone, for good, and a scanner reads branch history. Add no internal hostnames, IP addresses, credentials, client names or absolute workstation paths (nothing that starts with a home or volume directory). Stage files by name and read `git diff --cached` before committing.
- GitHub applies some files in this repository to every repository in the organization that lacks its own: `workflow-templates/` and the default community health files (issue and pull request templates, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT). Add none of them here; each repository keeps its own.
- The profile makes public claims about Verdify's services and the Public Proof Lab. Keep them consistent with the live site.

## Neighbours

- The verdify.ai site is the source of the profile's wording and links.
- Verdify Lab (https://lab.verdify.ai) and its greenhouse claims: [jvallery/verdify-platform](https://github.com/jvallery/verdify-platform).
- Organization settings and branch protection are managed by the organization owners.
