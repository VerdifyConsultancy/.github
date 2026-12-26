# VerdifyConsultancy/.github

Source of the [VerdifyConsultancy](https://github.com/VerdifyConsultancy) organization profile on GitHub. GitHub renders [`profile/README.md`](profile/README.md) on the organization's page; a merge to `main` publishes it.

This page is for people who maintain the repository. To learn about Verdify, read the [profile](profile/README.md) or go to [verdify.ai](https://verdify.ai/).

## Purpose and boundaries

- The repository holds one product, the public landing page of the organization, with its guidance and one local check.
- It runs nothing: no service, no build, no package, no GitHub Actions workflow and no release.
- It does not hold the verdify.ai site, the Public Proof Lab site or any client work.
- It must not hold default community health files (issue and pull request templates, `CONTRIBUTING`, `SECURITY`, `CODE_OF_CONDUCT`) or `workflow-templates/`. GitHub offers or applies those from this repository across the organization, and each repository keeps its own.

This root `README.md` appears only on the repository's own page. The organization page shows `profile/README.md`.

## How it works

```mermaid
flowchart LR
  site["verdify.ai: wording, service names, links"] -->|copied by hand| branch["Branch: profile/README.md"]
  branch -->|pull request, squash or rebase| main["main"]
  main -->|rendered by GitHub| page["github.com/VerdifyConsultancy"]
  page -->|links| dest["verdify.ai and lab.verdify.ai"]
```

Nothing keeps the profile and the site in step automatically. When the site changes a service name, a claim or an address, somebody has to change the profile too.

## Files

| Path | What it is |
|---|---|
| [`profile/README.md`](profile/README.md) | The organization profile. The only file shown on the organization page. |
| [`AGENTS.md`](AGENTS.md) | The rules for changing, checking and publishing, for people and coding agents. The authority when this page differs. |
| [`OWNERSHIP.md`](OWNERSHIP.md) | What the repository owns, in short. |
| [`ci/check.sh`](ci/check.sh) | The local check. |
| [`ci/test_check.py`](ci/test_check.py) | Disposable regression fixtures for the check. |
| [`version-register.json`](version-register.json) | The external things the repository relies on, with their versions and support policy. |
| [`.gitignore`](.gitignore) | Keeps `CLAUDE.md` out; agent instructions live in `AGENTS.md` only. |

## Dependencies and consumers

- **Depends on** GitHub's [organization profile feature](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/customizing-your-organizations-profile), and on [verdify.ai](https://verdify.ai/) and [lab.verdify.ai](https://lab.verdify.ai/) as link targets. The site is the source of the wording.
- **Consumers** are the visitors of the organization page. No code reads this repository as a dependency.

## Set up

You need Git, Bash, Python 3 (standard library only) and curl for the local check, and the [GitHub CLI](https://cli.github.com/) (`gh`, signed in) for the verification below. There is no service to configure or start.

```sh
git clone https://github.com/VerdifyConsultancy/.github.git verdify-org-profile
cd verdify-org-profile
```

## Change the profile

1. Take the wording, names and links from the live site. Add no claim that the site does not make.
2. Create a branch and edit `profile/README.md`. Preview it in any Markdown viewer, or on the branch's page at GitHub.
3. Fetch `origin/main` and run the check while the edits are unstaged (below). Review the destinations of links you changed.
4. Stage files by name and read `git diff --cached`. The repository is public for good, so nothing private goes in the files, the commit message, the branch name or the pull request. [`AGENTS.md`](AGENTS.md), "Hazards", has the list.
5. Open a pull request against `main` and merge it by squash or rebase; `main` requires a linear history.

## Check

```sh
git fetch origin
ci/check.sh
```

It exits 0 and prints nothing when all is well. It finds:

- whitespace errors in the branch's committed changes, the index and the worktree, each compared with the merge base of `HEAD` and `origin/main`;
- conflict markers in current tracked and non-ignored new text files, including committed Markdown on a clean checkout;
- an untracked, missing, empty or whitespace-only `profile/README.md`, or one with no HTTP(S) URLs;
- invalid JSON in `version-register.json` (syntax only, not its schema or factual accuracy);
- a tracked `CLAUDE.md` at any depth, even if ignored or deleted from the worktree;
- profile HTTP(S) URLs whose final response is not 200, or whose request fails.

The profile content, conflict markers and links, and the tracked register's JSON syntax, are checked in both the index and worktree: a healthy working copy must not hide a broken staged version. Whitespace checks cover changes since branching from `origin/main`, rather than inherited whitespace already in that base.

The link check extracts simple absolute HTTP(S) URLs from the profile, checks each distinct URL once and runs at most eight requests at a time. Each request has a five-second connection timeout, a twenty-second total timeout and a limit of five redirects. Network failures fail the check. Keep profile URLs unambiguous: use Markdown links or angle-bracket autolinks to separate URLs from sentence punctuation, and percent-encode literal whitespace, brackets or closing parentheses in URLs. Relative links are not checked. The unused YAML parse step has been removed; `yq` is not needed.

It exits 0 silently on a healthy clean checkout too. It needs `origin/main` locally and does not fetch it for you. There is no automatic check on a pull request and no required one, so running the check and reviewing the diff remain the gate.

Run the regression suite (temporary Git repositories and a local HTTP server; no external network):

```sh
python3 ci/test_check.py
```

For a visible link-status list during publication verification:

```sh
grep -oE 'https?://[^] )]+' profile/README.md | sort -u |
  xargs -P 8 -I{} curl -q -sL --connect-timeout 5 --max-time 20 --max-redirs 5 -o /dev/null -w '%{http_code} %{url_effective}\n' {}
```

Every line must begin with `200`. That does not prove that a page still holds what the profile says about it, and a page that forwards to another one answers 200 too, so open the links you changed.

## Publish and verify

The merge is the whole deployment. Afterwards, compare the published file with `main`; the two hashes must be equal:

```sh
git fetch origin
git rev-parse origin/main:profile/README.md
gh api repos/VerdifyConsultancy/.github/contents/profile/README.md --jq .sha
```

Then open <https://github.com/VerdifyConsultancy> and read the page.

## Troubleshooting

| Symptom | What to look at |
|---|---|
| The organization page shows old text | Compare the hashes above. If they are equal, reload without the cache; GitHub renders the page. |
| The organization page shows no profile | The repository must be public and named `.github`, and the file must be at `profile/README.md`. |
| A link does not answer 200 | Look for the page's new address on [verdify.ai](https://verdify.ai/) and correct the profile. |
| `ci/check.sh` cannot resolve `origin/main` | Run `git fetch origin`; the check requires that comparison ref. |
| A link check times out | Check connectivity and the destination, then rerun. A timeout fails the check rather than skipping the URL. |
| A whitespace error is still reported after editing the file | The index or branch commit may still contain it. The check examines all three states against the merge base with `origin/main`. |

## Monitoring

The repository has no telemetry or alert of its own. The link test above finds a broken link when somebody runs it. Outdated wording is found only by comparing the profile with [verdify.ai](https://verdify.ai/).

## Roll back and recover

- **Undo a change:** `git revert <commit>` on a branch, then a pull request and a merge. The old page is back when the merge is published.
- **Recover the repository:** GitHub holds the main copy, and every full clone holds the complete history. Pushing a clone's `main` to a new public repository named `.github` in the organization restores the page. An organization owner has to set the branch protection, secret scanning and push protection again. Neither the revert nor this recovery has been tried.

## Ownership and help

The maintainers of the VerdifyConsultancy organization own this repository; organization owners manage its settings and branch protection. [`OWNERSHIP.md`](OWNERSHIP.md) has the scope and [`AGENTS.md`](AGENTS.md) the full rules.

Not on the team and found a mistake? [Open an issue](https://github.com/VerdifyConsultancy/.github/issues). Maintainers follow "Track work" in [`AGENTS.md`](AGENTS.md). To talk to Verdify about work, use [the site](https://verdify.ai/book-a-fit-call/). Greenhouse claims and the lab site belong to [jvallery/verdify-platform](https://github.com/jvallery/verdify-platform).
