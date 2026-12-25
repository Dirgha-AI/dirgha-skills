---
name: saas-helm
description: Use when an agent needs to inspect or operate Helm - confirm the cluster, namespace and release, read values, manifests and history, render and diff a chart, upgrade or roll back a release, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Helm

Helm packages Kubernetes manifests as charts and tracks releases in the cluster. `helm` renders, installs, upgrades, rolls back and uninstalls releases; release state is stored as Kubernetes Secrets in the release namespace. An agent confirms the context, namespace and release before reading or changing anything.

## When to use

- Confirm the Kubernetes context, namespace and release before any call.
- Read releases, values, manifests, notes and history.
- Render a chart locally with `helm template`, lint it and diff it against the cluster.
- Upgrade, roll back or uninstall a release after review and approval.
- Not for: changing cluster-wide RBAC, CRDs or admission webhooks, or uninstalling a production release without a human owner.

## Preconditions

- Credentials come from the kubeconfig (`KUBECONFIG` or `~/.kube/config`) and chart repository credentials; never print kubeconfig contents, registry passwords or Secret values.
- Confirm the context, namespace and release first: `kubectl config current-context`, `helm list -n <namespace>`, and `helm status <release> -n <namespace>`.
- Least privilege: use a role bound to the namespace and the resources the chart manages; prefer read-only for investigation; never use `cluster-admin` for routine reads.
- CLI: `helm` (`helm version`) and `kubectl`. API: Helm has no separate REST API; it reads and writes Kubernetes Secrets (`sh.helm.release.v1.<release>.v<revision>`) through the Kubernetes API server, and charts from OCI registries.

## Commands

### CLI

```bash
helm version
helm repo list
helm search repo <term>
helm list -A
helm list -n <namespace>
helm status <release> -n <namespace>
helm get values <release> -n <namespace>
helm get manifest <release> -n <namespace>
helm history <release> -n <namespace>
helm lint <chart>
helm template <release> <chart> -n <namespace> -f values.yaml
helm upgrade --install <release> <chart> -n <namespace> -f values.yaml --dry-run=server
# Writes: read the diff first; show the change and get approval.
helm upgrade --install <release> <chart> -n <namespace> -f values.yaml
helm rollback <release> <revision> -n <namespace>
```

### API

```bash
# Helm release state is stored in Kubernetes Secrets; read metadata only.
kubectl get secrets -n <namespace> -l owner=helm
kubectl get secret -n <namespace> -l owner=helm,name=<release> \
  -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.metadata.labels.version}{"\n"}{end}'
# OCI registry: list chart tags; authenticate with a scoped token.
curl -s -H "Authorization: Bearer $REGISTRY_TOKEN" \
  "https://<registry>/v2/<repo>/<chart>/tags/list"
# Kubernetes API: read the release namespace resources through kubectl.
kubectl get all -n <namespace> -l app.kubernetes.io/instance=<release>
```

## Safety rules

- Never print secrets: no kubeconfig, registry password, `helm get values` output containing secrets or Secret data; never decode release Secrets.
- Least privilege: use a namespace-scoped role with the verbs the chart needs; prefer read-only for investigation; never use `cluster-admin` for routine work.
- Read before write: `helm template`, `helm lint`, `helm diff upgrade` or `--dry-run=server`, then show the rendered diff and get approval before upgrade, rollback or uninstall.
- Destructive calls (`helm uninstall`, `helm rollback`, `helm delete`, deleting a PVC or CRD) need explicit confirmation and a named target.
- Never install a chart from an untrusted repository or with `--force`; pin chart versions and review `values.yaml` for image tags and resource limits.
- Pass `-n <namespace>` explicitly; never rely on the inherited default namespace.

## Dirgha here

Dirgha gates each Helm call before it runs, records a signed receipt of the allowed or denied action, and scans charts, values and rendered manifests for exposed secrets, privileged workloads and unpinned images.
