---
name: saas-rancher
description: Use when an agent needs to inspect or operate Rancher - confirm the server, cluster and project, read clusters, projects, namespaces, nodes and workloads, run the rancher CLI or API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Rancher

Rancher manages Kubernetes clusters through a central server, its `rancher` CLI, the v3 API and a Kubernetes proxy per cluster. An agent confirms the server, cluster, project and context before reading or changing anything.

## When to use

- Confirm the Rancher server, cluster, project and context before any call.
- Read clusters, projects, namespaces, nodes, workloads and cluster members.
- Run `kubectl` against the selected cluster through Rancher.
- Create or change a reviewed project, namespace or cluster setting after approval.
- Not for: deleting clusters, rotating cluster certificates, or changing global roles or auth providers without a human owner.

## Preconditions

- Credentials come from `rancher login` (stored in `~/.rancher/cli2.json`) or an API token in the environment; never print the token, kubeconfig or Secret data.
- Confirm the server, cluster and context first: `rancher server ls`, `rancher clusters ls`, `rancher context current`, and `GET /v3/clusters`.
- Least privilege: use an API key scoped to the cluster and project with read access; prefer read-only for investigation; never use a global administrator token for routine reads.
- CLI: `rancher` (`rancher --version`). API: Rancher v3 API (`https://<rancher-host>/v3/...`) with `Authorization: Bearer $RANCHER_TOKEN`, and the Kubernetes proxy (`https://<rancher-host>/k8s/clusters/<cluster-id>/...`).

## Commands

### CLI

```bash
rancher --version
rancher server ls
rancher clusters ls
rancher context current
rancher context switch
rancher projects ls
rancher namespaces ls
rancher nodes ls
rancher ps
rancher inspect <resource> --type <type>
rancher clusters kubeconfig <cluster>
rancher kubectl get pods -A
# Writes: read the cluster and project first; show the change and get approval.
rancher namespaces create <name>
rancher clusters delete <cluster>
```

### API

```bash
# Rancher v3 API: bearer token; never echo it.
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" "https://<rancher-host>/v3/clusters"
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" "https://<rancher-host>/v3/clusters/<cluster-id>"
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" "https://<rancher-host>/v3/projects"
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" "https://<rancher-host>/v3/nodes"
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" "https://<rancher-host>/v3/users"
# Kubernetes proxy: read namespaces and deployments in a managed cluster.
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" \
  "https://<rancher-host>/k8s/clusters/<cluster-id>/api/v1/namespaces"
curl -s -H "Authorization: Bearer $RANCHER_TOKEN" \
  "https://<rancher-host>/k8s/clusters/<cluster-id>/apis/apps/v1/deployments"
```

## Safety rules

- Never print secrets: no API token, kubeconfig, service-account token or Secret data in output or logs.
- Least privilege: use an API key scoped to the cluster and project with read access; prefer read-only for investigation; never use a global administrator token for routine work.
- Read before write: list/get, then show the cluster, project or namespace change and get approval before create, update or delete.
- Destructive calls (delete a cluster, project, namespace or node, rotate certificates, change global roles) need explicit confirmation and a named target.
- Never generate or print a kubeconfig for a cluster you do not own; never disable audit logging or admission control.
- Pass the cluster and project explicitly so a command cannot hit the wrong cluster.

## Dirgha here

Dirgha gates each Rancher call before it runs, records a signed receipt of the allowed or denied action, and scans clusters, projects and RBAC for over-broad access, exposed tokens and missing audit coverage.
