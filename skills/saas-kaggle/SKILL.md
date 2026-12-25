---
name: saas-kaggle
description: Use when an agent needs to inspect or operate Kaggle - confirm the API credentials, list competitions, datasets and kernels, download data, submit or push a reviewed kernel, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Kaggle

Kaggle hosts competitions, datasets, notebooks (kernels) and models. The `kaggle` CLI (`pip install kaggle`) wraps the public API at `https://www.kaggle.com/api/v1/` with HTTP Basic auth from `KAGGLE_USERNAME` and `KAGGLE_KEY`; the API covers competitions, datasets, kernels and files.

## When to use

- Confirm the Kaggle username, API key and competition or dataset before any call.
- List and read competitions, datasets, kernels, files and leaderboards.
- Download a dataset or competition data for a bounded analysis.
- Push a reviewed kernel, submit a prediction file or create a dataset after approval.
- Not for: submitting to a competition, deleting datasets or kernels, or publishing private data without a human owner.

## Preconditions

- Credentials come from `KAGGLE_USERNAME` and `KAGGLE_KEY` or `~/.kaggle/kaggle.json`; use a scoped API token. Never print the key, private dataset contents or personal data.
- Confirm the credentials and target first: `kaggle config view` and `kaggle competitions list -s <query>`.
- Least privilege: use a token scoped to the task; prefer read-only for investigation; never share a personal key; never submit or publish without a human owner.
- CLI: Kaggle CLI (`kaggle --help`). API: Kaggle API v1 (`https://www.kaggle.com/api/v1/...`) with HTTP Basic auth.

## Commands

### CLI

```bash
kaggle --version
kaggle config view
kaggle competitions list -s <query>
kaggle competitions download -c <competition> -p <output-dir>
kaggle competitions leaderboard <competition> --show --public
kaggle datasets list -s <query>
kaggle datasets download -d <owner>/<dataset> -p <output-dir>
kaggle datasets files <owner>/<dataset>
kaggle kernels list -s <query>
kaggle kernels pull <owner>/<kernel> -p <dir>
kaggle kernels status <owner>/<kernel>
kaggle kernels output <owner>/<kernel> -p <output-dir>
# Writes: read the competition or kernel first; show the action and get approval.
kaggle competitions submit -c <competition> -f <submission.csv> -m "<message>"
kaggle kernels push -p <kernel-dir>
```

### API

```bash
# API v1: HTTP Basic auth with KAGGLE_USERNAME and KAGGLE_KEY; never echo the key.
curl -s -u "$KAGGLE_USERNAME:$KAGGLE_KEY" "https://www.kaggle.com/api/v1/competitions/list?search=<query>"
curl -s -u "$KAGGLE_USERNAME:$KAGGLE_KEY" "https://www.kaggle.com/api/v1/datasets/list?search=<query>"
curl -s -u "$KAGGLE_USERNAME:$KAGGLE_KEY" "https://www.kaggle.com/api/v1/kernels/list?search=<query>"
curl -s -u "$KAGGLE_USERNAME:$KAGGLE_KEY" -o <dataset.zip> \
  "https://www.kaggle.com/api/v1/datasets/download/<owner>/<dataset>"
curl -s -u "$KAGGLE_USERNAME:$KAGGLE_KEY" "https://www.kaggle.com/api/v1/kernels/status?userName=<owner>&kernelSlug=<kernel>"
```

## Safety rules

- Never print secrets or private data: no API key, private dataset contents, personal data or competition test labels in output or logs.
- Least privilege: use a token scoped to the task; prefer read-only for investigation; never share a personal key; never submit or publish without a human owner.
- Read before write: read the competition rules, dataset license and kernel metadata, then submit or push. Show the competition, file, score impact and message and get approval before any write.
- Destructive calls (submit to a competition, push a kernel, delete a dataset or kernel, make a dataset public) need explicit confirmation and a named target.
- Bound every download and query with a dataset ID, a size limit and a timeout; never mirror a full competition or export private data into a conversation or an unapproved file.
- Respect competition rules, dataset licenses and Kaggle terms; never use leaked labels, private test data or another user's credentials.

## Dirgha here

Dirgha gates each Kaggle call before it runs, records a signed receipt of the allowed or denied action, and scans downloads, kernel pushes and submissions for private data, unlicensed datasets and unapproved competition writes.
