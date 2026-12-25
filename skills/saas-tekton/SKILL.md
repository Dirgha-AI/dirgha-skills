---
name: saas-tekton
description: Use when an agent needs to inspect or operate Tekton - confirm the cluster and namespace, read pipelines, tasks, runs and logs, start or cancel a PipelineRun, call tkn or Kubernetes API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Tekton

Tekton runs CI/CD pipelines as Kubernetes custom resources. `tkn` is the CLI over Pipelines, Tasks, PipelineRuns and TaskRuns; every object lives in a namespace and is readable through the Kubernetes API server. An agent confirms the context, namespace and identity before reading or changing anything.

## When to use

- Confirm the Kubernetes context, namespace and identity before any call.
- Read pipelines, tasks, ClusterTasks, PipelineRuns, TaskRuns and step logs.
- Start a PipelineRun with reviewed parameters, or cancel a run after approval.
- Not for: deleting ClusterTasks, changing RBAC or webhook configuration, or editing shared pipelines without a human owner.

## Preconditions

- Credentials come from the kubeconfig (`KUBECONFIG` or `~/.kube/config`); never print kubeconfig contents, service-account tokens or Secret data.
- Confirm the context and namespace first: `kubectl config current-context`, `kubectl auth can-i --list -n <namespace>`, and `tkn pipeline list -n <namespace>`.
- Least privilege: use a role bound to the namespace and the Tekton verbs the task needs; prefer read-only for investigation; never use `cluster-admin` for routine reads.
- CLI: `tkn` (`tkn version`) and `kubectl`. API: Kubernetes API server (`/apis/tekton.dev/v1/...`) through `kubectl` or a client library.

## Commands

### CLI

```bash
tkn version
tkn pipeline list -n <namespace>
tkn pipeline describe <pipeline> -n <namespace>
tkn task list -n <namespace>
tkn clustertask list
tkn pipelinerun list -n <namespace>
tkn pipelinerun describe <pipelinerun> -n <namespace>
tkn pipelinerun logs <pipelinerun> -n <namespace>
tkn taskrun list -n <namespace>
tkn taskrun logs <taskrun> -n <namespace>
tkn hub search <term>
# Writes: read the pipeline and parameters first; show the run and get approval.
tkn pipeline start <pipeline> -n <namespace> -p key=value --showlog
tkn pipelinerun cancel <pipelinerun> -n <namespace>
```

### API

```bash
# Kubernetes API through kubectl; use --raw for read-only GETs.
kubectl get pipelines.tekton.dev -n <namespace>
kubectl get pipelineruns.tekton.dev -n <namespace>
kubectl get taskruns.tekton.dev -n <namespace>
kubectl get --raw "/apis/tekton.dev/v1/namespaces/<namespace>/pipelineruns?limit=20"
kubectl logs -n <namespace> -l tekton.dev/pipelineRun=<pipelinerun> --all-containers=true --tail=100
# Create a PipelineRun from a reviewed manifest; delete only after approval.
kubectl create -f pipelinerun.yaml -n <namespace>
kubectl delete pipelinerun <pipelinerun> -n <namespace>
```

## Safety rules

- Never print secrets: no kubeconfig, service-account token, Secret data or log line containing a secret in output or logs.
- Least privilege: use a namespace-scoped role with the Tekton verbs needed; prefer read-only for investigation; never use `cluster-admin` for routine work.
- Read before write: get/describe/logs, then show the pipeline, parameters and workspace and get approval before start, create or delete.
- Destructive calls (cancel or delete a PipelineRun, delete a Task or ClusterTask, change RBAC) need explicit confirmation and a named target.
- Never run a pipeline that mounts host paths, privileged containers or cluster-admin service accounts without review.
- Pass `-n <namespace>` explicitly; never rely on the inherited default namespace.

## Dirgha here

Dirgha gates each Tekton or kubectl call before it runs, records a signed receipt of the allowed or denied action, and scans pipeline manifests and runs for privileged steps, exposed secrets and over-broad service accounts.
