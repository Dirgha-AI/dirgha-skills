---
name: saas-osf
description: Use when an agent needs to inspect or operate OSF - confirm the token and node, read projects, files and contributors, upload or download files, create a reviewed node, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OSF

OSF (Open Science Framework) is a research project and archive platform. The API v2 at `https://api.osf.io/v2/` exposes nodes, files, contributors, registrations and preprints; WaterButler at `https://files.osf.io/v1/` handles file transfers; `osfclient` provides the `osf` CLI for init, listing, download and upload.

## When to use

- Confirm the token, node ID and visibility before any call.
- Read a project, its components, contributors, files and registrations.
- Download files for a bounded analysis or upload a reviewed file to a node.
- Create a private node or component after review and explicit approval.
- Not for: deleting nodes or files, making a project public, or uploading personal or restricted data without a human owner.

## Preconditions

- Credentials come from an OSF personal access token in `OSF_TOKEN` or `~/.osfclient` config; scope the token to the task. Never print the token, file contents or personal data.
- Confirm the node and token first: `curl -s -H "Authorization: Bearer $OSF_TOKEN" "https://api.osf.io/v2/users/me/"` and `curl -s "https://api.osf.io/v2/nodes/<node-id>/"`.
- Least privilege: use a token with the minimum scope; prefer read-only for investigation; use a private node for tests; never make a node public without a human owner.
- CLI: `osf` from `osfclient` (`pip install osfclient`). API: OSF API v2 (`https://api.osf.io/v2/...`) and WaterButler (`https://files.osf.io/v1/...`).

## Commands

### CLI

```bash
osf -h
osf init
osf ls
osf ls <remote-path>
osf fetch <remote-path> <local-path>
osf upload <local-path> <remote-path>
osf upload -r <local-dir> <remote-dir>
osf geturl <remote-path>
```

### API

```bash
curl -s -H "Authorization: Bearer $OSF_TOKEN" "https://api.osf.io/v2/users/me/" | jq '.data.attributes | {full_name, username}'
curl -s "https://api.osf.io/v2/nodes/<node-id>/" | jq '.data.attributes | {title, description, public, category}'
curl -s "https://api.osf.io/v2/nodes/<node-id>/files/" | jq '.data[] | {name: .attributes.name, kind: .attributes.kind, size: .attributes.size}'
curl -s "https://api.osf.io/v2/nodes/<node-id>/contributors/" | jq '.data[] | .embeds.users.data.attributes | {full_name, username}'
# Create a private node after review and explicit approval.
curl -s -X POST "https://api.osf.io/v2/nodes/" \
  -H "Authorization: Bearer $OSF_TOKEN" -H "Content-Type: application/vnd.api+json" \
  -d '{"data":{"type":"nodes","attributes":{"title":"<title>","description":"<description>","category":"project","public":false}}}'
# Upload a reviewed file through WaterButler; read the node first.
curl -s -X PUT "https://files.osf.io/v1/resources/<node-id>/providers/osfstorage/<filename>" \
  -H "Authorization: Bearer $OSF_TOKEN" --data-binary @<file>
```

## Safety rules

- Never print secrets or personal data: no access token, file contents, contributor email or personal data in output or logs.
- Least privilege: use a token with the minimum scope; prefer read-only for investigation; use a private node for tests; never make a node public without a human owner.
- Read before write: read the node, files and contributors, then upload or create. Show the node, visibility, files and change and get approval before any write.
- Destructive calls (delete a node or file, make a node public, remove a contributor) need explicit confirmation and a named target.
- Bound every download and upload with a path, a size limit and a timeout; never mirror a full project or export unpublished data into a conversation or an unapproved file.
- Treat unpublished research and personal data as sensitive; verify consent, license and contributor permissions before uploading or publishing.

## Dirgha here

Dirgha gates each OSF call before it runs, records a signed receipt of the allowed or denied action, and scans nodes, files and visibility changes for accidental public exposure, unapproved deletes and personal data leaving the boundary.
