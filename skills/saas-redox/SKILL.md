---
name: saas-redox
description: Use when an agent needs to inspect or operate Redox - confirm the source, destination and data model, authenticate with an OAuth API key, send or query healthcare data through the Data Model API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Redox

Redox is a healthcare interoperability platform that normalizes data exchange across EHRs using its Data Model API. All outbound requests go to `https://api.redoxengine.com/endpoint` with a bearer token; OAuth API keys use a signed JWT assertion at `https://api.redoxengine.com/v2/auth/token` (SMART backend services style), and legacy API keys use a 24-hour access token. Redox ships no first-party CLI, so `curl` or the Redox SDK calls the API.

## When to use

- Confirm the source, destination, data model and event type before any call.
- Authenticate with an OAuth API key and obtain a short-lived access token.
- Send a reviewed PatientAdmin, ClinicalSummary, Scheduling, Results or Orders message to a destination.
- Query a connection for patient, visit or document data and poll for responses.
- Not for: sending PHI to an unapproved destination, changing production connections, or exporting PHI without a human owner.

## Preconditions

- Credentials come from a Redox OAuth API key (client ID and private key) in the environment; OAuth access tokens are valid for 5 minutes. Never print private keys, client secrets, access tokens or PHI.
- Confirm the source and destination first: check the configured sources and destinations in the Redox dashboard and match `Meta.Source.ID` and `Meta.Destinations[].ID` against them.
- Least privilege: use a dedicated source and destination for the task; prefer query and read flows for investigation; never use a production source for test messages; send test messages to a test destination.
- CLI: no first-party Redox CLI; use `curl` or the Redox SDK. API: Redox Data Model API (`https://api.redoxengine.com/endpoint`) with OAuth 2.0 bearer tokens.

## Commands

### CLI

```bash
# No first-party Redox CLI: use curl or the Redox SDK.
# OAuth API key: build a signed JWT assertion (SMART backend services style) and exchange it.
curl -s -X POST "https://api.redoxengine.com/v2/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer&client_assertion=<signed-jwt>"
# Read the configured sources and destinations in the Redox dashboard before any send.
```

### API

```bash
# Send a reviewed PatientAdmin message to a test destination; never echo the token or PHI.
curl -s -X POST "https://api.redoxengine.com/endpoint" \
  -H "Authorization: Bearer $REDOX_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"Meta":{"DataModel":"PatientAdmin","EventType":"NewPatient","Source":{"ID":"<source-id>"},"Destinations":[{"ID":"<destination-id>"}]},"Patient":{"Identifiers":[{"ID":"<patient-id>","IDType":"MRN"}]}}'
# Query a connection for a patient's clinical summary; poll the response destination.
curl -s -X POST "https://api.redoxengine.com/endpoint" \
  -H "Authorization: Bearer $REDOX_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"Meta":{"DataModel":"ClinicalSummary","EventType":"PatientQuery","Source":{"ID":"<source-id>"},"Destinations":[{"ID":"<destination-id>"}]},"Patient":{"Identifiers":[{"ID":"<patient-id>","IDType":"MRN"}]}}'
# Query a visit or document the same way; read the patient and destination first.
curl -s -X POST "https://api.redoxengine.com/endpoint" \
  -H "Authorization: Bearer $REDOX_ACCESS_TOKEN" -H "Content-Type: application/json" \
  -d '{"Meta":{"DataModel":"ClinicalSummary","EventType":"DocumentQuery","Source":{"ID":"<source-id>"},"Destinations":[{"ID":"<destination-id>"}]},"Patient":{"Identifiers":[{"ID":"<patient-id>","IDType":"MRN"}]}}'
```

## Safety rules

- Never print secrets or PHI: no private key, client secret, access token, patient name, MRN, date of birth or clinical data in output or logs.
- Least privilege: use a dedicated source and destination for the task; prefer query and read flows for investigation; never use a production source for test messages.
- Read before write: confirm the source, destination, data model and event type, then send. Show the destination, data model, event type, patient context and payload summary and get approval before sending.
- Destructive calls (send to a production destination, change a destination, resend a message, export PHI) need explicit confirmation, a named target and a human owner with a signed agreement.
- Bound every query and send with a destination allowlist, a message count and a timeout; never replay a production message stream or export PHI into a conversation or an unapproved file.
- Treat all Redox payloads as protected health information; log only message IDs, data model and status codes, redact before sharing and never send PHI to a third-party model or service without approval.

## Dirgha here

Dirgha gates each Redox request before it runs, records a signed receipt of the allowed or denied action, and scans sources, destinations and payloads for unapproved PHI flows, production sends and missing consent.
