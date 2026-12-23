---
name: finetune-qlora
description: Use when scaffolding or running a QLoRA fine-tune with Unsloth through Dirgha Train - write train.yaml, audit the dataset, generate the Kaggle notebook, run the epoch ablation, and keep the run receipted.
license: Apache-2.0
---

# Fine-tune with QLoRA (Dirgha Train)

Dirgha Train wraps Unsloth, TRL and PEFT so a fine-tune leaves a receipt: dataset
hashes, licence manifest, group-disjoint split, eval gate, model card, cost
ledger and an Ed25519-signed run envelope that verifies offline.

## When to use

- A small model (≤2B) needs a QLoRA adapter on a labelled JSONL dataset.
- The run must be reproducible and checkable by someone who does not trust the
  runner's report.
- The compute budget is $0: Kaggle free tier (30 GPU h/week), never the laptop,
  never a rented GPU, never Instabox Pro without an explicit go.

Not for: pretraining, RLHF, or anything that needs more than one GPU.

## Procedure

1. **Write `train.yaml`** (base model, method, seed, dataset paths + licences,
   hyperparameters, split policy, gate thresholds, cost cap). Defaults:
   `Qwen/Qwen2.5-Coder-1.5B-Instruct`, QLoRA 4-bit NF4, r=16, alpha=32,
   dropout 0.05, lr 2e-4 cosine, warmup 0.05, epochs `[1, 3]`, batch 4 x grad
   accum 2, max seq 2048, seed 42, `cost.cap_usd: 0`.
2. **`dirgha train init --config train.yaml`** — creates the run dir, the sealed
   task (`task.md`, `evaluate.py`, `spec.json`) and `gates.yaml`.
3. **`dirgha train audit --config train.yaml`** — schema + charter validation,
   licence manifest (a non-commercial or undeclared licence fails closed),
   sha256 per file, near-duplicate scan, group-disjoint split preview, leakage
   check. Eval-only files never enter training.
4. **`dirgha train split --config train.yaml`** — writes `train.jsonl`,
   `holdout.jsonl`, `hard_test.jsonl` and `splits.json`; groups stay whole.
5. **`dirgha train run --config train.yaml --backend unsloth --hardware kaggle`**
   — generates the Kaggle kernel folder (notebook, `train_unsloth.py`,
   `train_config.json`, `gates.json`, `kernel-metadata.json`, dataset metadata)
   with the seed, rank, alpha, lr, epochs and dataset hashes baked in.
   Add `--submit` to push with the Kaggle CLI; without credentials it fails
   closed and prints exactly what is missing.
6. **`dirgha train eval --config train.yaml --predictors rules,tfidf,adapter:<base> --adapter-path <dir>`**
   — baselines and adapter on holdout + hard test; gate verdict in `gate.json`.
7. **`dirgha train export --config train.yaml --format gguf,onnx`** — writes the
   export and parity-check scripts (run them on the GPU host, not the laptop).
8. **`dirgha train card`**, **`dirgha train receipt --sign --generate-key --key-file <priv.pem>`**,
   **`dirgha train verify --run-dir <run> --pub-key-file <pubkey.pem>`**.

## Rules

- Never train on the laptop; never spend money on this path.
- Never put an eval-only file in the training split; the audit fails closed.
- Never edit `task/evaluate.py` after `init`; its sha256 is pinned in the receipt.
- Never commit a private key; publish only `pubkey.pem`.
- The model card says "Trained with Unsloth" and credits the base model licence.
- If the gate fails, the next move is a data diagnosis, not a bigger model.
