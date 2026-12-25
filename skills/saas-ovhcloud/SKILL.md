---
name: saas-ovhcloud
description: Use when an agent needs to inspect or change OVHcloud - confirm the account, project and endpoint, read instances, storage, Kubernetes or domain state, run the ovhcloud CLI or API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# OVHcloud

OVHcloud exposes Public Cloud, bare metal, domains and account resources through the `ovhcloud` CLI and the OVHcloud API. The CLI handles OAuth2 service accounts or application key, application secret and consumer key; the v2 API uses bearer tokens. An agent confirms the account, project and endpoint before any call.

## When to use

- Confirm the endpoint, account and Public Cloud project before any call.
- Read instances, regions, quotas, storage, managed Kubernetes, networks and operations.
- Run a lifecycle action on an instance after review and approval.
- Not for: changing billing, deleting a project, or changing IAM or account ownership without a human owner.

## Preconditions

- Credentials come from `~/.ovh.conf`, `OVH_*` environment variables or `ovhcloud login`; never print the client secret, application secret, consumer key or OAuth token.
- Confirm the endpoint and project first: `ovhcloud config show` and `ovhcloud cloud instance list --cloud-project <project-id>`.
- Least privilege: use an OAuth2 service account or API key scoped to the exact project and read actions; prefer read-only for investigation.
- CLI: `ovhcloud` (`ovhcloud version`). API: OVHcloud API v2 (`https://api.eu.ovhcloud.com/v2/...`, `api.ca.ovhcloud.com`, `api.us.ovhcloud.com`) with `authorization: Bearer $OVH_TOKEN`; the classic v1 API signs requests with application key, application secret and consumer key.

## Commands

### CLI

```bash
ovhcloud version
ovhcloud config show
ovhcloud cloud project list
ovhcloud cloud instance list --cloud-project <project-id>
ovhcloud cloud instance list --cloud-project <project-id> --filter 'state=="running"'
ovhcloud cloud instance get <instance-id> --cloud-project <project-id>
ovhcloud cloud region list --cloud-project <project-id>
ovhcloud cloud quota get --cloud-project <project-id>
ovhcloud cloud managed-kubernetes list --cloud-project <project-id>
ovhcloud cloud storage object bucket list --cloud-project <project-id>
ovhcloud cloud operation list --cloud-project <project-id>
# Writes: read the instance first; show the action and get approval.
ovhcloud cloud instance stop <instance-id> --cloud-project <project-id>
```

### API

```bash
# OAuth2 service-account token or personal access token; never echo it.
curl -s -H "authorization: Bearer $OVH_TOKEN" \
  "https://api.eu.ovhcloud.com/v2/publicCloud/project/<project-id>/compute/instance"
curl -s -H "authorization: Bearer $OVH_TOKEN" \
  "https://api.eu.ovhcloud.com/v2/publicCloud/project/<project-id>/compute/instance/<instance-id>"
# Instance action: read the instance first; show the action and get approval.
curl -s -X POST -H "authorization: Bearer $OVH_TOKEN" \
  -H "Content-Type: application/json" \
  "https://api.eu.ovhcloud.com/v2/publicCloud/project/<project-id>/compute/instance/<instance-id>/action" \
  -d '{"type":"STOP"}'
# Classic v1 API calls sign with X-Ovh-Application, X-Ovh-Consumer, X-Ovh-Timestamp and X-Ovh-Signature.
```

## Safety rules

- Never print secrets: no client secret, application secret, consumer key, OAuth token or instance user data in output or logs.
- Least privilege: use a service account or API key scoped to the exact project and read actions; prefer read-only for investigation.
- Read before write: list/get, then show the project, instance and action and get approval before create, stop, reboot or delete.
- Destructive calls (delete instance, storage, Kubernetes cluster or project, reinstall) need explicit confirmation and a named target.
- Never open a security group or network to `0.0.0.0/0` on management ports; never disable backups or delete snapshots without a human owner.
- Pass `--cloud-project` and the endpoint explicitly so a command cannot hit the wrong project or region.

## Dirgha here

Dirgha gates each OVHcloud call before it runs, records a signed receipt of the allowed or denied action, and scans project resources and configuration for exposed credentials and open network rules.
