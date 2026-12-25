---
name: saas-kubernetes
description: Use when an agent needs to inspect or change a Kubernetes cluster - confirm the context and namespace, read pods, events, logs, deployments or RBAC, run kubectl or API server calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Kubernetes

Kubernetes exposes every cluster operation through the API server; `kubectl` is the CLI client. An agent must know which context, namespace and identity a command uses before it reads or writes.

## When to use

- Confirm the current context and namespace before any command.
- Read workload state: pods, deployments, services, events, logs, rollout status, RBAC.
- Apply a reviewed manifest, or roll back a rollout after a failed change.
- Not for: cluster-admin changes, CRD or admission-webhook changes, or anything touching `kube-system` without a human owner.

## Preconditions

- Credentials come from the kubeconfig (`~/.kube/config` or `KUBECONFIG`) or an in-cluster service account. Never print kubeconfig contents, client certificates, tokens or Secret data.
- Confirm the context and namespace first: `kubectl config current-context`, `kubectl config view --minify --output 'jsonpath={..namespace}'`, `kubectl auth can-i --list`.
- Least privilege: use a role bound to the namespace and verbs the task needs; do not use `cluster-admin` to make a call succeed.
- CLI: `kubectl version --client`. API: the Kubernetes API server through `kubectl`, `kubectl get --raw`, or a client library.

## Commands

### CLI

```bash
kubectl config current-context
kubectl config get-contexts
kubectl get namespaces
kubectl get pods -n "<namespace>" -o wide
kubectl describe pod "<pod>" -n "<namespace>"
kubectl logs "<pod>" -n "<namespace>" --tail=100
kubectl get events -n "<namespace>" --sort-by=.lastTimestamp
kubectl get deployments -n "<namespace>" -o wide
kubectl rollout status deployment/"<deployment>" -n "<namespace>"
kubectl auth can-i --list -n "<namespace>"
kubectl diff -f manifest.yaml
kubectl apply --dry-run=server -f manifest.yaml
```

### API

```bash
# The API server is reachable through kubectl; use --raw for read-only GETs.
kubectl get --raw "/api/v1/namespaces/<namespace>/pods?limit=20"
kubectl get --raw "/apis/apps/v1/namespaces/<namespace>/deployments"
# Server-side dry run validates a manifest without persisting it.
kubectl apply --dry-run=server -f manifest.yaml -o yaml
# Apply only after the diff is reviewed and approved.
kubectl apply -f manifest.yaml
```

## Safety rules

- Never print secrets: no `kubectl get secret -o yaml`, no `kubectl describe secret` values, no kubeconfig or service-account token output.
- Least privilege: read-only first; bind Roles to the exact namespace and verbs; avoid `cluster-admin` and wildcard RBAC.
- Read before write: get/describe/logs, then `kubectl diff` and `--dry-run=server`, then apply. Show the diff and get approval before create, update or delete.
- Destructive calls (`kubectl delete`, `kubectl drain`, `kubectl scale --replicas=0`) need explicit confirmation and a named target; never use `--all` without a namespace and a reason.
- Never run privileged pods, hostPath mounts or `hostNetwork` without review; never disable admission control or network policy.
- Pass `-n "<namespace>"` explicitly; never rely on the inherited default namespace.

## Dirgha here

Dirgha gates each kubectl or API server call before it runs, records a signed receipt of the allowed or denied action, and scans manifests and cluster configuration for privileged workloads, exposed secrets and over-broad RBAC.
