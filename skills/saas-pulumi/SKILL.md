---
name: saas-pulumi
description: Use when an agent needs to inspect or change infrastructure with Pulumi - confirm the stack and backend, preview and read changes, apply an approved update, inspect state, call the Pulumi Cloud API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Pulumi

Pulumi manages infrastructure through programs in general-purpose languages and a state backend (Pulumi Cloud or self-managed). The preview is the review artifact: an agent reads the preview, shows the change set, and applies only the update a human approved.

## When to use

- Confirm the organization, project, stack and backend before any call.
- Read stack outputs, config keys, history and state; run a preview and read the change set.
- Apply an approved update, or inspect a stack through the Pulumi Cloud API.
- Not for: `pulumi destroy`, state surgery, or changing stack secrets or access without a human owner.

## Preconditions

- Credentials come from `PULUMI_ACCESS_TOKEN` or the CLI login, plus the provider environment (for example `AWS_PROFILE`, `GOOGLE_APPLICATION_CREDENTIALS`, `ARM_*`); never print the access token, provider secrets, stack config secrets or state files.
- Confirm the stack and backend first: `pulumi whoami -v`, `pulumi stack ls --all`, and `pulumi stack select <stack>`.
- Least privilege: use a Pulumi Cloud token scoped to the organization or stack and a provider role scoped to the resources; prefer read-only for investigation.
- CLI: `pulumi` (`pulumi version`). API: Pulumi Cloud REST API (`https://api.pulumi.com/api/...`) with `Authorization: token $PULUMI_ACCESS_TOKEN`, or `pulumi api` which inherits CLI credentials.

## Commands

### CLI

```bash
pulumi version
pulumi whoami -v
pulumi stack ls --all
pulumi stack select <stack>
pulumi stack output
pulumi config get <key>
pulumi stack history
pulumi preview --json
pulumi api list
pulumi api describe <path>
pulumi env ls
# Writes: read the preview first; show the change set and get approval.
pulumi up
```

### API

```bash
# Pulumi Cloud REST API: access token; never echo it.
curl -s -H "Authorization: token $PULUMI_ACCESS_TOKEN" \
  "https://api.pulumi.com/api/user"
curl -s -H "Authorization: token $PULUMI_ACCESS_TOKEN" \
  "https://api.pulumi.com/api/stacks/<org>/<project>/<stack>"
curl -s -H "Authorization: token $PULUMI_ACCESS_TOKEN" \
  "https://api.pulumi.com/api/stacks/<org>/<project>/<stack>/export"
curl -s -H "Authorization: token $PULUMI_ACCESS_TOKEN" \
  "https://api.pulumi.com/api/stacks/<org>/<project>/<stack>/updates?pageSize=10"
# Or use the CLI's API command, which signs with the active CLI credentials.
pulumi api /api/stacks/<org>/<project>/<stack>
```

## Safety rules

- Never print secrets: no access token, provider secret, stack config secret or state file in output or logs; avoid `pulumi config get --show-secrets` and `pulumi stack output --show-secrets`.
- Least privilege: scope the Pulumi token to the organization or stack and the provider role to the resources; prefer read-only for investigation.
- Read before write: preview, read the change set, then `pulumi up` only after approval. Show the resource changes and get approval before apply.
- Never run `pulumi destroy`, `pulumi stack rm` or `pulumi state` commands without explicit confirmation and a named target; never use `--yes` on production.
- Never commit stack config secrets or state; use the secrets provider and encrypted config.
- Treat a preview that changes IAM, networking or data stores as high-risk and require a human review.

## Dirgha here

Dirgha gates Pulumi preview and update before they run, records a signed receipt of the approved change set, and scans programs, config and state for exposed secrets and public exposure.
