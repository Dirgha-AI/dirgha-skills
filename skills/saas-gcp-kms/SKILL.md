---
name: saas-gcp-kms
description: Use when an agent needs to inspect or operate Google Cloud KMS - confirm the project and location, list key rings, keys and versions, encrypt or decrypt with a reviewed key, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Google Cloud KMS

Cloud KMS manages encryption keys in key rings scoped to a project and location. The `gcloud kms` commands and the Cloud KMS REST API list keys and versions, read IAM policy and run encrypt, decrypt and sign operations.

## When to use

- Confirm the project, location and key ring before any operation.
- List key rings, keys, versions and their state, and read IAM policy.
- Encrypt or decrypt a small payload with a reviewed key, or schedule a version for destruction.
- Not for: destroying a key version, deleting a key ring or changing IAM policy without a human owner.

## Preconditions

- Credentials come from `gcloud auth login` or a service account with Cloud KMS roles. Never print plaintext, key material, service-account keys or access tokens.
- Confirm the project and identity first: `gcloud config get-value project` and `gcloud kms keyrings list --location <location>`.
- Least privilege: `roles/cloudkms.viewer` for reads, `roles/cloudkms.cryptoKeyEncrypterDecrypter` for encrypt/decrypt on the exact key; never use `roles/owner` for routine work.
- CLI: Google Cloud CLI (`gcloud version`). API: Cloud KMS REST API (`https://cloudkms.googleapis.com/v1/...`).

## Commands

### CLI

```bash
gcloud version
gcloud config get-value project
gcloud kms keyrings list --location <location>
gcloud kms keys list --keyring <keyring> --location <location>
gcloud kms keys describe <key> --keyring <keyring> --location <location>
gcloud kms keys versions list --key <key> --keyring <keyring> --location <location>
gcloud kms keys versions describe <version> --key <key> --keyring <keyring> --location <location>
gcloud kms keys get-iam-policy <key> --keyring <keyring> --location <location>
gcloud kms encrypt --key <key> --keyring <keyring> --location <location> \
  --plaintext-file <plaintext-file> --ciphertext-file <ciphertext-file>
gcloud kms decrypt --key <key> --keyring <keyring> --location <location> \
  --ciphertext-file <ciphertext-file> --plaintext-file <plaintext-file>
# Destructive: schedules a version for destruction; read the version first.
gcloud kms keys versions destroy <version> --key <key> --keyring <keyring> --location <location>
```

### API

```bash
# Use an access token with Cloud KMS scopes; never echo it.
TOKEN=$(gcloud auth print-access-token)
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://cloudkms.googleapis.com/v1/projects/<project>/locations/<location>/keyRings"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://cloudkms.googleapis.com/v1/projects/<project>/locations/<location>/keyRings/<keyring>/cryptoKeys"
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://cloudkms.googleapis.com/v1/projects/<project>/locations/<location>/keyRings/<keyring>/cryptoKeys/<key>/cryptoKeyVersions"
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -X POST "https://cloudkms.googleapis.com/v1/projects/<project>/locations/<location>/keyRings/<keyring>/cryptoKeys/<key>:encrypt" \
  -d '{"plaintext":"<base64-plaintext>"}'
# Decrypt returns plaintext; do not print or log the response.
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -X POST "https://cloudkms.googleapis.com/v1/projects/<project>/locations/<location>/keyRings/<keyring>/cryptoKeys/<key>:decrypt" \
  -d '{"ciphertext":"<base64-ciphertext>"}'
```

## Safety rules

- Never print secrets: no plaintext, key material, service-account key or access token in output or logs.
- Least privilege: `roles/cloudkms.viewer` for reads and `roles/cloudkms.cryptoKeyEncrypterDecrypter` on the exact key for encrypt/decrypt; never use `roles/owner` for routine work.
- Read before write: describe the key and version, then encrypt, decrypt or schedule destruction. Show the key, version and change and get approval before writing.
- Destructive calls (destroy a key version, delete a key ring) need explicit confirmation and a named target; destruction is scheduled and can be restored before it completes.
- Never change IAM policy, key purpose or rotation schedule without a human owner; never export key material.
- Encrypt only small payloads directly; use envelope encryption for data, and never write plaintext to a shared path.

## Dirgha here

Dirgha gates each Cloud KMS call before it runs, records a signed receipt of the allowed or denied action, and scans key rings for over-broad IAM bindings, keys without rotation and versions pending destruction.
