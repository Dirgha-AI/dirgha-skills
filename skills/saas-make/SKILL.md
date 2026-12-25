---
name: saas-make
description: Use when an agent needs to inspect or operate Make - confirm the zone and token scopes, read scenarios, executions, connections and keys, run or update a scenario, call the Make API v2, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Make

Make is a workflow automation platform that exposes scenarios, executions, connections, keys, hooks, data stores and organizations through its REST API at `https://<zone>.make.com/api/v2`. Make ships no first-party CLI; the API is called with `curl` or an HTTP client using a user API token in the `Authorization: Token <token>` header.

## When to use

- Confirm the zone URL, organization, team and token scopes before any call.
- Read scenarios, executions, connections, keys, hooks and data stores.
- Run an active scenario, or create or update a scenario, after review and explicit approval.
- Not for: sending messages to customers, changing billing or organization settings, or deleting scenarios without a human owner.

## Preconditions

- Credentials come from a Make API token in `MAKE_API_TOKEN` (header `Authorization: Token <token>`) with the zone host in `MAKE_ZONE_URL` (for example `eu1.make.com`, without the scheme). Never print the token, connection credentials or scenario payloads containing personal data.
- Confirm the zone and token first: `GET https://$MAKE_ZONE_URL/api/v2/users/me` and `GET https://$MAKE_ZONE_URL/api/v2/organizations`.
- Least privilege: create a token with only the scopes the task needs (`scenarios:read` for reads, `scenarios:run` only for reviewed runs); prefer read-only for investigation.
- CLI: no first-party Make CLI; use `curl` or an HTTP client. API: Make API v2 (`https://<zone>.make.com/api/v2/...`).

## Commands

### CLI

```bash
# No first-party Make CLI: use curl or an HTTP client with a scoped token.
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/users/me" | jq '{id, name, email}'
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/scenarios?limit=10" | jq '.scenarios[] | {id, name, active}'
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/executions?limit=10" | jq '.executions[] | {id, status, scenarioId}'
```

### API

```bash
# Use a scoped token; never echo the token or connection data.
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/scenarios?limit=10"
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/scenarios/<scenario-id>"
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/connections?limit=10"
curl -s -H "Authorization: Token $MAKE_API_TOKEN" \
  "https://$MAKE_ZONE_URL/api/v2/keys?limit=10"
# Runs: read the scenario first; show the inputs and get approval.
curl -s -H "Authorization: Token $MAKE_API_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://$MAKE_ZONE_URL/api/v2/scenarios/<scenario-id>/run" \
  -d '{"data":{"<input>":"<value>"},"responsive":false}'
```

## Safety rules

- Never print secrets: no API token, connection credentials or scenario payloads with personal data in output or logs.
- Least privilege: create a token with only the scopes the task needs; prefer read-only for investigation; never use a write-all token for routine reads.
- Read before write: read the scenario, show the trigger, modules, inputs and expected side effects, and get explicit human approval before running or activating it.
- Destructive calls (delete a scenario, delete a connection, deactivate a scenario) are irreversible; they need explicit confirmation and a named target.
- Never run a scenario that sends messages or moves money without an owner; keep connection credentials in Make and never echo them.
- Treat scenario payloads and connected-app data as confidential; mask or exclude them in output and never copy production data into a sandbox or conversation.

## Dirgha here

Dirgha gates each Make API call and scenario run before it executes, records a signed receipt of the allowed or denied action, and scans scenarios and connections for over-broad scopes, unreviewed actions and payloads that carry secrets or personal data.
