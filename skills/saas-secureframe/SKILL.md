---
name: saas-secureframe
description: Use when an agent needs to inspect or operate Secureframe - confirm the region and API key owner, read controls, tests, evidence, users and vendors, call the Secureframe API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Secureframe

Secureframe is a compliance automation platform that tracks controls, tests, evidence, users, vendors and frameworks against standards such as SOC 2, ISO 27001 and HIPAA. The Secureframe API exposes these resources at `https://api.secureframe.com` with an API key and secret in the `Authorization` header.

## When to use

- Confirm the Secureframe region (US or UK), API key owner and role before any call.
- Read controls, tests, evidence, users, vendors and frameworks.
- Read control ownership and test status for an audit or a review.
- Upload evidence or update a test or user after review and explicit approval.
- Not for: deleting evidence, changing framework scope, or altering roles and access settings without a human owner.

## Preconditions

- Credentials come from a Secureframe API key and secret in `SECUREFRAME_API_KEY` and `SECUREFRAME_API_SECRET`; send them as `Authorization: <API_KEY> <API_SECRET>`. Never print the API secret, access token or personnel data.
- Confirm the region and key first: `GET https://api.secureframe.com/users?page[size]=1` (US) or `GET https://api-uk.secureframe.com/users?page[size]=1` (UK).
- Least privilege: use an API key owned by a user with the minimum role the task needs; prefer read-only for investigation; never use a Super Admin key for routine reads.
- CLI: no first-party Secureframe CLI; use `curl` or an HTTP client. API: Secureframe API (`https://api.secureframe.com/...`; UK `https://api-uk.secureframe.com/...`).

## Commands

### CLI

```bash
# No first-party Secureframe CLI: use curl or an HTTP client with a scoped key.
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/users?page[size]=10" | jq '.data[] | {id, type, attributes}'
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/controls?page[size]=10" | jq '.data[] | {id, type, attributes}'
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/tests?page[size]=10" | jq '.data[] | {id, type, attributes}'
```

### API

```bash
# Use a scoped key; never echo the API secret.
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/controls?page[size]=10"
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/tests?page[size]=10"
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/evidences/<evidence-id>"
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Accept: application/json" \
  "https://api.secureframe.com/users/<user-id>/evidences"
# Writes: read the test or user first; show the change and get approval.
curl -s -H "Authorization: $SECUREFRAME_API_KEY $SECUREFRAME_API_SECRET" \
  -H "Content-Type: application/json" -H "Accept: application/json" \
  -X PUT "https://api.secureframe.com/tests/<test-id>" \
  -d '{"data":{"type":"tests","id":"<test-id>","attributes":{"<field>":"<value>"}}}'
```

## Safety rules

- Never print secrets: no API secret, access token, personnel data or evidence contents in output or logs.
- Least privilege: use an API key owned by a user with the minimum role; prefer read-only for investigation; never use a Super Admin key for routine reads.
- Read before write: read the test, control or user, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (delete evidence, change framework scope, revoke a key, change roles) are irreversible; they need explicit confirmation and a named target.
- Bound every list with `page[size]` and pagination; never export the full personnel or vendor list into a conversation or an unapproved file.
- Treat personnel, vendor and evidence data as confidential; never upload evidence that contains secrets or personal data without an owner.

## Dirgha here

Dirgha gates each Secureframe call before it runs, records a signed receipt of the allowed or denied action, and scans API key roles and evidence uploads for over-broad access, missing control owners and documents without a review.
