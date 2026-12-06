# Contributing to Dirgha Skills

Thanks for helping improve the skills. Skills here are plain files: a reviewer should be able to read exactly what an agent will be told to do.

## Before your first PR

1. Read the [Agent Skills specification](https://agentskills.io/specification.md). Each skill folder must contain a `SKILL.md` file with `name` and `description` frontmatter, where the name matches the folder.
2. Make the description trigger-first and start it with `Use when`, so a host can match it to a task. Keep it under 500 characters.
3. Run the verifier and make sure it passes:

```bash
python3 scripts/verify-scaffold.py
```

The verifier checks skill frontmatter, MCP drafts, documented install commands, graphics accessibility and palette, machine-absolute paths, and secret-pattern strings. Do not add machine-specific paths or credentials to any file you touch.

## What belongs here

- New skill folders under `skills/<name>/` with a single factual procedure an agent can follow.
- Improvements to an existing skill's triggers, steps, or verification, with the reason stated in the pull request.
- Fixes to the verifier, the install documentation, or the graphics, kept consistent with the standards above.

What does not belong here: host-specific forks of a skill, claims that a host is supported before a user confirms a skill loads there, or instructions that require a hosted service or account to read.

## Pull requests

- Branch from `main` and keep one concern per pull request.
- Run `python3 scripts/verify-scaffold.py` and paste the result tail into the pull request evidence section.
- Describe what changed for a reader who installs the skill, not only which files moved.

## License and questions

Contributions are accepted under the project's [Apache-2.0 License](LICENSE); by opening a pull request you agree your contribution may be distributed under that license. For support, see [SUPPORT.md](SUPPORT.md). For a vulnerability, do not open a public issue - see [SECURITY.md](SECURITY.md).
