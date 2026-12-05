# Port import, 2026-12-06: openaeo

Milestone: `skills-import-openaeo`. Adds the OpenAEO audit skill to the flat
`skills/` set.

## Source

- Repository: `https://github.com/wespreadjam/openaeo`
- Pinned commit: `c2ceed6613c58da37aea4b5e1e4df97f8fb3d659`
- License: MIT, Copyright (c) 2026 openaeo contributors
- Upstream layout: `skills/openaeo/` plus a separate `knowledge/` directory.

## Imported

`skills/openaeo/` is copied from the pinned commit:

- `SKILL.md`
- `references/` (competitors, devtools, fixes, jam-data, jam, measure, prompts, scoring, site-checks)
- `scripts/` (`score_answers.py`, `site_check.py`, `jam_handoff.py`)
- `scripts/tests/` and its fixtures

The upstream `knowledge/` directory is not imported. Two reference files name it
as "in the openaeo repo"; those pointers remain accurate.

## Changes

Frontmatter only: the `description` was rewritten to start with `Use when` and
to fit the repository's 500-character limit. The body, references, scripts and
fixtures are byte-identical to the pinned commit.

## Verification

```bash
python3 scripts/verify-scaffold.py
python3 -I skills/openaeo/scripts/tests/test_scripts.py
```

The script suite was run with Python 3.12.6; it reports the site-check,
score-answers and handoff fixtures as passing.
