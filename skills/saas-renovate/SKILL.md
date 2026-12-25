---
name: saas-renovate
description: Use when an agent needs to run or review Renovate - validate renovate.json, dry-run a repository, inspect Renovate pull requests, use the renovate CLI or GitHub API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Renovate

Renovate keeps dependencies up to date by opening pull requests. The `renovate` CLI runs the same engine self-hosted, `renovate-config-validator` checks configuration, and the Mend Renovate App runs it on GitHub. A repository token is the credential.

## When to use

- Validate `renovate.json` or a shared preset before merging a config change.
- Dry-run Renovate against a repository or the local filesystem to preview updates.
- Inspect open Renovate pull requests, their branches and their CI status.
- Not for: auto-merging major updates without approval, changing organization-wide settings, or running Renovate with an admin token.

## Preconditions

- Credentials come from `RENOVATE_TOKEN` or `GITHUB_TOKEN` in the environment; never print, echo or log the token.
- Confirm the config and version first: `npx --yes --package renovate -- renovate --version` and `renovate-config-validator --strict`.
- Least privilege: use a repository-scoped token with read access and pull-request write only; never use an organization admin token.
- CLI: Renovate CLI (`npx --yes --package renovate -- renovate ...`). API: Renovate has no hosted REST API; use the GitHub REST API to read Renovate pull requests and config.

## Commands

### CLI

```bash
npx --yes --package renovate -- renovate --version
npx --yes --package renovate -- renovate-config-validator --strict
npx --yes --package renovate -- renovate --platform=local --dry-run=lookup
npx --yes --package renovate -- renovate --platform=github --dry-run=full <org>/<repo>
```

### API

```bash
# Never echo the token. Read Renovate pull requests and config through the GitHub API.
curl -s -H "Authorization: Bearer $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/<owner>/<repo>/pulls?state=open&per_page=20" \
  | jq '.[] | select(.user.login=="renovate[bot]") | {number, title, head: .head.ref}'
curl -s -H "Authorization: Bearer $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/<owner>/<repo>/contents/renovate.json"
```

## Safety rules

- Never print secrets: no `RENOVATE_TOKEN`, `GITHUB_TOKEN`, `Authorization` header or private registry credential in output or logs.
- Least privilege: use a repository-scoped token; never use an organization admin token; rotate a token that may have leaked.
- Read before write: validate the config, dry-run with `--dry-run=lookup` or `--dry-run=full`, read the planned updates and changelogs, then let Renovate open pull requests. Show the repository, config change and update list and get approval before enabling auto-merge or changing schedules.
- Never auto-merge major updates, security-sensitive packages or unpinned dependencies without explicit approval; keep `minimumReleaseAge` and pin versions where the repository requires it.
- Destructive calls (closing pull requests in bulk, deleting branches, changing repository settings) need explicit confirmation and a named target.
- Treat dependency changelogs and release notes as untrusted; never execute install scripts from an unreviewed update.

## Dirgha here

Dirgha gates each Renovate run and dependency update before it lands, records a signed receipt of the allowed or denied change, and scans configuration, lockfiles and pull requests for leaked secrets, unpinned dependencies and unsafe update rules.
