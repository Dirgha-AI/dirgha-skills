---
name: saas-resend
description: Use when an agent needs to send or inspect email with Resend - confirm the domain, list sent emails, send a reviewed email with an idempotency key, use the resend CLI or REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Resend

Resend is an email API and CLI. The `resend` CLI and the REST API at `https://api.resend.com` send email, inspect delivery and manage sending domains. Sending email is an external action, so it needs explicit approval.

## When to use

- Confirm the sending domain is verified and list recent emails.
- Send a reviewed email or batch with an idempotency key.
- Inspect a sent email's status or cancel a scheduled email.
- Not for: sending email without approval, changing DNS records, deleting domains or changing billing without a human owner.

## Preconditions

- Credentials come from `RESEND_API_KEY` in the environment or `resend login`; never print, echo or log the key.
- Confirm the domain and recent sends first: `resend domains list` or `GET https://api.resend.com/domains`.
- Least privilege: use a sending-only API key scoped to the approved domain; never use an account admin key for routine sends.
- CLI: Resend CLI (`resend --version`). API: `https://api.resend.com/...` with `Authorization: Bearer $RESEND_API_KEY` and a `User-Agent` header on raw HTTP.

## Commands

### CLI

```bash
resend --version
resend login
resend domains list
resend emails list
resend emails send --from "<sender@verified-domain>" --to "<recipient@example.com>" --subject "<subject>" --text "<body>" --idempotency-key <key>
resend emails get <email-id>
resend emails cancel <email-id>
```

### API

```bash
# Never echo the key. Raw HTTP requires a User-Agent header; sends take an Idempotency-Key.
curl -s -H "Authorization: Bearer $RESEND_API_KEY" -H "User-Agent: dirgha-skill/1.0" \
  https://api.resend.com/domains
curl -s -H "Authorization: Bearer $RESEND_API_KEY" -H "User-Agent: dirgha-skill/1.0" \
  -H "Content-Type: application/json" -H "Idempotency-Key: <key>" \
  -X POST https://api.resend.com/emails \
  -d '{"from":"<sender@verified-domain>","to":["<recipient@example.com>"],"subject":"<subject>","text":"<body>"}'
curl -s -H "Authorization: Bearer $RESEND_API_KEY" -H "User-Agent: dirgha-skill/1.0" \
  https://api.resend.com/emails/<email-id>
```

## Safety rules

- Never print secrets: no API key, `Authorization` header or recipient list containing personal data in output or logs.
- Least privilege: use a sending-only key scoped to the approved domain; never use an account admin key for routine sends; rotate a key that may have leaked.
- Read before write: confirm the verified domain and sender address, read the recipient, subject and body, then send. Show the from, to, subject and body and get explicit approval before any external send.
- Always pass an idempotency key so a retry cannot send a duplicate; never loop on a failing send.
- Never put secrets, credentials or unnecessary personal data in a subject, body or attachment; redact before sending.
- Destructive calls (deleting a domain, deleting an API key, cancelling a scheduled send) need explicit confirmation and a named target.

## Dirgha here

Dirgha gates each Resend action before it runs, records a signed receipt of the allowed or denied send, and scans recipients, templates and logs for leaked secrets, personal data and unapproved external sends.
