---
name: sancho
description: Use when building, extending, auditing, demoing or pitching Sancho (clinical intake, clinician review, research plan, receipts) or any clinic-facing app. Routes the request to one surface recipe (intake, scheduling, clinician, consent, FHIR/ABDM, comms, billing, audit), names the open-source component per capability, and enforces the clinical guardrails.
license: Apache-2.0
---

# Sancho - clinic-facing clinical platform

Sancho is a voice-first clinical intake and research platform (patient speaks or
types -> structured intake -> red-flag screen -> clinician review -> signed
artifacts). It runs as an offline-first PWA against a Hono API, with a governed
ADK crew sidecar for clinical agents. This skill tells you which surface to
touch, which recipe to follow, and which public component (if any) fits.

## Preconditions

- Read the target repo's `AGENTS.md` and `README.md` first; it is the source of truth.
- Never put a test count in a README. Test evidence belongs in `docs/TESTING.md`.
- No secrets in the client, ever. Provider keys live server-side only.

## Route the request first

| The user asks for | Surface | Recipe |
|---|---|---|
| Patient talks/types, symptoms, red flags | intake | 01 |
| Book, reschedule, reminders, calendar | scheduling | 02 |
| Review queue, approve/reject, notes | clinician | 03 |
| Consent, sharing, family, deletion | consent | 04 |
| FHIR export, HIS/EMR, ABDM, claims | interop | 05 |
| WhatsApp/SMS/voice messages | comms | 06 |
| Pricing, pilots, contracts | billing | 07 |
| Audit log, trace, regulator view | audit | 08 |

If two surfaces apply, split the request into one recipe per surface and deliver
them as separate changes.

## Recipes (each is a contract)

**01 Intake.** Offline-first capture; exact patient words preserved; deterministic
red-flag rules before any model; unclear answers flagged, never smoothed into a
diagnosis. Acceptance: works offline, red flags route to emergency, no diagnostic
language. Reference: `apps/web/src/intake/`.

**02 Scheduling.** Slot model, timezone-safe, no PHI in calendar event bodies.
Google Calendar sync is flag-gated (`VITE_GOOGLE_CALENDAR_ENABLED`). Acceptance:
double-booking impossible, cancellation audited. Reference: `apps/web/src/appointments/`.

**03 Clinician review.** Queue from the case store, per-item approve/reject with a
reason, server-enforced approval (never client-only in production), exact quote +
source record side by side. Acceptance: no action without approval, every decision
audited. Reference: `apps/web/src/clinician/`, `apps/web/src/clinician/model/`.

**04 Consent.** Purpose-scoped consent, expiry, revocation that propagates, a
deletion register. Acceptance: revoked consent blocks the next action; deletion
verified. Reference: `apps/web/src/consent/`, `apps/web/src/delete/`.

**05 Interop.** FHIR R4 export first (validate with the NRCeS/HL7 validator), then
HIS connectors (HL7 v2 or FHIR), then ABDM M1-M3 (ABHA, HIP, HIU), then NHCX claims.
Acceptance: validator 0 errors on fixtures; no Condition/DiagnosticReport created from
model output. Reference: `apps/web/src/export/`, `packages/` FHIR builders.

**06 Comms.** WhatsApp/SMS/voice with opt-out and template messages; no PHI in
message bodies. Acceptance: opt-out honoured, delivery failure visible.

**07 Billing.** Hospitals buy by contract/PO, not checkout; developers can be
usage-based. Do not fake a payment integration. Acceptance: no implied payment
where none exists.

**08 Audit.** Append-only ledger, exportable, regulator-readable trace. Acceptance:
reconstruct one decision from the log alone. Reference: `apps/web/src/regulator/`.

## Guardrails (hard rules)

1. Not a medical device; no diagnosis, no treatment recommendation, no doses.
2. The clinician decides; the machine gathers and checks.
3. Preserve exact words; never silently normalise a patient's answer.
4. Fail closed: missing consent, missing approval or missing key = refuse.
5. Synthetic demo data only in public repos; no real patient data.
6. Voice is one input, not the product.

## Reference stack - peer per capability

Adopt one per capability; never two. Licence must be checked via the GitHub API
before adoption. Copyleft (GPL/AGPL) = external process only, never vendored.

| Capability | Top public repo | Licence (verify) | Mode |
|---|---|---|---|
| Voice transport | `livekit/agents` | Apache-2.0 | dependency |
| Voice agent loop | `pipecat-ai/pipecat` | BSD-2-Clause | dependency or pattern (evaluate) |
| ASR/TTS | Sarvam API; self-host `faster-whisper`, `kokoro` | mixed / MIT / Apache-2.0 | dependency |
| FHIR server | `hapifhir/hapi-fhir` | Apache-2.0 | dependency |
| Healthcare app platform | `medplum/medplum` | Apache-2.0 | pattern or dependency |
| EMR reference | `openmrs/openmrs-core` | MPL-2.0 | pattern; external only if extended |
| Identity | `keycloak/keycloak` | Apache-2.0 | dependency |
| Durable jobs | `temporalio/temporal` | MIT | dependency |
| Imaging | `Project-MONAI/MONAI` | Apache-2.0 | dependency (optional extra) |
| Lab automation | `PyLabRobot/pylabrobot` | MIT | dependency (optional extra) |
| ABDM / NHCX | official sandbox SDKs | mixed | build against sandbox |

Full notes per repo: `references/` next to this file (wave 2 splits each into a
standalone skill once the shortlist is confirmed).

## Where the code lives

- Product: `Dirgha-AI/sancho` (web PWA, API, crew sidecar).
- Research/execution substrate: `Dirgha-AI/science` (Labs) - see the `labs` skill.
- Skills and docs: `Dirgha-AI/dirgha-skills`.

## Honest gaps

No IdP/SSO/MFA, no billing, no ticketing, no ABDM/NHCX, server-enforced approval
is not wired, research brief is a labelled replay, no clinical validation. See
`docs/GAP-MATRIX` in the product repo when present.

## Verify

Run the repo's own gates (`npm run gates` for the web app) and quote their
output. Never claim a number you did not just measure.
