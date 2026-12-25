---
name: saas-bamboohr
description: Use when an agent needs to inspect or operate BambooHR - confirm the company domain and API user, read the employee directory, records, reports and time off, call the BambooHR API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# BambooHR

BambooHR exposes employee records, directories, reports, time off, benefits and company metadata through its REST API. BambooHR ships no first-party CLI; the API is called with `curl` or an HTTP client using an API key over HTTP Basic auth.

## When to use

- Confirm the company domain, API user and permissions before any call.
- Read the employee directory, employee records, reports, time-off requests and metadata lists.
- Create or update an employee record or time-off request after review and explicit approval.
- Not for: terminating employees, changing payroll or benefits, or exporting the full employee roster without a human owner.

## Preconditions

- Credentials come from a BambooHR API key in `BAMBOOHR_API_KEY` with the company domain in `BAMBOOHR_COMPANY_DOMAIN`; authenticate with HTTP Basic (`api_key:x`). Never print the API key, employee personal data, salary or health data.
- Confirm the company and API user first: `GET https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/employees/directory`.
- Least privilege: use a dedicated API user with the minimum permissions the task needs; prefer read-only for investigation; never use an administrator API key for routine reads.
- CLI: no first-party BambooHR CLI; use `curl` or an HTTP client. API: BambooHR API (`https://<companyDomain>.bamboohr.com/api/v1/...`).

## Commands

### CLI

```bash
# No first-party BambooHR CLI: use curl or an HTTP client with a scoped API key.
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/employees/directory" | jq '.employees[] | {id, displayName, jobTitle}'
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/employees/<employee-id>?fields=firstName,lastName,jobTitle,department"
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/meta/lists" | jq '.[] | {fieldId, name}'
```

### API

```bash
# Use a dedicated API user; never echo the API key or employee data.
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/employees/directory"
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/employees/<employee-id>"
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/reports/<report-id>?format=JSON"
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Accept: application/json" \
  "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/time_off/requests?start=2026-01-01&end=2026-01-31"
# Writes: read the employee first; show the change and get approval.
curl -s -u "$BAMBOOHR_API_KEY:x" -H "Content-Type: application/json" -H "Accept: application/json" \
  -X POST "https://$BAMBOOHR_COMPANY_DOMAIN.bamboohr.com/api/v1/employees/<employee-id>" \
  -d '{"jobTitle":"<job-title>"}'
```

## Safety rules

- Never print secrets: no API key, employee personal data, salary, health or benefits data in output or logs.
- Least privilege: use a dedicated API user with the minimum permissions; prefer read-only for investigation; never use an administrator API key for routine reads.
- Read before write: read the employee, show the fields, old and new values and reason, and get explicit human approval before writing.
- Destructive calls (terminate, delete, change compensation or benefits) are irreversible; they need explicit confirmation and a named target.
- Bound every report and list with fields and date ranges; never export the full employee roster into a conversation or an unapproved file.
- Treat employee data as confidential; mask or exclude it in output and never copy production records into a sandbox or conversation.

## Dirgha here

Dirgha gates each BambooHR call before it runs, records a signed receipt of the allowed or denied action, and scans API user permissions and employee writes for over-broad access, unmasked personal data and changes without an owner.
