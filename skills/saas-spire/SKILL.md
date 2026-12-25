---
name: saas-spire
description: Use when an agent needs to inspect or change SPIFFE/SPIRE - check server and agent health, read registration entries, agents or trust bundles, fetch workload SVIDs, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# SPIFFE/SPIRE

SPIRE issues SPIFFE identities (SVIDs) to workloads: the SPIRE Server holds registration entries, attested agents and trust bundles, and the SPIRE Agent serves the Workload API over a local Unix socket. The `spire-server` and `spire-agent` CLIs are the clients for those gRPC APIs.

## When to use

- Check SPIRE Server and Agent health and the trust domain.
- Read registration entries, attested agents and trust bundles.
- Create or delete a registration entry after review, or fetch an SVID for a workload.
- Not for: rotating the trust domain, changing upstream authority or CA keys, or deleting entries for another team without a human owner.

## Preconditions

- Credentials come from the local SPIRE Server admin socket or a delegated admin identity; the Workload API is authenticated by the agent's Unix socket permissions. Never print join tokens, SVID private keys or bundle private keys.
- Confirm the server and trust domain first: `spire-server healthcheck` and `spire-server bundle show -format spiffe`.
- Least privilege: use a read-only admin identity for inspection; create entries only with the exact selectors and SPIFFE ID the workload needs.
- CLI: `spire-server --version`, `spire-agent --version`. API: SPIRE Server gRPC API and the Workload API gRPC over the agent Unix socket.

## Commands

### CLI

```bash
spire-server --version
spire-server healthcheck
spire-server bundle show -format spiffe
spire-server entry show
spire-server entry show -spiffeID spiffe://<trust-domain>/<path>
spire-server agent list
spire-server agent show -spiffeID spiffe://<trust-domain>/<agent-path>
spire-agent healthcheck -socketPath /run/spire/sockets/agent.sock
spire-agent api fetch x509 -socketPath /run/spire/sockets/agent.sock
spire-agent api fetch jwt -audience <audience> -socketPath /run/spire/sockets/agent.sock
# Writes: read the parent agent and selectors first, then create the entry.
spire-server entry create -parentID spiffe://<trust-domain>/<agent-path> \
  -spiffeID spiffe://<trust-domain>/<workload-path> -selector unix:uid:<uid>
spire-server entry delete -entryID <entry-id>
```

### API

```bash
# Workload API (gRPC over the agent Unix socket): spire.api.workload.SpiffeWorkloadAPI.
spire-agent api fetch x509 -socketPath /run/spire/sockets/agent.sock -write <output-dir>
spire-agent api fetch jwt -audience <audience> -socketPath /run/spire/sockets/agent.sock
# Inspect the fetched SVID without printing the private key.
openssl x509 -in <output-dir>/svid.0.pem -noout -subject -issuer -dates
# Server API (gRPC on the server admin socket): spire.api.server.*; spire-server is the client.
spire-server entry show -socketPath /run/spire/server/private/api.sock
spire-server bundle list -socketPath /run/spire/server/private/api.sock
```

## Safety rules

- Never print secrets: no join token, SVID private key, CA key or bundle private key in output or logs.
- Least privilege: use a read-only admin identity for inspection; create entries with the exact selectors and SPIFFE ID the workload needs; never use a parent agent broader than required.
- Read before write: show the entry, parent agent, selectors and SPIFFE ID, then create or delete after approval.
- Destructive calls (delete an entry, evict an agent, delete a federated bundle) need explicit confirmation and a named target.
- Never change the trust domain, upstream authority, CA key manager or server config without a human owner.
- Treat join tokens and SVID private keys as secrets; write fetched SVIDs only to a protected path and never into a conversation.

## Dirgha here

Dirgha gates each SPIRE admin call before it runs, records a signed receipt of the allowed or denied action, and scans registration entries for over-broad selectors, wildcard SPIFFE IDs and stale agents.
