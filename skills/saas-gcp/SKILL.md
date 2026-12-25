---
name: saas-gcp
description: Use when an agent needs to inspect or change Google Cloud - confirm the active account and project, read Compute Engine, GCS, IAM, GKE or Cloud Logging state, run gcloud or REST calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Google Cloud

Google Cloud exposes projects, IAM, Compute Engine, Cloud Storage, GKE, Cloud Logging and Vertex AI through `gcloud` and the same public REST APIs. The CLI handles authentication and project selection; REST calls use an OAuth 2.0 access token or application default credentials.

## When to use

- Confirm which account, project and region a command will hit.
- Read inventory or logs: instances, buckets, service accounts, clusters, log entries.
- Apply a scoped change after review, or read a resource through the REST API.
- Not for: console-only workflows, billing changes, or organization-policy edits without a human owner.

## Preconditions

- Credentials come from `gcloud auth login`, `gcloud auth application-default login`, a service account, or workload identity. Never print or paste access tokens, service-account keys or client secrets.
- Confirm identity and project first: `gcloud auth list`, `gcloud config list`, `gcloud projects list`.
- Least privilege: use a role scoped to the task; do not grant `roles/owner` or `roles/editor` to make a call succeed.
- CLI: Google Cloud CLI (`gcloud --version`). API: REST with OAuth 2.0 or client libraries using application default credentials.

## Commands

### CLI

```bash
gcloud auth list
gcloud config list
gcloud projects list --format="table(projectId,name)"
gcloud compute instances list --format="table(name,zone,status,machineType)"
gcloud storage ls "gs://<bucket>/"
gcloud iam service-accounts list --format="table(email,displayName)"
gcloud container clusters list --format="table(name,location,status)"
gcloud logging read 'resource.type="gce_instance" AND severity>=ERROR' --limit 20 --format=json
gcloud asset search-all-resources --scope="projects/<project-id>" --query="<term>"
```

### API

```bash
# REST calls use an OAuth 2.0 bearer token from the active account; never echo the token.
curl -s -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  "https://compute.googleapis.com/compute/v1/projects/<project-id>/zones/<zone>/instances"
curl -s -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  "https://storage.googleapis.com/storage/v1/b/<bucket>/o?maxResults=10"
# Prefer client libraries with application default credentials for repeated calls.
```

## Safety rules

- Never print secrets: no access token output in logs, no service-account key files in the repo, no `gcloud secrets versions access` output pasted into chat.
- Least privilege: read-only first; grant exact roles on the exact project or resource; avoid `roles/owner`, `roles/editor` and primitive roles.
- Read before write: list/describe/get, then plan, then apply. Show the change and get approval before create, update or delete.
- Destructive calls (`gcloud compute instances delete`, `gcloud storage rm`, `gcloud projects delete`) need explicit confirmation and a named target.
- Never disable audit logging, never make a bucket public, and never widen a firewall rule to `0.0.0.0/0`.
- Pass `--project` and `--region`/`--zone` explicitly; never rely on an inherited default.

## Dirgha here

Dirgha gates each Google Cloud call before it runs, records a signed receipt of the allowed or denied action, and scans the target for exposed credentials and risky IAM, storage or firewall configuration.
