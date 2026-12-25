---
name: saas-cilium
description: Use when an agent needs to inspect or operate Cilium - confirm the cluster and namespace, read agent status, endpoints, services, identities and policies, run cilium or cilium-dbg or Hubble calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Cilium

Cilium provides eBPF-based networking, security and observability for Kubernetes. The `cilium` CLI checks status and runs connectivity tests, `cilium-dbg` inside the agent reads endpoints, services, identities and policies, Hubble observes flows, and Kubernetes CRDs hold network policies. An agent confirms the context, namespace and node before reading or changing anything.

## When to use

- Confirm the Kubernetes context, namespace and Cilium agent health before any call.
- Read agent status, endpoints, services, identities, network policies and Hubble flows.
- Run a bounded drop monitor or flow observation for an incident.
- Apply a reviewed CiliumNetworkPolicy or change a Cilium config after approval.
- Not for: disabling network policy enforcement, changing cluster-wide datapath settings, or deleting Cilium CRDs without a human owner.

## Preconditions

- Credentials come from the kubeconfig (`KUBECONFIG` or `~/.kube/config`); never print kubeconfig contents, service-account tokens or Secret data.
- Confirm the context and agent health first: `kubectl config current-context`, `cilium status`, and `kubectl -n kube-system get pods -l k8s-app=cilium`.
- Least privilege: use a role bound to the namespace and the Cilium resources the task needs; prefer read-only for investigation; never use `cluster-admin` for routine reads.
- CLI: `cilium` (`cilium version`), `cilium-dbg` inside the agent pod, `hubble` and `kubectl`. API: the Cilium agent API on the Unix socket `/var/run/cilium/cilium.sock` (or `cilium-dbg -H unix:///var/run/cilium/cilium.sock`), the Kubernetes API server (`/apis/cilium.io/v2/...`) and Hubble Relay gRPC on port 4245.

## Commands

### CLI

```bash
cilium version
kubectl config current-context
cilium status
cilium status --verbose
cilium config view
cilium connectivity test
kubectl -n kube-system get pods -l k8s-app=cilium
kubectl -n kube-system exec ds/cilium -- cilium-dbg status
kubectl -n kube-system exec ds/cilium -- cilium-dbg endpoint list
kubectl -n kube-system exec ds/cilium -- cilium-dbg service list
kubectl -n kube-system exec ds/cilium -- cilium-dbg identity list
kubectl -n kube-system exec ds/cilium -- cilium-dbg policy get
timeout 10 kubectl -n kube-system exec ds/cilium -- cilium-dbg monitor --type drop
hubble observe --namespace <namespace> --last 20
kubectl get ciliumnetworkpolicies.cilium.io -A
kubectl get ciliumclusterwidenetworkpolicies.cilium.io
```

### API

```bash
# Agent API over the Unix socket: read-only health and status.
kubectl -n kube-system exec ds/cilium -- cilium-dbg -H unix:///var/run/cilium/cilium.sock status
kubectl -n kube-system exec ds/cilium -- cilium-dbg -H unix:///var/run/cilium/cilium.sock endpoint list
# Kubernetes API through kubectl; use --raw for read-only GETs.
kubectl get --raw "/apis/cilium.io/v2/namespaces/<namespace>/ciliumnetworkpolicies"
kubectl get --raw "/apis/cilium.io/v2/ciliumclusterwidenetworkpolicies"
# Apply a reviewed policy; delete only after approval.
kubectl apply -f ciliumnetworkpolicy.yaml -n <namespace>
kubectl delete ciliumnetworkpolicy <name> -n <namespace>
```

## Safety rules

- Never print secrets: no kubeconfig, service-account token, Secret data or packet payloads containing personal data in output or logs.
- Least privilege: use a namespace-scoped role with the Cilium verbs needed; prefer read-only for investigation; never use `cluster-admin` for routine work.
- Read before write: status, policy get and Hubble flows, then show the policy or config change and get approval before apply, patch or delete.
- Destructive calls (delete a CiliumNetworkPolicy, CiliumClusterwideNetworkPolicy or CiliumEndpoint, change datapath config) need explicit confirmation and a named target.
- Never disable network policy enforcement, host firewall or Hubble; never run an unbounded monitor or Hubble observe without a timeout or `--last`.
- Pass `-n <namespace>` explicitly; never rely on the inherited default namespace.

## Dirgha here

Dirgha gates each Cilium or kubectl call before it runs, records a signed receipt of the allowed or denied action, and scans network policies, agent config and flows for missing isolation, over-broad allow rules and exposed secrets.
