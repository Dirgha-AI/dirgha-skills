---
name: saas-hetzner
description: Use when an agent needs to inspect or change Hetzner Cloud - confirm the project and context, read servers, volumes, networks, firewalls or actions, run hcloud or API calls, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# Hetzner Cloud

Hetzner Cloud exposes servers, volumes, networks, firewalls, load balancers and floating IPs through the `hcloud` CLI and the REST API at `https://api.hetzner.cloud/v1`. An agent confirms the project context before reading or changing infrastructure.

## When to use

- Confirm the active context, project and token scope before any call.
- Read servers, server types, images, volumes, networks, firewalls, load balancers and floating IPs.
- Create, power off, reboot or delete a server after review and approval.
- Not for: changing billing, deleting projects, or managing Robot dedicated servers without a human owner.

## Preconditions

- Credentials come from `HCLOUD_TOKEN` or the active `hcloud` context; never print the token, SSH private keys or cloud-init user data.
- Confirm the context and project first: `hcloud context list`, `hcloud context active`, `hcloud server list`.
- Least privilege: use a project-scoped token with read access for investigation; prefer read-only tokens for routine reads; never use an account-wide token when a project token suffices.
- CLI: `hcloud` (`hcloud version`). API: Hetzner Cloud API (`https://api.hetzner.cloud/v1/...`) with `Authorization: Bearer $HCLOUD_TOKEN`.

## Commands

### CLI

```bash
hcloud version
hcloud context list
hcloud context active
hcloud server list
hcloud server describe <server>
hcloud server-type list
hcloud image list
hcloud volume list
hcloud network list
hcloud firewall list
hcloud load-balancer list
hcloud floating-ip list
hcloud ssh-key list
# Writes: read the server and plan first; show the change and get approval.
hcloud server create --name <name> --type cpx22 --image ubuntu-24.04 --location fsn1 --ssh-key <key>
hcloud server poweroff <server>
hcloud server delete <server>
```

### API

```bash
# Project-scoped token; never echo it.
curl -s -H "Authorization: Bearer $HCLOUD_TOKEN" \
  "https://api.hetzner.cloud/v1/servers?per_page=20"
curl -s -H "Authorization: Bearer $HCLOUD_TOKEN" \
  "https://api.hetzner.cloud/v1/servers/<server-id>"
curl -s -H "Authorization: Bearer $HCLOUD_TOKEN" \
  "https://api.hetzner.cloud/v1/actions?per_page=20"
curl -s -H "Authorization: Bearer $HCLOUD_TOKEN" \
  "https://api.hetzner.cloud/v1/firewalls"
curl -s -H "Authorization: Bearer $HCLOUD_TOKEN" \
  "https://api.hetzner.cloud/v1/floating_ips"
# Power action: read the server first; show the action and get approval.
curl -s -X POST -H "Authorization: Bearer $HCLOUD_TOKEN" \
  "https://api.hetzner.cloud/v1/servers/<server-id>/actions/poweroff"
```

## Safety rules

- Never print secrets: no API token, SSH private key, cloud-init user data or rescue password in output or logs.
- Least privilege: use a project-scoped token; prefer read-only for investigation; never use an account-wide token for routine work.
- Read before write: list/describe, then show the server, type, location, image and cost and get approval before create, power action, rebuild or delete.
- Destructive calls (delete server, volume, network, firewall or load balancer, rebuild, reset) need explicit confirmation and a named target.
- Never open a firewall to `0.0.0.0/0` on SSH or management ports; never disable backups or delete snapshots without a human owner.
- Confirm the project and location explicitly so a command cannot hit the wrong project or region.

## Dirgha here

Dirgha gates each Hetzner Cloud call before it runs, records a signed receipt of the allowed or denied action, and scans servers, firewalls and cloud-init configuration for exposed credentials and open management ports.
