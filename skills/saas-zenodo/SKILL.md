---
name: saas-zenodo
description: Use when an agent needs to inspect or operate Zenodo - confirm the token and sandbox, search records, create a deposition, upload files, publish a reviewed record, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Zenodo

Zenodo is CERN's open repository for research outputs, datasets, software and publications. The REST API at `https://zenodo.org/api/` (sandbox `https://sandbox.zenodo.org/api/`) exposes records, files and depositions; `zenodo_get` downloads records from the CLI, and `curl` or `requests` handles deposits.

## When to use

- Confirm the token, sandbox or production host and record metadata before any call.
- Search published records and read metadata, files and versions.
- Create a deposition, upload files to its bucket and publish a reviewed record.
- Download a record's files for a bounded analysis.
- Not for: publishing or deleting records, changing DOIs or metadata of published records, or uploading restricted or personal data without a human owner.

## Preconditions

- Credentials come from a Zenodo personal access token in `ZENODO_TOKEN`; use a sandbox token for tests. Never print the token, file contents or personal data.
- Confirm the host and token first: `curl -s -H "Authorization: Bearer $ZENODO_TOKEN" "https://zenodo.org/api/deposit/depositions?size=1"` and check the sandbox with `https://sandbox.zenodo.org/api/`.
- Least privilege: use a token scoped to the task; prefer read-only for investigation; use the sandbox for test deposits; never publish to production without a human owner.
- CLI: `zenodo_get` (`pip install zenodo-get`) or `curl`. API: Zenodo REST API (`https://zenodo.org/api/...`).

## Commands

### CLI

```bash
zenodo_get --help
zenodo_get <record-id>
zenodo_get -o <output-dir> <record-id>
curl -s "https://zenodo.org/api/records?q=<query>&size=10" | jq '.hits.hits[] | {id, doi: .doi, title: .metadata.title}'
curl -s "https://zenodo.org/api/records/<record-id>" | jq '{id, doi, title: .metadata.title, files: [.files[].key]}'
curl -s "https://zenodo.org/api/records/<record-id>/files" | jq '.entries[] | {key, size, checksum}'
```

### API

```bash
# Create a deposition in the sandbox first; never echo the token.
curl -s -X POST "https://sandbox.zenodo.org/api/deposit/depositions" \
  -H "Authorization: Bearer $ZENODO_TOKEN" -H "Content-Type: application/json" -d '{}'
# Upload a file to the deposition bucket returned above.
curl -s -X PUT "https://sandbox.zenodo.org/api/files/<bucket-id>/<filename>" \
  -H "Authorization: Bearer $ZENODO_TOKEN" -H "Content-Type: application/octet-stream" \
  --data-binary @<file>
# Set metadata, then publish after review and explicit approval.
curl -s -X PUT "https://sandbox.zenodo.org/api/deposit/depositions/<deposition-id>" \
  -H "Authorization: Bearer $ZENODO_TOKEN" -H "Content-Type: application/json" \
  -d '{"metadata":{"title":"<title>","upload_type":"dataset","description":"<description>","creators":[{"name":"<creator>"}]}}'
curl -s -X POST "https://sandbox.zenodo.org/api/deposit/depositions/<deposition-id>/actions/publish" \
  -H "Authorization: Bearer $ZENODO_TOKEN"
```

## Safety rules

- Never print secrets or personal data: no access token, unpublished file contents, reviewer names or personal data in output or logs.
- Least privilege: use a token scoped to the task; prefer read-only for investigation; use the sandbox for test deposits; never publish to production without a human owner.
- Read before write: read the deposition, files and metadata, then upload or publish. Show the record, files, license, creators and visibility and get approval before publishing.
- Destructive calls (publish, delete a deposition, delete a file, edit a published record) need explicit confirmation and a named target.
- Bound every search and download with `size`, a query and a timeout; never mirror a full collection or upload restricted data into a conversation or an unapproved file.
- Treat unpublished research and personal data as sensitive; verify license, consent and funder requirements before publishing and never upload secrets or personal data.

## Dirgha here

Dirgha gates each Zenodo call before it runs, records a signed receipt of the allowed or denied action, and scans deposits for unpublished data, missing licenses and production publishes without an owner.
