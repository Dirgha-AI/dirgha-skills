---
name: ai-training-index
description: Use when an agent needs to find, compare or cite training or inference-engineering resources for AI models - training libraries, frameworks, trainers, recipes, datasets, reports or benchmarks (LLM pretraining, post-training or RL, small or tool-use LLMs, audio and voice, vision and video, computer-use and robotics action models), or serving engines, kernels, quantization, speculative decoding, KV cache and inference optimization tools.
---

# AI Training Index

Dirgha Science - AI Training Index is a link-verified catalogue of **583**
AI resources across seven sections: **sections 01-06** index training
resources (verified 2026-12-20) and **section 07** indexes inference
engineering (verified 2026-12-21). In total: **428 GitHub-backed rows over 394
unique repositories**, 0 dead links, plus papers, datasets, reports, benchmarks
and curated lists. The canonical data is `entries.json` in the Dirgha Science
repository:

- Human view: https://github.com/Dirgha-AI/science/tree/master/index
- Canonical data: https://raw.githubusercontent.com/Dirgha-AI/science/master/index/entries.json

## When to use

- "Find a library / trainer / recipe / dataset for training X."
- "Which repo actually trains a GRPO model / a VLA policy / a TTS voice?"
- "Compare the options for fine-tuning, pretraining, audio, vision or computer-use models."
- "Which serving engine, kernel, quantization method, speculative-decoding or KV-cache tool should I use for inference?"
- "Give me a verified source for AI training or inference-engineering resources to cite."
- "What is the technique behind this trainer or recipe, which lab ships it, and
  does it conflict with the rest of the stack?" - that is the technique-level
  companion described under [Companion](#companion-technique-level-detail).

## How to query

1. Fetch the data once per session (it is a small JSON list):

```bash
curl -fsSL -o ati.json \
  https://raw.githubusercontent.com/Dirgha-AI/science/master/index/entries.json
```

2. Filter with `jq` or any JSON tool. Examples:

```bash
# Section 02 (post-training) trainers only
jq -r '.[] | select(.domain | startswith("02")) | select(.type == "Trainer")
       | [.name, .url, (.stars_verified|tostring)] | @tsv' ati.json

# Keyword search across name and description
jq -r '.[] | select((.name + " " + .what) | test("grpo"; "i"))
       | [.name, .url, .type, .verified_on] | @tsv' ati.json

# Section 07 (inference engineering) engines only
jq -r '.[] | select(.domain | startswith("07")) | select(.type == "Engine")
       | [.name, .url, (.stars_verified|tostring)] | @tsv' ati.json

# Highest-starred verified repos in any section
jq -r 'map(select(.github != null and .verified == true))
       | sort_by(.stars_verified) | reverse | .[0:15][]
       | [.name, .url, (.stars_verified|tostring)] | @tsv' ati.json
```

3. Answer with name, URL, type and (when GitHub) the verified star count. Say
   which section it came from (01 pretraining, 02 post-training/RL, 03 small and
   tool-use LLMs, 04 audio and voice, 05 vision and video, 06 computer-use and
   VLA, 07 inference engineering). If the fetch fails, say the index is
   unreachable - do not invent rows.

## Row fields

`name`, `url`, `type` (Library, Framework, Trainer, Kernel, Tool, Recipe,
Dataset, Report, Paper, Benchmark, List), `what` (one factual line), `stars`
(the table value), `section`, `domain`, `github` (`owner/repo` or null),
`verified` (true for resolved GitHub links), `stars_verified`, `archived`,
`pushed_at`, `license`, `verified_on`, `head_sha` (the GitHub HEAD commit seen at
verification; the commit-pinned record per repo - description, topics, repository
size, README hash - is in `index/snapshots/manifest.jsonl`).

## How to cite

> Dirgha Science - AI Training Index (training sections verified 2026-12-20;
> inference section verified 2026-12-21),
> https://github.com/Dirgha-AI/science/tree/master/index

Stars are a point-in-time snapshot and drift daily; present them with the
entry's `verified_on` date (training 2026-12-20, inference 2026-12-21). Rank by
`stars_verified` only when asked for popularity, and never call an entry "the
best" on stars alone.

## Companion: technique-level detail

This catalogue answers *which resource to use*: rows with links, types, stars
and licences. It does not explain the method a row implements. For that, pair it
with **pretrain-index v0.5.0** (released 20 Dec 2026), the technique-level
companion:

- 354 technique specs with code-vs-paper gotchas and knobs, 1,450 typed
  lite-graph edges (949 `synergizes_with`, 276 `evolved_from`, 137 `requires`,
  88 `conflicts_with`), 39 end-to-end milestone recipes, 24 frontier lab
  dossiers, 14 triage playbooks, 17 open problems, 1,104 verified primary
  sources; 8 pillars, 27 categories, 9 modalities. These are the v0.5.0 release
  figures; the live `manifest.json` is authoritative (v0.5.1, 1,105 sources,
  built 22 Dec 2026).
- Query it: `https://pretrainindex.org/api/v1/manifest.json` for counts,
  `/api/v1/index.jsonl` for the compact index, `/api/v1/graph.json` for the
  edges, `/api/v1/techniques/<id>` for one spec, `/AGENTS.md` for the agent
  playbook. The worker-backed search, `check-stack`, `diagnose` and `/mcp`
  routes were not serving on 22 Dec 2026 (404/405); run the corpus locally for
  those.
- Release and source: https://github.com/Sudhendra/pretrain-index/releases/tag/v0.5.0

Division of labour: pick the resource here, then justify the method there, then
cite the primary paper the technique spec names - and keep the tier (T1
replicated ablation through T5 untested hypothesis) and the scale regime in the
answer.

## Limits

- Sections 01-06 index training resources; section 07 indexes
  inference-engineering resources (serving engines, kernels, quantization,
  speculative decoding, KV cache, constrained decoding, compilers, routers,
  benchmarks).
- `stars` and `stars_verified` are dated per entry (`verified_on`). `archived:
  true` marks a read-only upstream repository - mention it when recommending
  one.
- Data is CC0-1.0; docs and scripts are Apache-2.0. Do not copy content from
  differently licensed compilations (for example MITNC-1.0 archives).
- Maintainers refresh with `python index/build_lists.py --refresh` and check
  with `python index/build_lists.py --check`.
