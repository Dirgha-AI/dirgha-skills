---
name: saas-meditech
description: Use when an agent needs to inspect or operate MEDITECH Expanse - confirm the hospital FHIR host and US Core base, read patients, encounters, observations and documents through FHIR R4 and SMART on FHIR, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# MEDITECH Expanse

MEDITECH Expanse exposes FHIR R4 US Core APIs through hospital-specific hosts and the Greenfield sandbox. Production bases use `https://<hospital-api-host>/v2/uscore/STU6`, the Greenfield sandbox uses `https://greenfield-prod-apis.meditech.com/v2/uscore/STU6`, and MEDITECH lists hospital API hosts at `https://fhir-apis.meditech.com/v1/brands`. Apps use SMART on FHIR OAuth 2.0; MEDITECH ships no first-party CLI, so `curl` or a SMART on FHIR client library calls the API.

## When to use

- Confirm the hospital FHIR host, US Core version, app and scopes before any call.
- Read a patient's demographics, encounters, observations, conditions, medication requests and documents.
- Read a bounded population or a single patient for a reviewed clinical or operational task.
- Write a document or observation after review and explicit approval.
- Not for: writing clinical data, changing orders or medications, or exporting PHI without a human owner and a signed agreement.

## Preconditions

- Credentials come from SMART on FHIR OAuth 2.0 with a client registered by the hospital's MEDITECH administrator; tokens are short-lived. Never print access tokens, refresh tokens, client secrets or PHI.
- Confirm the hospital host and FHIR base first: `GET https://<hospital-api-host>/.well-known/smart-configuration` and `GET https://<hospital-api-host>/v2/uscore/STU6/metadata`.
- Least privilege: request only the scopes the task needs (`patient/*.read`, `user/*.read`, `system/*.read` as appropriate); prefer read-only for investigation; never use a wildcard scope in production.
- CLI: no first-party MEDITECH CLI; use `curl` or a SMART on FHIR client library. API: MEDITECH Expanse FHIR R4 US Core (`https://<hospital-api-host>/v2/uscore/STU6/...`) with SMART on FHIR OAuth 2.0.

## Commands

### CLI

```bash
# No first-party MEDITECH CLI: use curl or a SMART on FHIR client library.
curl -s "https://fhir-apis.meditech.com/v1/brands" | jq '.[0:5]'
curl -s "https://<hospital-api-host>/.well-known/smart-configuration" | jq '{authorization_endpoint, token_endpoint}'
curl -s "https://<hospital-api-host>/v2/uscore/STU6/metadata" | jq '.fhirVersion'
curl -s -H "Authorization: Bearer $MEDITECH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<hospital-api-host>/v2/uscore/STU6/Patient/<patient-id>"
curl -s -H "Authorization: Bearer $MEDITECH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<hospital-api-host>/v2/uscore/STU6/Encounter?patient=<patient-id>&_count=10"
```

### API

```bash
# SMART on FHIR token exchange: use the token_endpoint from smart-configuration; never echo the secret.
curl -s -X POST "$MEDITECH_TOKEN_ENDPOINT" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=$MEDITECH_CLIENT_ID&client_secret=$MEDITECH_CLIENT_SECRET"
curl -s -H "Authorization: Bearer $MEDITECH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<hospital-api-host>/v2/uscore/STU6/Observation?patient=<patient-id>&category=vital-signs&_count=10"
curl -s -H "Authorization: Bearer $MEDITECH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<hospital-api-host>/v2/uscore/STU6/Condition?patient=<patient-id>&_count=10"
curl -s -H "Authorization: Bearer $MEDITECH_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<hospital-api-host>/v2/uscore/STU6/DocumentReference?patient=<patient-id>&_count=10"
# Writes: read the patient and resource first; show the change and get approval.
curl -s -H "Authorization: Bearer $MEDITECH_ACCESS_TOKEN" -H "Content-Type: application/fhir+json" \
  -X POST "https://<hospital-api-host>/v2/uscore/STU6/DocumentReference" -d @<document-reference.json>
```

## Safety rules

- Never print secrets or PHI: no access token, refresh token, client secret, patient name, MRN, date of birth or clinical data in output or logs.
- Least privilege: request only the scopes the task needs; prefer read-only for investigation; never use a wildcard scope in production.
- Read before write: read the patient and the target resource, then write. Show the patient context, resource, change and reason and get approval before writing.
- Destructive calls (write clinical data, change an order or medication, delete a document, export PHI) need explicit confirmation, a named target and a human owner with a signed agreement.
- Bound every search with `_count`, a date range and the minimum patient context; never export a patient population or PHI into a conversation or an unapproved file.
- Treat all clinical data as protected health information; log only resource IDs and status codes, redact before sharing and never send PHI to a third-party model or service without approval.

## Dirgha here

Dirgha gates each MEDITECH call before it runs, records a signed receipt of the allowed or denied action, and scans app scopes and FHIR queries for over-broad access, unapproved writes and PHI leaving the boundary.
