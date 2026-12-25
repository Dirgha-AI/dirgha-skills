---
name: saas-onetrust
description: Use when an agent needs to inspect or operate OneTrust - confirm the tenant hostname and OAuth client, read assessments, risks and consent records, call the OneTrust API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OneTrust

OneTrust is a privacy, security and GRC platform covering consent management, data mapping, assessments, risks, third-party risk and policy management. OneTrust exposes these modules through tenant-scoped REST APIs with OAuth 2.0 client credentials or API keys; OneTrust ships no first-party CLI.

## When to use

- Confirm the OneTrust tenant hostname, region and OAuth client scopes before any call.
- Read assessments, risks, data subjects, collection points and consent records.
- Read third-party, policy and issue records for a review or an audit.
- Create or update an assessment, risk or consent record after review and explicit approval.
- Not for: deleting assessments or risks, changing tenant security settings, or exporting personal data without a human owner.

## Preconditions

- Credentials come from a OneTrust OAuth 2.0 client (`client_id` and `client_secret`) exchanged at `POST https://<hostname>/api/access/v1/oauth/token` for a short-lived bearer token, or an API key from Global Settings. Never print the client secret, access token or personal data.
- Confirm the tenant and scopes first: `POST https://<hostname>/api/access/v1/oauth/token` with the client credentials, then `GET https://<hostname>/api/assessment/v2/assessments`.
- Least privilege: request only the scopes the endpoint needs; prefer read-only for investigation; never use a tenant administrator client for routine reads.
- CLI: no first-party CLI; use `curl` or an HTTP client. API: OneTrust REST APIs (`https://<hostname>/api/...`), including `assessment/v2`, `risk/v2` and `consentmanager/v1`.

## Commands

### CLI

```bash
# No first-party OneTrust CLI: use curl or an HTTP client with a scoped token.
curl -s -X POST "https://<hostname>/api/access/v1/oauth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=$ONETRUST_CLIENT_ID&client_secret=$ONETRUST_CLIENT_SECRET&scope=<scope>"
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<hostname>/api/assessment/v2/assessments"
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<hostname>/api/consentmanager/v1/collectionpoints"
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<hostname>/api/consentmanager/v1/datasubjects/profiles"
```

### API

```bash
# Use a scoped OAuth token; never echo the client secret or token.
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<hostname>/api/assessment/v2/assessments"
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<hostname>/api/risk/v2/risks/pages?page=0&size=20" \
  -d '{"<filter>":"<value>"}'
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<hostname>/api/consentmanager/v1/collectionpoints"
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<hostname>/api/consentmanager/v1/datasubjects/profiles"
# Writes: read the assessment or risk first; show the change and get approval.
curl -s -H "Authorization: Bearer $ONETRUST_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -X PATCH "https://<hostname>/api/risk/v2/risks/<risk-id>" \
  -d '{"<field>":"<value>"}'
```

## Safety rules

- Never print secrets: no client secret, access token, API key or personal data in output or logs.
- Least privilege: request only the scopes the endpoint needs; prefer read-only for investigation; never use a tenant administrator client for routine reads.
- Read before write: read the assessment, risk or consent record, then write. Show the record, field, old value, new value and reason and get approval before writing.
- Destructive calls (delete an assessment or risk, change tenant security settings, revoke a client, export personal data) need explicit confirmation and a named target.
- Bound every list with pagination (`page`, `size`) and filters; never export the full data-subject or consent population into a conversation or an unapproved file.
- Treat personal data, consent records and assessment answers as confidential; mask or exclude them in output and never change consent or privacy notices without a human owner.

## Dirgha here

Dirgha gates each OneTrust call before it runs, records a signed receipt of the allowed or denied action, and scans OAuth clients and data exports for over-broad scopes, unmasked personal data and consent changes without an owner.
