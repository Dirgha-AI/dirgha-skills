---
name: dataset-review
description: Use when labels in a training dataset need an independent review without human reviewers - run the three blind agent reviewers, measure pairwise Cohen's kappa, accept 2-of-3 majorities with dissent recorded, adjudicate 1-1-1 splits, and fail closed with --require-reviewed.
license: Apache-2.0
---

# Dataset review (agentic, three blind reviewers)

The review protocol replaces a two-person human review with three independent
agent reviewers from different model families. It is at least as strict: blind
labels, measured agreement, recorded dissent, a fourth adjudicator for splits,
per-row provenance and a fail-closed gate.

## When to use

- A dataset's labels are machine-written and need an independent check before
  training or before a model card claims review.
- A run must prove which rows were reviewed, by which models, with what
  agreement.

## Protocol

1. **Stratified sample** — `dirgha train review --config train.yaml --sample 300`
   covers every reason code, every language and every `hard_case` tag. The
   sample file `review_sample.jsonl` carries only the blind context and the
   prompt hash, never the existing label.
2. **Three blind reviewers** — `particle-1`, `deepseek-v4.1-flash-1214`,
   `zai/glm-5.4` (one per family). Each labels the sample blind to the existing
   label and to the others. Verdicts go to `verdicts/<reviewer-id>.jsonl` with
   `id`, `decision`, `reason_code`, `confidence`, `prompt_sha256`, `seed`,
   `date`.
3. **Agreement** — pairwise Cohen's kappa for all three pairs plus each
   reviewer against the existing machine label. Every number goes in
   `review_report.json` and the run envelope.
4. **Verdict** — unanimous accepts; 2-of-3 majority accepts with the dissent
   recorded; a 1-1-1 split goes to a fourth adjudicator agent (a different
   family, default `subquadratic/subq-savant-1.4`) which writes the final label
   with a reason. The disagreement list is kept in `disagreements.jsonl`.
5. **Fail-closed gate** — `--require-reviewed` accepts only rows with an
   accepted verdict (unanimous, majority or adjudicated) whose label matches
   the dataset row. Missing verdicts, hash mismatches or an unavailable
   reviewer fail the run with a named reason; no model is silently substituted.
6. **Card line** — "labels reviewed by three independent agent reviewers
   (particle-1, deepseek-v4.1-flash-1214, glm-5.4), pairwise kappa X-Y,
   adjudicated by Z; no human review". Never write "human-reviewed".

## Protocol evaluation

Run the reviewers on a seeded set of deliberately wrong labels; the majority
must catch them. If it does not, the protocol fails and the labels are not
trusted.

## Commands

```bash
dirgha train review --config train.yaml --sample 300 --verdicts-dir review/verdicts
dirgha train review --config train.yaml --sample 300 --verdicts-dir review/verdicts \
  --adjudicator-verdicts review/adjudication.jsonl --require-reviewed
```

## Rules

- Reviewers never see the existing label, the rationale or each other's verdict.
- Record provenance per row: reviewer model ids, prompt hash, seed, date, verdict.
- Keep every disagreement; never delete the dissent list.
- A configured reviewer that is unavailable fails the run; do not substitute.
