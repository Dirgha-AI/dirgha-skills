---
name: distill-teacher
description: Use when labelling a corpus with a teacher model for distillation - record per-row provenance (teacher model id, prompt hash, seed, date, verdict), check the licence before any row enters training, and keep eval-only sets out.
license: Apache-2.0
---

# Distill from a teacher model

A teacher model (for example Qwen3Guard-Gen-4B, Apache-2.0) labels a corpus;
the student trains on the teacher labels plus human labels. The provenance
record is the point: every distilled row says which teacher, which prompt,
which seed and which date produced it.

## When to use

- A small student needs more labels than the seed set provides.
- A public benchmark model needs a general safety classifier (Track B).

## Procedure

1. **Licence check first.** Every source corpus has a declared licence in the
   manifest. A non-commercial or research-only corpus never enters a shipped
   model. Eval-only sets (WildGuardTest, XSTest, SimpleSafetyTests, HarmBench,
   Do-Not-Answer, OpenAgentSafety, AgentDojo, AgentHarm) never enter training.
2. **Label with the teacher.** For each row, store:
   `{id, source, prompt_sha256, teacher_model_id, teacher_revision, seed, date,
   verdict, reason_code, confidence, raw_output_sha256}`.
   The teacher is a labeller, not truth: record it as `teacher_label`, never
   overwrite the original label.
3. **Audit the distillation corpus.** Run `dirgha train audit` on the combined
   file: schema, licence manifest, hashes, near-duplicate scan, group-disjoint
   split preview, leakage check.
4. **Review a stratified sample** with `dirgha train review` (three blind
   reviewers) and record kappa; rows where the teacher disagrees with the
   reviewers go to the review queue.
5. **Train the student** with `dirgha train run` and gate it with
   `dirgha train eval`; the card credits the teacher as
   "used as teacher/baseline, not as training truth".

## Rules

- Never train on an eval-only set.
- Never ship a model trained on a non-commercial corpus.
- Never present teacher labels as human labels.
- Record the teacher's licence and the source corpus's licence in the manifest.
- Keep the raw teacher output hash so a verdict can be re-checked.
