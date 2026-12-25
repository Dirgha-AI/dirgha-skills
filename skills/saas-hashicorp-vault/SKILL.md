---
name: saas-hashicorp-vault
description: Use when an agent needs to inspect or operate HashiCorp Vault - check seal and auth status, read secret metadata, policies, auth methods or audit devices, call the Vault HTTP API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# HashiCorp Vault

Vault stores and issues secrets behind an HTTP API; the `vault` CLI is a client of that API. Secret values are the most sensitive data an agent can touch, so the default posture is metadata-only reads and short-lived tokens.

## When to use

- Check seal status, token identity, auth methods, secrets engines and audit devices.
- Read secret metadata or list keys without reading values.
- Create or update a policy, role or secret after review.
- Not for: unsealing, root token use, or reading production secret values into a conversation.

## Preconditions

- Credentials come from `vault login` (OIDC), an AppRole, Kubernetes auth or a short-lived token in `VAULT_TOKEN`. Never print `VAULT_TOKEN`, unseal keys, root tokens or secret values.
- Confirm the server and identity first: `vault status`, `vault token lookup`, `vault auth list`.
- Least privilege: use a policy scoped to the exact paths and capabilities; never use the root token for routine work.
- CLI: `vault version`. API: Vault HTTP API (`https://<vault-addr>/v1/...`) with `X-Vault-Token`.

## Commands

### CLI

```bash
vault status
vault token lookup
vault auth list
vault secrets list
vault policy list
vault policy read "<policy-name>"
vault audit list
vault kv metadata get "secret/<path>"
vault kv list "secret/<path>"
# Listing leases needs the sudo capability on sys/leases/lookup.
vault list sys/leases/lookup/<prefix>
```

### API

```bash
# Metadata and configuration reads; never print secret data values.
curl -s -H "X-Vault-Token: $VAULT_TOKEN" "$VAULT_ADDR/v1/sys/health"
curl -s -H "X-Vault-Token: $VAULT_TOKEN" "$VAULT_ADDR/v1/sys/mounts"
curl -s -H "X-Vault-Token: $VAULT_TOKEN" "$VAULT_ADDR/v1/sys/policies/acl/<policy-name>"
curl -s -H "X-Vault-Token: $VAULT_TOKEN" "$VAULT_ADDR/v1/sys/audit"
curl -s -H "X-Vault-Token: $VAULT_TOKEN" \
  "$VAULT_ADDR/v1/secret/metadata/<path>?list=true"
# Reading secret data (GET /v1/secret/data/<path>) returns values; do not log or echo it.
```

## Safety rules

- Never print secrets: no `vault kv get` output, no `VAULT_TOKEN`, no unseal keys, no root token, no secret values in logs or chat.
- Least privilege: use short-lived tokens, AppRole or OIDC; policies grant only the exact paths and capabilities; never use the root token.
- Read before write: read metadata, policy and current configuration, then write. Show the path and the change and get approval before create, update or delete.
- Destructive calls (delete secret metadata, disable an auth method or secrets engine, remove an audit device) need explicit confirmation and a named target.
- Never disable audit devices, never seal or unseal a production cluster without a human owner, and never write secrets into shell history or files.
- Prefer dynamic, short-lived credentials over static secrets; rotate anything that may have been exposed.

## Dirgha here

Dirgha gates secret access and policy changes before they run, records a signed receipt of each allowed or denied action, and scans Vault configuration for over-broad policies and missing audit devices.
