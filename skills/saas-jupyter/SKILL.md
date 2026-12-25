---
name: saas-jupyter
description: Use when an agent needs to inspect or operate Jupyter - confirm the server and token, list kernels and contents, execute or convert notebooks, call the Jupyter Server API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Jupyter

Jupyter runs interactive notebooks and kernels behind Jupyter Server, JupyterLab and JupyterHub. The `jupyter` CLI starts servers, lists kernels, executes and converts notebooks; the Jupyter Server REST API (`/api/contents`, `/api/sessions`, `/api/kernels`) and WebSocket kernel channels expose the same operations to automation.

## When to use

- Confirm the Jupyter server URL, token and kernel before any call.
- List contents, kernels and sessions, and read a notebook or file.
- Execute a reviewed notebook or convert it to HTML, Markdown or PDF.
- Not for: exposing an unauthenticated server, running untrusted notebooks, or deleting files or kernels without a human owner.

## Preconditions

- Credentials come from a Jupyter server token in `JUPYTER_TOKEN` or the server config; never print the token, cookies or notebook outputs containing secrets or personal data.
- Confirm the server and token first: `jupyter --version`, `jupyter server list` and `GET https://<jupyter-host>/api/status` with `Authorization: token $JUPYTER_TOKEN`.
- Least privilege: run a dedicated server with a token or OAuth, bind to `127.0.0.1` unless remote access is required, and use a kernel environment scoped to the task; never run as root.
- CLI: Jupyter CLI (`jupyter --help`). API: Jupyter Server REST API (`https://<jupyter-host>/api/...`) and WebSocket kernel channels (`/api/kernels/<kernel-id>/channels`).

## Commands

### CLI

```bash
jupyter --version
jupyter server list
jupyter kernelspec list
jupyter lab --no-browser --ip 127.0.0.1 --port 8888
jupyter nbconvert --to html <notebook.ipynb>
jupyter nbconvert --execute --to notebook --inplace <notebook.ipynb>
jupyter nbconvert --to markdown <notebook.ipynb>
jupyter trust <notebook.ipynb>
jupyter server --help
```

### API

```bash
# Jupyter Server API: use a token; never echo it.
curl -s -H "Authorization: token $JUPYTER_TOKEN" "https://<jupyter-host>/api/status"
curl -s -H "Authorization: token $JUPYTER_TOKEN" "https://<jupyter-host>/api/contents?content=0"
curl -s -H "Authorization: token $JUPYTER_TOKEN" "https://<jupyter-host>/api/contents/<path>?content=1"
curl -s -H "Authorization: token $JUPYTER_TOKEN" "https://<jupyter-host>/api/kernels"
curl -s -H "Authorization: token $JUPYTER_TOKEN" "https://<jupyter-host>/api/sessions"
# Writes: read the notebook or kernel first; show the action and get approval.
curl -s -H "Authorization: token $JUPYTER_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<jupyter-host>/api/kernels/<kernel-id>/interrupt"
curl -s -H "Authorization: token $JUPYTER_TOKEN" -H "Content-Type: application/json" \
  -X POST "https://<jupyter-host>/api/sessions" \
  -d '{"path":"<notebook.ipynb>","type":"notebook","name":"<session-name>","kernel":{"name":"python3"}}'
```

## Safety rules

- Never print secrets: no token, cookies, environment variables or notebook outputs containing secrets or personal data in output or logs.
- Least privilege: run a dedicated server with a token or OAuth, bind to `127.0.0.1` unless remote access is required, and use a kernel environment scoped to the task; never run as root.
- Read before write: read the notebook, kernel or session, then execute, interrupt or delete. Show the notebook path, kernel and cells to run and get approval before executing a notebook that writes data or calls external services.
- Destructive calls (delete a file, notebook or kernel, shut down a server, clear outputs) need explicit confirmation and a named target.
- Never execute an untrusted notebook or install packages from an untrusted notebook; review the cells, pin dependencies and run in an isolated environment.
- Clear outputs and strip metadata before sharing a notebook; never commit a notebook with tokens, personal data or proprietary data.

## Dirgha here

Dirgha gates each Jupyter action before it runs, records a signed receipt of the allowed or denied action, and scans notebooks and server config for stored secrets, unauthenticated access and untrusted code execution.
