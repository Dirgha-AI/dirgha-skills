---
name: labs
description: Use when executing or extending Dirgha Labs (in the Science repo) - define a JobSpec, pick a sandbox provider under the fail-closed placement policy, run parallel simulation jobs, verify citations from a single-request corpus read, and emit signed receipts or evidence packs. Also use when deciding whether a workload belongs in Labs instead of a product repo.
license: Apache-2.0
---

# Labs - sovereign sandbox execution for research

Labs is the execution layer inside Dirgha Science: it takes a `JobSpec`, decides
where it may run, executes it in a sandbox, records the `JobResult`, and can seal
the run with an attestation and a signed receipt. The evidence pipeline reads a
whole corpus in one long-context request and re-checks every quote before
anything is accepted.

## When to use

- A task needs to run code, simulations or model calls under a placement policy.
- A research result needs to be verifiable offline (receipt, evidence pack).
- A corpus must be read in one request and cited claims verified.
- You are deciding whether work belongs in Labs rather than Sancho or a service.

Not for: patient-facing UI (use `sancho`), pure docs, or anything needing real
wet-lab hardware (no instruments are connected; the campaign loop is simulation-only).

## The contract

Every unit of work is a `JobSpec` and every outcome a `JobResult`.

```
JobSpec:   job_id, tool, image_digest, inputs[], data_class,
           provider_hint, timeout_seconds, max_parallel,
           replay_level, budget_tokens, seed
JobResult: job_id, exit_code, provider, image_digest, stdout_sha256,
           artifacts[], usage{}, attestation, started_at, finished_at
```

Schemas are the source of truth: `packages/contracts/schema/*.json`. Validate
before dispatch; never hand-copy a schema.

## Placement policy (fail closed)

| Data class | On-device | Self-hosted | Cloud |
|---|---:|---:|---:|
| public | yes | yes | yes |
| deidentified | yes | yes | contract required |
| personal | yes | yes | no |
| clinical | yes (encrypted) | yes (encrypted) | no |

Unknown provider or unknown data class = deny. `decide()` in
`services/sandbox-runner/.../policy.py` is the only source of `ok`.

## Providers

`local-process` (default), `local-container`, `opencode`, `self-hosted-k8s`,
`runpod`, `daytona`. Cloud adapters fail closed without credentials and never
fake dispatch. Register a new provider by adapter + policy entry; never by a
hidden fallback.

## Run a batch

```python
from sandbox_runner.contracts import JobSpec, DataClass
from sandbox_runner.scheduler import run_batch
from sandbox_runner.providers import LocalProcessProvider

specs = [JobSpec(job_id="j1", tool="echo", image_digest="sha256:local",
                 inputs=["hi"], data_class=DataClass.PUBLIC)]
results = run_batch(specs, LocalProcessProvider(), max_parallel=4,
                    ledger_path=Path("out/jobs.jsonl"))
```

Merge is deterministic by `job_id`; policy is checked for the whole batch before
anything is dispatched; every result goes to the JSONL ledger.

## Evidence pipeline

1. Fetch or load the corpus (Europe PMC client; licence allowlist).
2. One long-context request sees the whole attached corpus (no chunking, no RAG).
3. The model returns an evidence map citing `paper_id` + `record_id` + a verbatim quote.
4. `verify_evidence_map` keeps verbatim quotes, corrects edge drift to the
   longest verbatim span, drops everything else, prunes conflicts, and
   re-validates. Nothing unverified is accepted.
5. Persist the map, the verifier report and the run metadata; failed runs too.

State the record count actually sent, never "the entire corpus" unless it is.

## Receipts and replay

- Canonical JSON (sorted keys, compact) + Ed25519 signature + payload hash.
- Three replay levels: offline example, recorded response, recorded corpus+response.
- Model replay is a diff with a new run id, never bit-equality.
- Prefer no client-side trust: verify receipts in the CLI/offline.

## Repo map (Science)

| Path | What |
|---|---|
| `dirgha_science/labs/` | contracts, policy, providers, scheduler, receipts, lifecycle, evidence, contextdesk |
| `examples/` | sealed task packs (medical-evidence, medical-imaging, lab-simulation) |
| `skills/` | install instructions for optional backends (no installs by default) |
| `docs/` | ARCHITECTURE, PARITY-PLAN, MASTER-PLAN, TESTING |

## Reference stack

| Need | Top public repo | Licence (verify) | Mode |
|---|---|---|---|
| Physics sim | `google-deepmind/mujoco` | Apache-2.0 | dependency (disposable venv) |
| Lab automation | `PyLabRobot/pylabrobot` | MIT | dependency (optional) |
| Workcell execution | `AD-SDL/wei` | MIT | pattern |
| Lab planner | `the-matter-lab/atlas` | MIT | pattern/sidecar |
| Imaging | `Project-MONAI/MONAI`, `MIC-DKFZ/nnUNet` | Apache-2.0 | dependency (optional) |
| Radiomics | `AIM-Harvard/pyradiomics` | BSD-3-Clause | dependency (optional) |
| Survival | `CamDavidsonPilon/lifelines` | MIT | dependency (optional) |
| Molecules | `rdkit/rdkit` | BSD-3-Clause | dependency (optional) |
| Local isolation | `firecracker-microvm/firecracker` | Apache-2.0 | dependency |
| Cloud sandbox | `daytonaio/daytona` | verify | dependency (key-gated) |
| Multi-cloud jobs | `skypilot-org/skypilot` | Apache-2.0 | dependency (optional) |
| Provenance | `in-toto/in-toto`, `sigstore/fulcio`, `slsa-framework/slsa` | Apache-2.0 | dependency |

## Gaps (honest)

No real wet-lab execution; cloud dispatch is fail-closed stubs without keys;
medical backends are lazy and unexecuted on this host; parity matrix is partial.
See `docs/PARITY-PLAN.md`.

## Verify

Run `make check-local` in the checkout and read `docs/TESTING.md` for what each
gate covers. Quote the output; never a remembered number.
