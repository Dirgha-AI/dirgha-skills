---
name: saas-doppler
description: Use when an agent needs to inspect or change Doppler - confirm the project and config, list secret names, inject secrets into a process, call the Doppler API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Doppler

Doppler manages environment secrets across projects, environments and configs. The `doppler` CLI lists secret names and injects values into processes; the Doppler API exposes projects, configs and secrets over HTTPS.

## When to use

- Confirm the workplace, project, environment and config before touching secrets.
- List secret names and read project, environment and config metadata.
- Inject secrets into a command with `doppler run`, or set or delete a secret after review.
- Not for: deleting configs or projects, rotating workplace tokens or reading production secret values into a conversation.

## Preconditions

- Credentials come from `doppler login` (CLI token), a service token scoped to one config, or a service account token in `DOPPLER_TOKEN`. Never print the token or secret values.
- Confirm the project and config first: `doppler configure --all` and `doppler projects`.
- Least privilege: use a service token scoped to the exact project and config, read-only where possible; never use a personal or CLI token for routine work.
- CLI: Doppler CLI (`doppler --version`). API: Doppler API (`https://api.doppler.com/v3/...`).

## Commands

### CLI

```bash
doppler --version
doppler login
doppler setup
doppler configure --all
doppler projects
doppler environments --project <project>
doppler configs --project <project>
doppler secrets --project <project> --config <config> --only-names
doppler secrets get <NAME> --project <project> --config <config> --plain
doppler run --project <project> --config <config> -- <command>
doppler activity --project <project>
# Writes: read the secret name first; prefer uploading from a file over argv.
doppler secrets upload <env-file> --project <project> --config <config>
doppler secrets delete <NAME> --project <project> --config <config>
```

### API

```bash
# Use a service token scoped to the project and config; never echo it.
curl -s -H "Authorization: Bearer $DOPPLER_TOKEN" "https://api.doppler.com/v3/projects"
curl -s -H "Authorization: Bearer $DOPPLER_TOKEN" \
  "https://api.doppler.com/v3/configs?project=<project>"
curl -s -H "Authorization: Bearer $DOPPLER_TOKEN" \
  "https://api.doppler.com/v3/configs/config/secrets?project=<project>&config=<config>"
# The secrets response includes values; select names only and never print the payload.
curl -s -H "Authorization: Bearer $DOPPLER_TOKEN" \
  "https://api.doppler.com/v3/configs/config/secrets?project=<project>&config=<config>" \
  | jq '.secrets | keys'
# Writes: POST the reviewed change with the exact project and config.
curl -s -H "Authorization: Bearer $DOPPLER_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://api.doppler.com/v3/configs/config/secrets" \
  -d '{"project":"<project>","config":"<config>","secrets":{"<NAME>":"<value>"}}'
```

## Safety rules

- Never print secrets: no token, secret value or full `doppler secrets` output in logs or chat.
- Least privilege: use a service token scoped to the exact project and config; prefer read-only for investigation; never use a personal or CLI token for routine work.
- Read before write: list names and read the config, then set or delete. Show the project, config, secret name and change and get approval before writing.
- Destructive calls (delete a secret, delete a config or environment, revoke a token) need explicit confirmation and a named target.
- Never write secret values into shell history or command-line arguments; use `doppler run`, `doppler secrets upload` or a file.
- Never change workplace access, integrations or audit settings without a human owner; rotate anything that may have been exposed.

## Dirgha here

Dirgha gates each Doppler call before it runs, records a signed receipt of the allowed or denied action, and scans configs for over-broad service tokens, stale secrets and missing change history.
