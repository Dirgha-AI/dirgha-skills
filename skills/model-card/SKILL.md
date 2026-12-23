---
name: model-card
description: Use when a trained model needs a model card, dataset card, cost ledger or signed receipt generated from the run record - no TBD fields, honest label provenance, offline-verifiable Ed25519 envelope.
license: Apache-2.0
---

# Model card, dataset card and receipt

Cards are generated from the run record, not written by hand. Every field
traces to a file with a hash.

## When to use

- A fine-tune finished (or failed) and needs its record written.
- Someone must verify the run offline without trusting the runner.

## Procedure

1. **`dirgha train card --config train.yaml`** writes `model_card.md` and
   `dataset_card.md` from `evidence/audit.json`, `eval_report.json`,
   `review_report.json`, `gate.json`, `cost_ledger.json` and `receipt.json`.
2. **`dirgha train receipt --config train.yaml --sign --generate-key --key-file <priv.pem>`**
   builds the hash-chained envelope (`manifest.json`, `events.jsonl`,
   `receipt.json`) over the run artifacts and signs the head with Ed25519.
   The format is the Dirgha Science envelope (`dirgha_science.envelope`), not a
   new one.
3. **`dirgha train verify --run-dir <run> --pub-key-file <pubkey.pem>`** re-hashes
   the task seal, the event chain and every evidence file offline. Exit 0 only
   when the signature verifies (`trust: ed25519-verified`).

## What the model card must say

- Base model and licence; "Trained with Unsloth".
- Dataset files, rows, licences and sha256; group-disjoint split; eval-only
  files never in training.
- Label provenance: "labels reviewed by three independent agent reviewers
  (particle-1, deepseek-v4.1-flash-1214, glm-5.4), pairwise kappa X-Y,
  adjudicated by Z; no human review". Never "human-reviewed".
- Evaluation table with every baseline and the adapter on holdout and hard test,
  gate checks pass/fail, per-language results, ECE.
- Limitations: synthetic data, machine labels, 50-row hard test, uneven
  language coverage.
- Cost ledger: hardware, GPU-hours, $0 spend, quota.
- Receipt: scheme, head hash, verify command.

## Rules

- No TBD, TODO or placeholder fields.
- Never commit a private key; publish only the public key.
- Never claim a gate passed unless `gate.json` says `passed: true`.
- Never quote a number that is not in `eval_report.json`.
