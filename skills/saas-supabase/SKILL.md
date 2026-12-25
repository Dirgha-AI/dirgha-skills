---
name: saas-supabase
description: Use when an agent needs to operate Supabase - confirm the account and project, list migrations and functions, diff or push reviewed migrations, generate types, query the project REST API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Supabase

Supabase provides Postgres, Auth, Storage, Edge Functions and a REST API per project. The `supabase` CLI manages projects, migrations and functions; the Management API at `https://api.supabase.com/v1` manages projects and settings; each project serves its data API at `https://<project-ref>.supabase.co/rest/v1/`.

## When to use

- Confirm the account, project ref and linked project before any call.
- List migrations and deployed functions, diff schema changes and generate TypeScript types.
- Push reviewed migrations to the hosted project after approval.
- Read or write project data through the REST API with the anon key and row-level security.
- Not for: deleting projects, changing billing or organization membership, rotating service role keys, or disabling row-level security without a human owner.

## Preconditions

- Credentials come from `SUPABASE_ACCESS_TOKEN` (a scoped personal access token) for the CLI and Management API, and `SUPABASE_URL` plus `SUPABASE_ANON_KEY` for the project data API. Never print, echo or log the access token, service role key or database password.
- Confirm the account and project first: `supabase projects list` and `GET https://api.supabase.com/v1/projects`.
- Least privilege: use a scoped personal access token limited to the project and permissions the task needs; use the anon key with row-level security for data reads; never use the service role key in a client or a prompt.
- CLI: Supabase CLI (`supabase --version`). In CLI v3 database commands target the local stack by default; pass `--remote` for the hosted project. API: `https://api.supabase.com/v1/...` with `Authorization: Bearer $SUPABASE_ACCESS_TOKEN`.

## Commands

### CLI

```bash
supabase --version
supabase login
supabase projects list
supabase link --project-ref <project-ref>
supabase migration list --remote
supabase db diff --remote
supabase db push --remote
supabase db push --yes --remote
supabase functions list --remote
supabase gen types typescript --remote="<project-ref>"
```

### API

```bash
# Never echo the access token or service role key.
curl -s -H "Authorization: Bearer $SUPABASE_ACCESS_TOKEN" https://api.supabase.com/v1/projects
curl -s -H "Authorization: Bearer $SUPABASE_ACCESS_TOKEN" https://api.supabase.com/v1/projects/<project-ref>
curl -s -H "apikey: $SUPABASE_ANON_KEY" -H "Authorization: Bearer $SUPABASE_ANON_KEY" \
  "https://<project-ref>.supabase.co/rest/v1/<table>?select=*&limit=10"
```

## Safety rules

- Never print secrets: no access token, service role key, anon key in logs, database password or connection string in output or prompts.
- Least privilege: use a scoped personal access token; use the anon key with row-level security for data reads; never expose the service role key in a client, a log or a prompt; never disable row-level security to make a query succeed.
- Read before write: list migrations, diff the schema and read the target project first. Show the project ref, migration files and SQL and get approval before `supabase db push --remote`, a function deploy or a schema change.
- `supabase db push --remote` and `supabase db push --yes --remote` change the hosted database: treat them as production writes and take a backup or snapshot first.
- Destructive calls (dropping a table, deleting a project, deleting a function, truncating data) need explicit confirmation and a named target.
- Never paste customer data or secrets into a prompt or a public log; bound every query with `select`, filters and `limit`.

## Dirgha here

Dirgha gates each Supabase action before it runs, records a signed receipt of the allowed or denied migration or data call, and scans schema changes, policies and logs for leaked secrets, missing row-level security and unsafe grants.
