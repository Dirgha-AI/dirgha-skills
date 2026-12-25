---
name: saas-docker
description: Use when an agent needs to inspect or change Docker - confirm the daemon and context, read containers, images, logs or compose state, build and run containers, call the Engine API, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Docker

Docker builds, runs and ships containers through the Engine API; the `docker` CLI and `docker compose` are clients of that API. Socket access is root-equivalent on the host, so every command is a privileged action.

## When to use

- Confirm the daemon, context and registry before building, running or pushing.
- Read state: containers, images, logs, inspect fields, compose services, disk usage.
- Build an image from a reviewed Dockerfile, or run a one-off container with a bounded mount.
- Not for: privileged containers, mounting the Docker socket into a container, or pushing to a public registry without approval.

## Preconditions

- Credentials come from the Docker config (`~/.docker/config.json`), a credential helper or the environment. Never print registry passwords, auth tokens or `docker inspect` environment blocks.
- Confirm the daemon and context first: `docker version`, `docker context ls`, `docker info --format '{{.ServerVersion}}'`.
- Least privilege: use a non-root user in the container, drop capabilities, and mount only the paths the task needs.
- CLI: `docker --version`, `docker compose version`. API: Docker Engine API over the Unix socket or a TLS endpoint.

## Commands

### CLI

```bash
docker version
docker context ls
docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}'
docker logs --tail 100 "<container>"
docker inspect --format '{{.State.Status}} {{.Config.Image}}' "<container>"
docker compose config --no-interpolate
docker compose ps
docker compose logs --tail 100
docker system df
docker build -t "<registry>/<image>:<tag>" .
```

### API

```bash
# The Engine API listens on the local Unix socket; treat socket access as root.
curl --unix-socket /var/run/docker.sock http://localhost/containers/json?all=1
curl --unix-socket /var/run/docker.sock http://localhost/images/json
curl --unix-socket /var/run/docker.sock http://localhost/containers/<id>/logs?stdout=1&stderr=1&tail=100
# Remote daemons use TLS with client certificates; never disable TLS verification.
```

## Safety rules

- Never print secrets: no `docker inspect` full output (it includes environment variables), no `docker compose config` without `--no-interpolate` when `.env` may hold credentials, no `docker history` of secret-bearing layers, no registry credentials.
- Least privilege: run as a non-root user, drop Linux capabilities, use a read-only root filesystem where possible, and mount only the needed paths.
- Read before write: ps/inspect/logs, then `docker compose config --no-interpolate`, then build or run. Show the image digest and mounts and get approval before run, push or prune.
- Never use `--privileged`, never mount `/var/run/docker.sock` into a container, and never publish a container port to `0.0.0.0` without review.
- Pin base images by digest; never pull and run an untagged `latest` image in production.
- Destructive calls (`docker system prune`, `docker volume rm`, `docker compose down -v`) need explicit confirmation and a named target.

## Dirgha here

Dirgha gates container builds, runs and pushes before they execute, records a signed receipt of each allowed or denied action, and scans images and Dockerfiles for embedded secrets and risky runtime flags.
