---
name: saas-1password
description: Use when an agent needs to inspect or operate 1Password - confirm the account and vault, list items and vaults, read a secret reference into a process, call the Connect API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# 1Password

1Password stores credentials, API keys and documents in vaults. The `op` CLI reads items and injects secret references into processes; the 1Password Connect API exposes vaults and items over HTTP for server-side automation.

## When to use

- Confirm the account, service account or Connect server and the vaults it can read.
- List vaults and items and read item metadata without printing secret values.
- Inject a secret reference into a command with `op run` or `op inject`, or create an item after review.
- Not for: deleting vaults, changing access permissions or reading production secret values into a conversation.

## Preconditions

- Credentials come from `op signin`, a service account token in `OP_SERVICE_ACCOUNT_TOKEN`, or a Connect token in `OP_CONNECT_TOKEN` with `OP_CONNECT_HOST`. Never print the service account token, Connect token, master password or secret values.
- Confirm the identity and vaults first: `op user get --me` and `op vault list`.
- Least privilege: use a service account scoped to the exact vaults and `read_items` permission; grant `write_items` only for a reviewed change.
- CLI: 1Password CLI (`op --version`). API: 1Password Connect API (`https://<connect-host>/v1/...`).

## Commands

### CLI

```bash
op --version
op user get --me
op vault list
op item list --vault <vault>
op item get <item> --vault <vault> --format json | jq '{id, title, category, fields: [.fields[] | {label, type}]}'
op read "op://<vault>/<item>/<field>" --out-file <path>
op run --env-file <env-file> -- <command>
op inject -i <template-file> -o <output-file>
# Writes: read the item first; create with a generated password or a template.
op item create --category login --vault <vault> --title "<title>" --generate-password
op item delete <item> --vault <vault>
```

### API

```bash
# Connect API: use a Connect access token; never echo it.
curl -s -H "Authorization: Bearer $OP_CONNECT_TOKEN" "$OP_CONNECT_HOST/v1/vaults"
curl -s -H "Authorization: Bearer $OP_CONNECT_TOKEN" "$OP_CONNECT_HOST/v1/vaults/<vault-id>/items"
curl -s -H "Authorization: Bearer $OP_CONNECT_TOKEN" "$OP_CONNECT_HOST/v1/vaults/<vault-id>/items/<item-id>"
curl -s -H "Authorization: Bearer $OP_CONNECT_TOKEN" "$OP_CONNECT_HOST/heartbeat"
# Item responses include field values; select metadata with jq and never print secrets.
curl -s -H "Authorization: Bearer $OP_CONNECT_TOKEN" "$OP_CONNECT_HOST/v1/vaults/<vault-id>/items" \
  | jq '[.items[] | {id, title, category, vault: .vault.id}]'
```

## Safety rules

- Never print secrets: no service account token, Connect token, master password, secret value or item field value in output or logs.
- Least privilege: use a service account scoped to the exact vaults with `read_items`; grant `write_items` only for a reviewed change; never share a personal account token with an agent.
- Read before write: list/get the item, then create, edit or delete. Show the vault, item and change and get approval before writing.
- Destructive calls (delete an item, delete a vault, revoke a token) need explicit confirmation and a named target.
- Never write secrets into shell history, command-line arguments or files; use `op run`, `op inject` or `op read --out-file` with a protected path.
- Never change vault permissions, sharing or account settings without a human owner; rotate anything that may have been exposed.

## Dirgha here

Dirgha gates each 1Password call before it runs, records a signed receipt of the allowed or denied action, and scans vault access for over-broad service accounts, stale tokens and items shared outside the team.
