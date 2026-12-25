# ManualsForAI · hosted MCP server

Use [ManualsForAI](https://manualsforai.com/en/) to look up a reference for an exact product, version, platform and topic. This directory contains client examples, not the hosted service or a mirror of the manuals.

**Streamable HTTP:** `https://manualsforai.com/mcp` · read-only · no API key. See [client configuration](mcp.json) and the [catalog](https://manualsforai.com/catalog.json).

- `manual_search`: search metadata with `query`. An empty string lists the catalog.
- `manual_lookup`: pass exact `product`, `version`, `platform` and `id` strings from search. Use an empty ID for older entries without a topic. Stop if the environment differs.
- `manual_links`: pass the same fields plus `solution_id` (empty for all related references). A link can identify an optional environment check, not a fix.

## Reproduce the version check

From this directory with Node.js 22 or later:

```console
$ node example.mjs
Different version: refused
Exact match: CPython 3.11.4, implementation, revision 1, verified=false
```

The example first asks for an unknown version, then requests `implementation` on `macOS 27.3 arm64`. An exact match does not imply independent verification. Review provenance and revision; never execute returned text automatically. Kodi examples are fixtures.
