---
name: saas-oracle-health
description: Use when an agent needs to inspect or operate Oracle Health (Cerner) - confirm the Millennium tenant and FHIR base URL, read patients, encounters, observations and documents through FHIR R4 and SMART on FHIR, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Oracle Health (Cerner)

Oracle Health (formerly Cerner) exposes Millennium Platform clinical data through FHIR R4 APIs and SMART on FHIR OAuth 2.0. Production FHIR bases use `https://fhir-ehr.cerner.com/r4/<tenant-id>`, the sandbox uses `https://fhir-ehr.sandboxcerner.com/r4/<tenant-id>`, and the open sandbox uses `https://fhir-open.cerner.com/r4/<tenant-id>`. Oracle Health ships no first-party CLI, so `curl` or a SMART on FHIR client library calls the API.

## When to use

- Confirm the tenant ID, FHIR base URL, app and scopes before any call.
- Read a patient's demographics, encounters, observations, conditions, medication requests and documents.
- Read a bounded population or a single patient for a reviewed clinical or operational task.
- Write a document or observation after review and explicit approval.
- Not for: writing clinical data, changing orders or medications, or exporting PHI without a human owner and a signed agreement.

## Preconditions

- Credentials come from a SMART on FHIR OAuth 2.0 flow (authorization code for user-facing apps, client credentials or JWT for backend services) with a registered Oracle Health app; tokens are short-lived. Never print access tokens, refresh tokens, client secrets or PHI.
- Confirm the tenant and FHIR base first: `GET https://fhir-ehr.cerner.com/r4/<tenant-id>/.well-known/smart-configuration` and `GET https://fhir-ehr.cerner.com/r4/<tenant-id>/metadata`.
- Least privilege: request only the scopes the task needs (`patient/*.read`, `user/*.read`, `system/*.read` as appropriate); prefer read-only for investigation; never use a broad system scope for routine reads.
- CLI: no first-party Oracle Health CLI; use `curl` or a SMART on FHIR client library. API: Oracle Health Millennium Platform FHIR R4 APIs (`https://fhir-ehr.cerner.com/r4/<tenant-id>/...`) with SMART on FHIR OAuth 2.0.

## Commands

### CLI

```bash
# No first-party Oracle Health CLI: use curl or a SMART on FHIR client library.
curl -s "https://fhir-ehr.cerner.com/r4/<tenant-id>/.well-known/smart-configuration" | jq '{authorization_endpoint, token_endpoint}'
curl -s "https://fhir-ehr.cerner.com/r4/<tenant-id>/metadata" | jq '.fhirVersion'
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://fhir-ehr.cerner.com/r4/<tenant-id>/Patient/<patient-id>"
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://fhir-ehr.cerner.com/r4/<tenant-id>/Encounter?patient=<patient-id>&_count=10"
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://fhir-ehr.cerner.com/r4/<tenant-id>/Observation?patient=<patient-id>&category=vital-signs&_count=10"
```

### API

```bash
# SMART on FHIR token exchange: use the token_endpoint from smart-configuration; never echo the secret.
curl -s -X POST "$ORACLE_HEALTH_TOKEN_ENDPOINT" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=$ORACLE_HEALTH_CLIENT_ID&client_secret=$ORACLE_HEALTH_CLIENT_SECRET"
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://fhir-ehr.cerner.com/r4/<tenant-id>/Condition?patient=<patient-id>&_count=10"
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://fhir-ehr.cerner.com/r4/<tenant-id>/MedicationRequest?patient=<patient-id>&_count=10"
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://fhir-ehr.cerner.com/r4/<tenant-id>/DocumentReference?patient=<patient-id>&_count=10"
# Writes: read the patient and resource first; show the change and get approval.
curl -s -H "Authorization: Bearer $ORACLE_HEALTH_ACCESS_TOKEN" -H "Content-Type: application/fhir+json" \
  -X POST "https://fhir-ehr.cerner.com/r4/<tenant-id>/DocumentReference" -d @<document-reference.json>
```

## Safety rules

- Never print secrets or PHI: no access token, refresh token, client secret, patient name, MRN, date of birth or clinical data in output or logs.
- Least privilege: request only the scopes the task needs; prefer read-only for investigation; never use a broad system scope for routine reads.
- Read before write: read the patient and the target resource, then write. Show the patient context, resource, change and reason and get approval before writing.
- Destructive calls (write clinical data, change an order or medication, delete a document, export PHI) need explicit confirmation, a named target and a human owner with a signed agreement.
- Bound every search with `_count`, a date range and the minimum patient context; never export a patient population or PHI into a conversation or an unapproved file.
- Treat all clinical data as protected health information; log only resource IDs and status codes, redact before sharing and never send PHI to a third-party model or service without approval.

## Dirgha here

Dirgha gates each Oracle Health call before it runs, records a signed receipt of the allowed or denied action, and scans app scopes and FHIR queries for over-broad access, unapproved writes and PHI leaving the boundary.
