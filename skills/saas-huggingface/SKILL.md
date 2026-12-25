---
name: saas-huggingface
description: Use when an agent needs to inspect or operate Hugging Face Hub - confirm the token and repo, search models, datasets and spaces, download files, upload or create a reviewed repo, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Hugging Face Hub

Hugging Face Hub hosts models, datasets, spaces and inference endpoints. The `hf` CLI (`huggingface_hub`) logs in, downloads and uploads files, creates repos and lists models; the Hub API at `https://huggingface.co/api/` and the Python `huggingface_hub` client cover the same operations. `huggingface-cli` is the legacy alias.

## When to use

- Confirm the token, repo ID, repo type and visibility before any call.
- Search and read models, datasets, spaces, files, cards and metadata.
- Download a bounded set of files or a snapshot for local analysis.
- Upload a reviewed file, create a private repo or open a pull request after approval.
- Not for: deleting repos, changing visibility, uploading private or licensed data, or pushing model weights without a human owner.

## Preconditions

- Credentials come from `hf auth login` or `HF_TOKEN` in the environment; use a fine-grained token scoped to the task. Never print the token, private repo contents or personal data.
- Confirm the account and repo first: `hf auth whoami` and `curl -s -H "Authorization: Bearer $HF_TOKEN" "https://huggingface.co/api/whoami-v2"`.
- Least privilege: use a read token for downloads and a scoped write token only for uploads; prefer private repos for tests; never use an organization admin token for routine reads.
- CLI: `hf` CLI (`hf --help`; legacy `huggingface-cli`). API: Hugging Face Hub API (`https://huggingface.co/api/...`) and `huggingface_hub` Python client.

## Commands

### CLI

```bash
hf --version
hf auth whoami
hf auth login
hf models ls --search <query> --limit 10 --json
hf download <repo-id> --repo-type model
hf download <repo-id> <filename> --repo-type dataset --local-dir <dir>
hf upload <repo-id> <local-path> <path-in-repo> --repo-type model
hf repos create <repo-id> --repo-type model --private
hf cache scan
```

### API

```bash
# Hub API: read metadata with a scoped token; never echo the token.
curl -s -H "Authorization: Bearer $HF_TOKEN" "https://huggingface.co/api/whoami-v2" | jq '{name, type, orgs}'
curl -s "https://huggingface.co/api/models?search=<query>&limit=10" | jq '.[] | {id, downloads, likes}'
curl -s "https://huggingface.co/api/models/<repo-id>" | jq '{id, private, gated, tags, siblings: [.siblings[].rfilename]}'
curl -s "https://huggingface.co/api/datasets/<repo-id>" | jq '{id, private, gated}'
# Python client: bounded snapshot download and a reviewed upload.
python3 -c '
import os
from huggingface_hub import HfApi, snapshot_download
api = HfApi(token=os.environ["HF_TOKEN"])
print(api.whoami()["name"])
path = snapshot_download("<repo-id>", allow_patterns=["config.json", "*.safetensors"])
print(path)
api.upload_file(path_or_fileobj="<local-file>", path_in_repo="<path-in-repo>", repo_id="<repo-id>")
'
```

## Safety rules

- Never print secrets or private data: no token, private repo contents, dataset samples or personal data in output or logs.
- Least privilege: use a read token for downloads and a scoped write token only for uploads; prefer private repos for tests; never use an organization admin token for routine reads.
- Read before write: read the repo card, files, license and visibility, then upload or create. Show the repo, files, license and visibility and get approval before any write.
- Destructive calls (delete a repo, change visibility, upload to a gated or organization repo, overwrite a file) need explicit confirmation and a named target.
- Bound every download and upload with `allow_patterns`, a file list and a timeout; never mirror a full repo or export private data into a conversation or an unapproved file.
- Verify license, model card, gating and consent before uploading or downloading; never upload secrets, personal data or unlicensed weights.

## Dirgha here

Dirgha gates each Hugging Face Hub call before it runs, records a signed receipt of the allowed or denied action, and scans repos, uploads and downloads for secrets, unlicensed weights and visibility changes without an owner.
