# MCP `server.json` drafts (unpublished)

One draft per MCP server, written against the Official MCP Registry schema
(`https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json` — the
maintained schema hosted by the registry, not a schema invented here). Nothing in this
folder is published: publishing needs the `io.github.Dirgha-AI` namespace, which is a
Salik-owned GitHub-auth step.

| Draft | Server name | Package | Transport |
|---|---|---|---|
| `dirgha-mcp/server.json` | `io.github.Dirgha-AI/dirgha-mcp` | npm `@dirgha/code` 2.1.4 | stdio |
| `lokahi/server.json` | `io.github.Dirgha-AI/lokahi` | PyPI `lokahi` 1.3.2 | stdio |
| `abundance-mcp/server.json` | `io.github.Dirgha-AI/abundance-mcp` | npm `@dirgha/abundance` 0.1.1 | stdio |

Transports are declared truthfully: all three servers speak MCP over stdio locally today
(Dirgha's native host serves its tool registry over stdio; Lokahi's console script is its
stdio proxy; Abundance's MCP bin uses a stdio transport). No `remotes` endpoint is claimed,
because no public remote endpoint runs.

## Placeholder fields awaiting a real publish decision

- **Abundance package identifier/version** — `@dirgha/abundance` 0.1.1 is the local package
  record; the package is not published to npm yet (registry lookup returns 404). The
  `packages` entry becomes real only when the publish-or-not decision lands and the package
  is on npm.
- **Lokahi package version** — `1.3.2` is the version in the Lokahi repository; the live
  PyPI version is older until 1.3.2 is published. Publish first, then the registry entry.
- **`mcpName` ownership markers** — the registry verifies package ownership via an
  `mcpName` field (npm) or an `mcp-name:` line in the package README (PyPI). Those markers
  belong in the Dirgha, Lokahi, and Abundance packages, not in this repo, and are still to
  be added there.
- **Binary/argument selection** — which installed binary a registry client launches (for
  Dirgha, the native host's `--mcp` mode) is a publish-time decision; the drafts declare
  package + stdio transport only.
- **Repository `id`** — optional in the schema; fill from the GitHub API at publish time if
  wanted.

Salik-only remainder for this surface: authenticate the `io.github.Dirgha-AI` namespace,
publish the three entries (e.g. with the registry's `mcp-publisher` validate/publish flow),
and confirm each entry with the registry search API.
