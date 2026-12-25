---
name: saas-cloudflare
description: Use when an agent needs to inspect or change Cloudflare - confirm the account and zone, read DNS, Workers, R2, KV, D1 or audit state, run Wrangler or API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Cloudflare

Cloudflare fronts domains, Workers, storage and security controls through the dashboard, the `wrangler` CLI and the v4 REST API. An agent confirms the account and zone before reading or changing DNS, Workers, R2, KV, D1 or firewall rules.

## When to use

- Confirm the account, zone and API token scope before any call.
- Read DNS records, Workers scripts and deployments, R2 buckets, KV namespaces, D1 databases, Pages projects and audit logs.
- Tail Worker logs or read analytics for an incident.
- Deploy a reviewed Worker or change a DNS record after approval.
- Not for: changing account ownership, billing, global firewall or WAF rules, or deleting zones without a human owner.

## Preconditions

- Credentials come from `CLOUDFLARE_API_TOKEN` (scoped API token) or `wrangler login`; never print the token, global API key, origin certificates or Worker secrets.
- Confirm the account and zone first: `wrangler whoami` and `GET /user/tokens/verify`, then `GET /zones?name=<zone>`.
- Least privilege: use an API token scoped to the exact account, zone and permission (for example `Zone:Read`, `DNS:Read`, `Workers Scripts:Read`); prefer read-only for investigation.
- CLI: `wrangler` (`wrangler --version`). API: Cloudflare API v4 (`https://api.cloudflare.com/client/v4/...`) with `Authorization: Bearer $CLOUDFLARE_API_TOKEN`.

## Commands

### CLI

```bash
wrangler --version
wrangler whoami
wrangler deployments list --name <worker>
wrangler versions list --name <worker>
wrangler tail <worker> --format json
wrangler kv namespace list
wrangler r2 bucket list
wrangler d1 list
wrangler pages project list
wrangler secret list
# Writes: read the Worker or record first; show the change and get approval.
wrangler deploy
```

### API

```bash
# Scoped API token; never echo it.
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/user/tokens/verify"
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/zones?name=<zone>"
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/zones/<zone_id>/dns_records?per_page=20"
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/accounts/<account_id>/workers/scripts"
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/accounts/<account_id>/audit_logs?per_page=20"
# DNS write: read the record first; show the change and get approval.
curl -s -X PATCH -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  -H "Content-Type: application/json" \
  "https://api.cloudflare.com/client/v4/zones/<zone_id>/dns_records/<record_id>" \
  -d '{"content":"<new-target>"}'
```

## Safety rules

- Never print secrets: no API token, global API key, origin certificate, Worker secret value or `wrangler secret` value in output or logs.
- Least privilege: scope tokens to the exact account, zone and permission; prefer read-only for investigation; never use the global API key for routine work.
- Read before write: list/get, then show the record, Worker version or rule and get approval before create, update, deploy or delete.
- Destructive calls (delete zone, DNS record, Worker, R2 bucket, KV namespace or D1 database, purge cache) need explicit confirmation and a named target.
- Never disable SSL/TLS, WAF, bot protection or audit logging; never open a firewall rule to all traffic without review.
- Treat Worker logs and analytics as sensitive; redact personal data and tokens before quoting.

## Dirgha here

Dirgha gates each Cloudflare call before it runs, records a signed receipt of the allowed or denied action, and scans DNS, Workers and firewall configuration for exposed secrets, open rules and unapproved changes.
