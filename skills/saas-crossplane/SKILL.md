---
name: saas-crossplane
description: Use when an agent needs to inspect or change Crossplane - confirm the cluster and namespace, read providers, XRDs, compositions and managed resources, render and validate locally, call kubectl or the Kubernetes API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Crossplane

Crossplane extends Kubernetes with composite resources, compositions, providers and managed resources. `kubectl` reads and changes the cluster; the `crossplane` CLI renders compositions, validates resources and installs packages. An agent confirms the context, namespace and identity before reading or changing anything.

## When to use

- Confirm the Kubernetes context, namespace and identity before any call.
- Read providers, provider revisions, XRDs, compositions, composites, claims and managed resources.
- Render a composition locally and validate resources against schemas.
- Apply a reviewed composite or claim, or install a provider package after approval.
- Not for: deleting providers or XRDs, changing provider credentials or cluster-wide RBAC without a human owner.

## Preconditions

- Credentials come from the kubeconfig (`KUBECONFIG` or `~/.kube/config`) and provider credentials stored in Kubernetes Secrets; never print kubeconfig contents, provider secrets or Secret data.
- Confirm the context and namespace first: `kubectl config current-context`, `kubectl auth can-i --list -n <namespace>`, and `kubectl get providers.pkg.crossplane.io`.
- Least privilege: use a role bound to the namespace and the Crossplane resources the task needs; prefer read-only for investigation; never use `cluster-admin` for routine reads.
- CLI: `crossplane` (`crossplane version`) and `kubectl`. API: Kubernetes API server (`/apis/pkg.crossplane.io/v1/...`, `/apis/apiextensions.crossplane.io/v1/...`) through `kubectl` or a client library.

## Commands

### CLI

```bash
crossplane version
kubectl config current-context
kubectl get providers.pkg.crossplane.io
kubectl get providerrevisions.pkg.crossplane.io
kubectl get xrds.apiextensions.crossplane.io
kubectl get compositions.apiextensions.crossplane.io
kubectl get managed
kubectl get composite -n <namespace>
kubectl get claims -n <namespace>
kubectl describe composite <name> -n <namespace>
kubectl get events -A --field-selector involvedObject.name=<name>
crossplane cluster top
# Local review: render the composition and validate the output.
crossplane composition render xr.yaml composition.yaml functions.yaml
crossplane resource validate extensions.yaml resources.yaml
# Writes: read the package and cluster first; show the change and get approval.
crossplane xpkg install provider xpkg.upbound.io/<org>/<provider>:<version>
```

### API

```bash
# Kubernetes API through kubectl; use --raw for read-only GETs.
kubectl get --raw "/apis/pkg.crossplane.io/v1/providers"
kubectl get --raw "/apis/pkg.crossplane.io/v1/providerrevisions"
kubectl get --raw "/apis/apiextensions.crossplane.io/v1/compositions"
kubectl get --raw "/apis/apiextensions.crossplane.io/v1/compositeresourcedefinitions"
# Apply a reviewed composite or claim; delete only after approval.
kubectl apply -f composite.yaml -n <namespace>
kubectl delete composite <name> -n <namespace>
```

## Safety rules

- Never print secrets: no kubeconfig, provider credentials, Secret data or managed resource fields containing secrets in output or logs.
- Least privilege: use a namespace-scoped role with the Crossplane verbs needed; prefer read-only for investigation; never use `cluster-admin` for routine work.
- Read before write: get/describe, render and validate locally, then show the resource or package change and get approval before apply, install or delete.
- Destructive calls (delete a composite, claim, provider, XRD or composition, change provider credentials) need explicit confirmation and a named target.
- Never install a provider from an untrusted registry or grant it cluster-admin; pin package versions and review the package.
- Pass `-n <namespace>` explicitly; never rely on the inherited default namespace.

## Dirgha here

Dirgha gates each Crossplane or kubectl call before it runs, records a signed receipt of the allowed or denied action, and scans compositions, provider packages and managed resources for exposed secrets, over-broad permissions and unapproved changes.
