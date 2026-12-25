---
name: saas-ro-crate
description: Use when an agent needs to inspect or operate RO-Crate - confirm the crate root and profile, read and validate metadata, add files or entities, call the RO-Crate tools, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# RO-Crate

RO-Crate (Research Object Crate) is a community standard for packaging research data and metadata as a directory with an `ro-crate-metadata.json` JSON-LD file. The `rocrate` CLI from `ro-crate-py` initializes and edits a crate; `rocrate-validator` validates a crate against the base profile and community profiles; the metadata is plain JSON-LD that any HTTP client can read.

## When to use

- Confirm the crate root, profile and metadata file before any change.
- Read `ro-crate-metadata.json`, list entities and files, and check checksums and licenses.
- Initialize a crate, add a file or entity, or update metadata after review.
- Validate a crate against the base RO-Crate profile or a community profile.
- Not for: publishing a crate with personal data or an unclear license, deleting files or metadata, or rewriting provenance without a human owner.

## Preconditions

- No credentials by default; a remote crate or repository may need a token in the environment. Never print tokens, personal data or unpublished research data.
- Confirm the crate root and metadata first: `ls <crate-dir>` and `python3 -m json.tool <crate-dir>/ro-crate-metadata.json`.
- Least privilege: work on a copy or a branch of the crate; use read-only access for inspection; never rewrite a published crate in place without an owner.
- CLI: `rocrate` from `ro-crate-py` (`pip install rocrate`) and `rocrate-validator` (`pip install roc-validator`). API: RO-Crate 1.1/1.2/1.3 JSON-LD metadata (`ro-crate-metadata.json`) and the `rocrate` Python library.

## Commands

### CLI

```bash
python3 -m pip install rocrate roc-validator
rocrate --help
rocrate init -c <crate-dir>
rocrate add file <file-path> -c <crate-dir> -P name=<name>
rocrate add dataset <dir-path> -c <crate-dir>
rocrate write-zip <crate.zip> -c <crate-dir>
rocrate-validator validate <crate-dir>
rocrate-validator validate <crate-dir> --profile-identifier <profile-name>
python3 -m json.tool <crate-dir>/ro-crate-metadata.json
```

### API

```bash
# Read the crate metadata as JSON-LD; never echo credentials or personal data.
curl -s -H "Accept: application/ld+json" "https://<crate-host>/<crate-path>/ro-crate-metadata.json" | jq '."@graph" | length'
# Python: inspect and validate a crate with ro-crate-py.
python3 -c '
from rocrate.rocrate import ROCrate
crate = ROCrate("<crate-dir>")
print(crate.root_dataset["name"])
for entity in crate.get_entities():
    print(entity.id, entity.type)
'
# Python: add a reviewed file and write the metadata back.
python3 -c '
from rocrate.rocrate import ROCrate
crate = ROCrate("<crate-dir>")
crate.add_file("<file-path>")
crate.write("<crate-dir>")
'
```

## Safety rules

- Never print secrets: no tokens, personal data or unpublished research data in output or logs.
- Least privilege: work on a copy or a branch of the crate; use read-only access for inspection; never rewrite a published crate in place without an owner.
- Read before write: read `ro-crate-metadata.json`, the entity list and the license, then add or update. Show the crate root, file, entity and metadata change and get approval before writing.
- Destructive calls (delete a file or entity, rewrite provenance, change the license or root dataset) need explicit confirmation and a named target.
- Validate every crate with `rocrate-validator` before publishing; never publish a crate with missing checksums, an unclear license or personal data.
- Treat research data, metadata and provenance as sensitive; redact personal data and never publish a crate or a dataset without a human owner.

## Dirgha here

Dirgha gates each RO-Crate write before it runs, records a signed receipt of the allowed or denied action, and scans crate metadata for missing licenses, unvalidated profiles and personal data before publication.
