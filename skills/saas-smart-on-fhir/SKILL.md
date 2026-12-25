---
name: saas-smart-on-fhir
description: Use when an agent needs to inspect or operate SMART on FHIR - confirm the FHIR server and launch context, run the OAuth 2.0 authorization code or backend services flow, call FHIR resources with scoped tokens, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# SMART on FHIR

SMART on FHIR is the OAuth 2.0 profile for FHIR apps and backend services. Clients discover endpoints at `/.well-known/smart-configuration`, launch with authorization code plus PKCE for user-facing apps or `private_key_jwt` client credentials for backend services, and call FHIR R4 resources with scoped tokens. No first-party CLI exists; use `curl`, `fhirclient` or a SMART client library.

## When to use

- Confirm the FHIR base URL, SMART configuration, launch context and scopes before any call.
- Run the authorization code plus PKCE flow for a user-facing app, or the backend services JWT flow for a headless job.
- Read `Patient`, `Encounter`, `Observation`, `Condition`, `MedicationRequest` and `DocumentReference` with scoped tokens.
- Refresh or introspect a token and verify granted scopes and patient context.
- Not for: requesting broad `system/*.*` scopes for routine reads, bypassing consent, or exporting PHI without a human owner.

## Preconditions

- Credentials come from a registered SMART client (`client_id`, redirect URI, JWKS for backend services) and the token endpoint in the SMART configuration. Never print client secrets, private keys, access tokens, refresh tokens or PHI.
- Confirm the FHIR server and SMART configuration first: `GET https://<fhir-base>/.well-known/smart-configuration` and `GET https://<fhir-base>/metadata`.
- Least privilege: request only the scopes the task needs (`patient/*.read`, `user/*.read`, `system/*.read`); prefer read-only; use PKCE and short-lived tokens; never use a wildcard write scope.
- CLI: no first-party SMART CLI; use `curl` or a SMART client library (`fhirclient` for Python, `client-js` for JavaScript). API: SMART App Launch 2.x and SMART Backend Services over OAuth 2.0 and FHIR R4.

## Commands

### CLI

```bash
# No first-party SMART CLI: use curl or a SMART client library.
curl -s "https://<fhir-base>/.well-known/smart-configuration" | jq '{authorization_endpoint, token_endpoint, scopes_supported}'
curl -s "https://<fhir-base>/metadata" | jq '.rest[0].security'
# Authorization code + PKCE: open the authorize URL in a browser and capture the code.
# https://<authorization_endpoint>?response_type=code&client_id=<client-id>&redirect_uri=<redirect-uri>&scope=launch/patient%20patient/*.read%20openid%20fhirUser&state=<state>&aud=https://<fhir-base>&code_challenge=<challenge>&code_challenge_method=S256
python3 -c '
import base64, hashlib, os
verifier = base64.urlsafe_b64encode(os.urandom(32)).rstrip(b"=").decode()
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
print("verifier:", verifier)
print("challenge:", challenge)
'
```

### API

```bash
# Exchange the authorization code for a scoped token; never echo the token or secret.
curl -s -X POST "$SMART_TOKEN_ENDPOINT" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=authorization_code&code=<code>&redirect_uri=<redirect-uri>&client_id=$SMART_CLIENT_ID&code_verifier=<verifier>"
# Backend services: sign a client assertion JWT with your private key and exchange it.
curl -s -X POST "$SMART_TOKEN_ENDPOINT" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer&client_assertion=<signed-jwt>&scope=system/Patient.read"
curl -s -H "Authorization: Bearer $SMART_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<fhir-base>/Patient/<patient-id>"
curl -s -H "Authorization: Bearer $SMART_ACCESS_TOKEN" -H "Accept: application/fhir+json" \
  "https://<fhir-base>/Observation?patient=<patient-id>&_count=10"
# Introspect the token to confirm scopes, patient and expiry.
curl -s -X POST "$SMART_INTROSPECTION_ENDPOINT" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "token=$SMART_ACCESS_TOKEN&client_id=$SMART_CLIENT_ID"
```

## Safety rules

- Never print secrets or PHI: no client secret, private key, access token, refresh token, patient name, MRN or clinical data in output or logs.
- Least privilege: request only the scopes the task needs; prefer read-only; use PKCE and short-lived tokens; never use a wildcard write scope.
- Read before write: read the patient and the target resource, then write. Show the launch context, scopes, resource, change and reason and get approval before writing.
- Destructive calls (write clinical data, revoke a token, change scopes, export PHI) need explicit confirmation, a named target and a human owner with a signed agreement.
- Validate `aud`, `iss`, `state`, `nonce` and redirect URI on every flow; never disable TLS verification or accept a token from an unexpected issuer.
- Treat all clinical data as protected health information; log only resource IDs and status codes, redact before sharing and never send PHI to a third-party model or service without approval.

## Dirgha here

Dirgha gates each SMART on FHIR authorization and FHIR call before it runs, records a signed receipt of the allowed or denied action, and scans client scopes, redirect URIs and token use for over-broad access, missing PKCE and PHI leaving the boundary.
