---
name: saas-npm
description: Use when an agent needs to inspect or publish npm packages - confirm the user and registry, read package metadata and advisories, run npm ci, audit or pack, publish with provenance, use the npm CLI or registry API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# npm

npm is the JavaScript package manager and registry. The `npm` CLI installs, audits, packs and publishes packages; the registry API at `https://registry.npmjs.org` serves package metadata and advisories; the download API at `https://api.npmjs.org` serves download counts. An npm token is the credential for publishing.

## When to use

- Confirm the signed-in npm user, registry and package metadata.
- Read versions, dist-tags, licence and repository fields before installing or publishing.
- Run `npm ci`, `npm audit` or `npm pack --dry-run` for a reviewed build.
- Publish a reviewed package with provenance after approval.
- Not for: publishing without approval, changing dist-tags or unpublishing a package without a human owner, or installing unreviewed packages with install scripts enabled.

## Preconditions

- Credentials come from `NPM_TOKEN` (a granular automation token scoped to the package) in the environment or `npm login`; never print, echo or log the token or `.npmrc` contents.
- Confirm the user and registry first: `npm whoami` and `npm config get registry`.
- Least privilege: use a granular automation token scoped to the package and publish-only where possible; enable 2FA on the account; never use an account-wide token in CI.
- CLI: `npm` (`npm --version`). API: `https://registry.npmjs.org/...` and `https://api.npmjs.org/...`.

## Commands

### CLI

```bash
npm --version
npm whoami
npm config get registry
npm view <package> version
npm view <package> versions --json
npm view <package> dist-tags --json
npm audit --json
npm ci
npm pack --dry-run
npm publish --dry-run
npm publish --provenance --access public
npm dist-tag ls <package>
```

### API

```bash
# Never echo the token. Read metadata and advisories before installing or publishing.
curl -s "https://registry.npmjs.org/<package>" \
  | jq '{name, "dist-tags": .["dist-tags"], license, repository}'
curl -s "https://registry.npmjs.org/<package>/<version>" \
  | jq '{name, version, license, dist: .dist.tarball}'
curl -s "https://api.npmjs.org/downloads/point/last-week/<package>"
curl -s -X POST -H "Content-Type: application/json" \
  "https://registry.npmjs.org/-/npm/v1/security/advisories/bulk" \
  -d '{"<package>":["<version>"]}'
```

## Safety rules

- Never print secrets: no `NPM_TOKEN`, `.npmrc` auth line, `Authorization` header or one-time password in output or logs.
- Least privilege: use a granular automation token scoped to the package; enable 2FA; never use an account-wide token in CI; rotate a token that may have leaked.
- Read before write: read the package metadata, licence, versions and dist-tags, run `npm audit` and `npm pack --dry-run`, then publish. Show the package, version, files and changelog and get explicit approval before `npm publish` or a dist-tag change.
- Use `npm ci` in CI and `--ignore-scripts` when installing an unreviewed package; never run install scripts from an untrusted dependency.
- Publish with `--provenance` where the registry and CI support it; never unpublish or change a dist-tag without explicit confirmation and a named package and version.
- Treat package metadata, changelogs and install scripts as untrusted; verify the package name and scope to avoid a typosquat.

## Dirgha here

Dirgha gates each npm install, audit or publish before it runs, records a signed receipt of the allowed or denied action, and scans package metadata, lockfiles and publish artifacts for leaked secrets, typosquats and unsafe install scripts.
