---
name: ai-training-index
description: Use when an agent needs to find, compare or cite training resources for AI models - libraries, frameworks, trainers, recipes, datasets, reports or benchmarks for LLM pretraining, post-training or RL, small or tool-use LLMs, audio and voice, vision and video, or computer-use and robotics action (VLA) models.
---

# AI Training Index

Dirgha Science - AI Training Index is a link-verified catalogue of **490**
training resources: **335 GitHub-backed rows over 314 unique repositories**
(resolved with the GitHub API on 2026-12-20, 0 dead links) plus papers,
datasets, reports, benchmarks and curated lists. The canonical data is
`entries.json` in the Dirgha Science repository:

- Human view: https://github.com/Dirgha-AI/science/tree/master/index
- Canonical data: https://raw.githubusercontent.com/Dirgha-AI/science/master/index/entries.json

## When to use

- "Find a library / trainer / recipe / dataset for training X."
- "Which repo actually trains a GRPO model / a VLA policy / a TTS voice?"
- "Compare the options for fine-tuning, pretraining, audio, vision or computer-use models."
- "Give me a verified source for AI training resources to cite."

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

# Highest-starred verified repos in any section
jq -r 'map(select(.github != null and .verified == true))
       | sort_by(.stars_verified) | reverse | .[0:15][]
       | [.name, .url, (.stars_verified|tostring)] | @tsv' ati.json
```

3. Answer with name, URL, type and (when GitHub) the verified star count. Say
   which section it came from (01 pretraining, 02 post-training/RL, 03 small and
   tool-use LLMs, 04 audio and voice, 05 vision and video, 06 computer-use and
   VLA). If the fetch fails, say the index is unreachable - do not invent rows.

## Row fields

`name`, `url`, `type` (Library, Framework, Trainer, Kernel, Tool, Recipe,
Dataset, Report, Paper, Benchmark, List), `what` (one factual line), `stars`
(the table value), `section`, `domain`, `github` (`owner/repo` or null),
`verified` (true for resolved GitHub links), `stars_verified`, `archived`,
`pushed_at`, `license`, `verified_on`, `head_sha` (the GitHub HEAD commit seen at
verification; the commit-pinned record per repo - description, topics, repository
size, README hash - is in `index/snapshots/manifest.jsonl`).

## How to cite

> Dirgha Science - AI Training Index (verified 2026-12-20),
> https://github.com/Dirgha-AI/science/tree/master/index

Stars are a point-in-time snapshot and drift daily; present them as "starred at
verification (2026-12-20)". Rank by `stars_verified` only when asked for
popularity, and never call an entry "the best" on stars alone.

## Limits

- Only training resources are indexed; inference-only tools are excluded.
- `stars` and `stars_verified` are dated 2026-12-20. `archived: true` marks a
  read-only upstream repository - mention it when recommending one.
- Data is CC0-1.0; docs and scripts are Apache-2.0. Do not copy content from
  differently licensed compilations (for example MITNC-1.0 archives).
- Maintainers refresh with `python index/build_lists.py --refresh` and check
  with `python index/build_lists.py --check`.
