---
name: saas-azure-key-vault
description: Use when an agent needs to inspect or change Azure Key Vault - confirm the subscription and vault, read secret, key and certificate metadata, call the Key Vault REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Azure Key Vault

Azure Key Vault stores secrets, keys and certificates behind a data-plane REST API and Azure RBAC or access policies. The `az keyvault` commands manage vaults and items; the data-plane API reads and writes item metadata and values.

## When to use

- Confirm the subscription, tenant and vault before touching any item.
- List secrets, keys and certificates and read their metadata (not values).
- Set, disable or delete a secret, key or certificate after review.
- Not for: purging a vault, exporting private keys or changing vault access policy without a human owner.

## Preconditions

- Credentials come from `az login` (or a managed identity) and Azure RBAC on the vault. Never print secret values, key material, certificate private keys or access tokens.
- Confirm the vault and identity first: `az account show`, `az keyvault show --name <vault> --query '{name:name,location:location,uri:properties.vaultUri}'`.
- Least privilege: use `Key Vault Secrets User` for reads and `Key Vault Secrets Officer` only for reviewed writes; scope the role to the single vault.
- CLI: Azure CLI (`az version`). API: Key Vault data-plane REST API (`https://<vault-name>.vault.azure.net/...`).

## Commands

### CLI

```bash
az version
az account show --query '{name:name,id:id,tenantId:tenantId}'
az keyvault list --query '[].{name:name,resourceGroup:resourceGroup,location:location}' -o table
az keyvault show --name <vault> --query '{name:name,uri:properties.vaultUri,softDelete:properties.enableSoftDelete}'
az keyvault secret list --vault-name <vault> --query '[].{name:name,enabled:attributes.enabled}' -o table
az keyvault secret show --vault-name <vault> --name <secret> --query '{id:id,enabled:attributes.enabled,created:attributes.created}'
az keyvault key list --vault-name <vault> --query '[].{name:name,enabled:attributes.enabled}' -o table
az keyvault certificate list --vault-name <vault> --query '[].{name:name,enabled:attributes.enabled}' -o table
az keyvault secret list-versions --vault-name <vault> --name <secret> --query '[].{id:id,enabled:attributes.enabled}'
# Writes: read the item first; pass the value from a file, never from argv.
az keyvault secret set --vault-name <vault> --name <secret> --file <path>
az keyvault secret disable --vault-name <vault> --name <secret>
```

### API

```bash
# Get a data-plane token for the vault; never echo it.
TOKEN=$(az account get-access-token --resource https://vault.azure.net --query accessToken -o tsv)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://<vault-name>.vault.azure.net/secrets?api-version=2025-07-01"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://<vault-name>.vault.azure.net/keys?api-version=2025-07-01"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://<vault-name>.vault.azure.net/certificates?api-version=2025-07-01"
# GET /secrets/<name> returns the value in the response; do not print or log it.
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://<vault-name>.vault.azure.net/secrets/<secret>?api-version=2025-07-01" | jq '{id, attributes}'
```

## Safety rules

- Never print secrets: no secret value, key material, certificate private key or access token in output or logs.
- Least privilege: use `Key Vault Secrets User` for reads and a vault-scoped write role only for reviewed changes; prefer managed identity over stored credentials.
- Read before write: list/get metadata, then set or update. Show the vault, item and change and get approval before writing.
- Destructive calls (delete a secret, key or certificate, purge a vault) need explicit confirmation and a named target.
- Never disable soft-delete or purge protection, never export private keys, and never change vault access policy or firewall rules without a human owner.
- Pass secret values from a file or environment, never on the command line; rotate anything that may have been exposed.

## Dirgha here

Dirgha gates each Key Vault call before it runs, records a signed receipt of the allowed or denied action, and scans vault configuration for over-broad access policies, missing purge protection and secrets past their rotation date.
