# MCP `server.json` drafts (unpublished)

One draft per MCP server, written against the Official MCP Registry schema at `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`.

Nothing in this folder is published. Publishing requires authentication for the `io.github.Dirgha-AI` namespace.

| Draft | Server name | Package | Transport |
|---|---|---|---|
| `dirgha-mcp/server.json` | `io.github.Dirgha-AI/dirgha-mcp` | npm `@dirgha/code` 2.1.4 | stdio |
| `lokahi/server.json` | `io.github.Dirgha-AI/lokahi` | PyPI `lokahi` 1.3.2 | stdio |
| `abundance-mcp/server.json` | `io.github.Dirgha-AI/abundance-mcp` | npm `@dirgha/abundance` 0.1.1 | stdio |

All three drafts use local stdio transport. Dirgha's native host serves its tool registry over stdio, Lokahi's console script is its stdio proxy, and Abundance's MCP binary uses a stdio transport. No remote endpoint is claimed because none runs publicly.

## Fields to resolve before publication

- **Abundance package identifier and version.** `@dirgha/abundance` 0.1.1 is the local package record, but the package is not on npm yet. The `packages` entry becomes usable only after the package is published.
- **Lokahi package version.** `1.3.2` is the version in the Lokahi repository. PyPI still serves an older version, so publish 1.3.2 before adding the registry entry.
- **`mcpName` ownership markers.** The registry verifies package ownership through an `mcpName` field for npm or an `mcp-name:` line in the PyPI README. Add those markers in the Dirgha, Lokahi, and Abundance packages.
- **Binary and argument selection.** Decide which installed binary a registry client launches. Dirgha's native host uses `--mcp`; the drafts currently declare only the package and stdio transport.
- **Repository `id`.** This field is optional. Fill it from the GitHub API at publication time if needed.

## Publishing checklist

1. Authenticate the `io.github.Dirgha-AI` namespace.
2. Resolve the package versions and ownership markers above.
3. Validate and publish each entry with the registry's `mcp-publisher` flow.
4. Confirm each entry through the registry search API.
