---
name: saas-istio
description: Use when an agent needs to inspect or operate Istio - confirm the mesh and namespace, read proxies, config, certificates and analysis findings, run istioctl or Kubernetes API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Istio

Istio is a service mesh that configures Envoy sidecars and gateways through Kubernetes custom resources and a control plane (Istiod). `istioctl` analyzes configuration, reads proxy state and describes workloads; `kubectl` reads and changes the mesh CRDs. An agent confirms the context, namespace and mesh before reading or changing anything.

## When to use

- Confirm the Kubernetes context, namespace and mesh revision before any call.
- Read proxy sync status, clusters, listeners, routes, endpoints and certificate metadata.
- Analyze mesh configuration and read VirtualServices, DestinationRules, Gateways and authorization policies.
- Apply a reviewed mesh policy or route change after approval.
- Not for: changing mesh-wide mTLS or authorization policy to permissive, or editing control-plane configuration without a human owner.

## Preconditions

- Credentials come from the kubeconfig (`KUBECONFIG` or `~/.kube/config`); never print kubeconfig contents, service-account tokens or Secret data.
- Confirm the context and namespace first: `kubectl config current-context`, `istioctl version`, and `istioctl analyze -n <namespace>`.
- Least privilege: use a role bound to the namespace and the Istio resources the task needs; prefer read-only for investigation; never use `cluster-admin` for routine reads.
- CLI: `istioctl` (`istioctl version`) and `kubectl`. API: Kubernetes API server (`/apis/networking.istio.io/...`, `/apis/security.istio.io/...`), the Envoy admin API on the sidecar (`http://127.0.0.1:15000/...`) and Istiod debug endpoints (`:15014/debug/...`).

## Commands

### CLI

```bash
istioctl version
kubectl config current-context
istioctl analyze -n <namespace>
istioctl analyze --all-namespaces
istioctl proxy-status
istioctl proxy-config cluster <pod> -n <namespace>
istioctl proxy-config listener <pod> -n <namespace>
istioctl proxy-config route <pod> -n <namespace>
istioctl proxy-config endpoint <pod> -n <namespace>
istioctl proxy-config secret <pod> -n <namespace>
istioctl experimental describe pod <pod> -n <namespace>
istioctl x precheck
istioctl waypoint list
istioctl ztunnel-config workloads
kubectl get virtualservices.networking.istio.io -A
kubectl get destinationrules.networking.istio.io -A
kubectl get gateways.networking.istio.io -A
kubectl get peerauthentications.security.istio.io -A
kubectl get authorizationpolicies.security.istio.io -A
```

### API

```bash
# Kubernetes API through kubectl; use --raw for read-only GETs.
kubectl get --raw "/apis/networking.istio.io/v1/namespaces/<namespace>/virtualservices"
kubectl get --raw "/apis/security.istio.io/v1/namespaces/<namespace>/authorizationpolicies"
# Envoy admin API on the sidecar: read-only config and stats.
kubectl exec -n <namespace> <pod> -c istio-proxy -- \
  curl -s http://127.0.0.1:15000/config_dump
kubectl exec -n <namespace> <pod> -c istio-proxy -- \
  curl -s http://127.0.0.1:15000/clusters
# Apply a reviewed mesh resource; delete only after approval.
kubectl apply -f virtualservice.yaml -n <namespace>
kubectl delete virtualservice <name> -n <namespace>
```

## Safety rules

- Never print secrets: no kubeconfig, service-account token, Secret data, private key or certificate material; `proxy-config secret` shows metadata only.
- Least privilege: use a namespace-scoped role with the Istio verbs needed; prefer read-only for investigation; never use `cluster-admin` for routine work.
- Read before write: analyze, get/describe, then show the mesh resource change and get approval before apply, patch or delete.
- Destructive calls (delete a VirtualService, Gateway, AuthorizationPolicy or PeerAuthentication, switch mTLS to permissive) need explicit confirmation and a named target.
- Never disable mTLS, authorization policies or telemetry mesh-wide without a human owner; never open a gateway to all hosts without review.
- Pass `-n <namespace>` explicitly; never rely on the inherited default namespace.

## Dirgha here

Dirgha gates each Istio or kubectl call before it runs, records a signed receipt of the allowed or denied action, and scans mesh policies, gateways and proxy configuration for permissive mTLS, open routes and exposed secrets.
