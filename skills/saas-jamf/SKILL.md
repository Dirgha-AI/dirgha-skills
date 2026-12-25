---
name: saas-jamf
description: Use when an agent needs to inspect or operate Jamf Pro - confirm the instance and API role, read computers, mobile devices, policies and smart groups, call the Jamf Pro API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Jamf Pro

Jamf Pro manages Apple devices (Macs, iPhones, iPads, Apple TV) through the Jamf Pro API (`/api/v1/...`, `/api/v2/...`) and the Classic API (`/JSSResource/...`). The `jamf` binary on a managed Mac runs local inventory and policy checks; server-side reads and writes go through the APIs with a bearer token or OAuth client credentials.

## When to use

- Confirm the Jamf Pro instance, API role and token before any call.
- Read computers, mobile devices, smart groups, policies, configuration profiles and extension attributes.
- Read device inventory, compliance and policy status.
- Run a policy, update a device record or change a group after review and explicit approval.
- Not for: wiping, locking or erasing devices, deleting policies or profiles, or changing SMTP, SSO or security settings without a human owner.

## Preconditions

- Credentials come from a Jamf Pro API client (OAuth 2.0 client credentials) or a bearer token from `POST /api/v1/auth/token`; the `jamf` binary uses the device's management enrollment. Never print the password, client secret, bearer token or device user personal data.
- Confirm the instance and API role first: `GET https://<instance>.jamfcloud.com/api/v1/computers-inventory?page-size=1` and `GET https://<instance>.jamfcloud.com/api/v1/accounts`.
- Least privilege: use an API client or account with the exact privileges the task needs (read-only for inventory); prefer read-only for investigation; never use a full administrator account for routine reads.
- CLI: `jamf` binary on managed Macs (`jamf help`) and `curl` for the APIs. API: Jamf Pro API (`https://<instance>.jamfcloud.com/api/v1/...`) and Classic API (`/JSSResource/...`).

## Commands

### CLI

```bash
jamf help
jamf checkJSSConnection
jamf recon
jamf policy
jamf manage
# Server-side reads use curl against the Jamf Pro API; see the API block.
```

### API

```bash
# OAuth client credentials: request a token and never echo the secret.
curl -s -X POST "https://<instance>.jamfcloud.com/api/oauth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$JAMF_CLIENT_ID&grant_type=client_credentials&client_secret=$JAMF_CLIENT_SECRET"
curl -s -H "Authorization: Bearer $JAMF_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<instance>.jamfcloud.com/api/v1/computers-inventory?page-size=10"
curl -s -H "Authorization: Bearer $JAMF_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<instance>.jamfcloud.com/api/v1/computers-inventory/<computer-id>"
curl -s -H "Authorization: Bearer $JAMF_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<instance>.jamfcloud.com/api/v1/mobile-devices?page-size=10"
curl -s -H "Authorization: Bearer $JAMF_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<instance>.jamfcloud.com/JSSResource/policies"
curl -s -H "Authorization: Bearer $JAMF_ACCESS_TOKEN" -H "Accept: application/json" \
  "https://<instance>.jamfcloud.com/JSSResource/computers"
# Writes: read the device or policy first; show the action and get approval.
curl -s -H "Authorization: Bearer $JAMF_ACCESS_TOKEN" \
  -X POST "https://<instance>.jamfcloud.com/JSSResource/computercommands/command/<command>/id/<computer-id>"
```

## Safety rules

- Never print secrets: no password, client secret, bearer token, device serial number or user personal data in output or logs.
- Least privilege: use an API client or account with the exact privileges the task needs; prefer read-only for investigation; never use a full administrator account for routine reads.
- Read before write: read the device, policy or group, then act. Show the device name, serial, action and reason and get approval before any remote command or policy change.
- Destructive calls (wipe, lock, erase, delete a policy or profile, remove a device) erase or lock a person's device; they need explicit confirmation and a named target.
- Bound every list with `page-size` and filters; never export the full device inventory or user data into a conversation or an unapproved file.
- Treat device inventory, user and location data as personal data; mask or exclude it in output and never change SSO, SMTP or security settings without a human owner.

## Dirgha here

Dirgha gates each Jamf Pro call before it runs, records a signed receipt of the allowed or denied action, and scans API clients and device actions for over-broad privileges, unapproved wipes and policies without an owner.
