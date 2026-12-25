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
| [`version-register.json`](version-register.json) | The external things the repository relies on, with their versions and support policy. |
| [`.gitignore`](.gitignore) | Keeps `CLAUDE.md` out; agent instructions live in `AGENTS.md` only. |

## Dependencies and consumers

- **Depends on** GitHub's [organization profile feature](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/customizing-your-organizations-profile), and on [verdify.ai](https://verdify.ai/) and [lab.verdify.ai](https://lab.verdify.ai/) as link targets. The site is the source of the wording.
- **Consumers** are the visitors of the organization page. No code reads this repository as a dependency.

## Set up

You need `git`, `bash`, `grep`, `find`, `xargs` and [`yq`](https://github.com/mikefarah/yq) (the Go version by mikefarah) for the local check, and `curl` and the [GitHub CLI](https://cli.github.com/) (`gh`, signed in) for the verification below. There is nothing to configure, install or start.

```sh
git clone https://github.com/VerdifyConsultancy/.github.git verdify-org-profile
cd verdify-org-profile
```

## Change the profile

1. Take the wording, names and links from the live site. Add no claim that the site does not make.
2. Create a branch and edit `profile/README.md`. Preview it in any Markdown viewer, or on the branch's page at GitHub.
3. Run the check while the edits are unstaged, then test the links (both below).
4. Stage files by name and read `git diff --cached`. The repository is public for good, so nothing private goes in the files, the commit message, the branch name or the pull request. [`AGENTS.md`](AGENTS.md), "Hazards", has the list.
5. Open a pull request against `main` and merge it by squash or rebase; `main` requires a linear history.

## Check

```sh
ci/check.sh
```

It exits 0 and prints nothing when all is well. It finds:

- whitespace errors and conflict markers in the **unstaged** diff of tracked files, Markdown included;
- conflict markers in any other file than Markdown, also when committed;
- YAML files that do not parse (there are none today).

It does not check the text or links of the profile, and it passes an emptied or deleted one. There is no automatic check on a pull request and no required one, so the review of the diff and the link test are the gate:

```sh
grep -oE 'https?://[^] )]+' profile/README.md | sort -u |
  xargs -P 8 -I{} curl -sL --max-time 20 -o /dev/null -w '%{http_code} %{url_effective}\n' {}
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
| `ci/check.sh` says `xargs: yq: No such file or directory` | Install `yq`. This can happen only once a YAML file exists. |
| `ci/check.sh` finds nothing although a file has whitespace errors | The edit is staged or committed. Use `git diff --cached --check`, or `git diff --check origin/main...HEAD`. |

## Monitoring

The repository has no telemetry or alert of its own. The link test above finds a broken link when somebody runs it. Outdated wording is found only by comparing the profile with [verdify.ai](https://verdify.ai/).

## Roll back and recover

- **Undo a change:** `git revert <commit>` on a branch, then a pull request and a merge. The old page is back when the merge is published.
- **Recover the repository:** GitHub holds the main copy, and every full clone holds the complete history. Pushing a clone's `main` to a new public repository named `.github` in the organization restores the page. An organization owner has to set the branch protection, secret scanning and push protection again. Neither the revert nor this recovery has been tried.

## Ownership and help

The maintainers of the VerdifyConsultancy organization own this repository; organization owners manage its settings and branch protection. [`OWNERSHIP.md`](OWNERSHIP.md) has the scope and [`AGENTS.md`](AGENTS.md) the full rules.

Not on the team and found a mistake? [Open an issue](https://github.com/VerdifyConsultancy/.github/issues). Maintainers follow "Track work" in [`AGENTS.md`](AGENTS.md). To talk to Verdify about work, use [the site](https://verdify.ai/book-a-fit-call/). Greenhouse claims and the lab site belong to [jvallery/verdify-platform](https://github.com/jvallery/verdify-platform).
