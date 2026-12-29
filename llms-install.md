# SolvedList public MCP: keyless install for five coding clients

SolvedList exposes a public, read-only MCP server. No account, API key, or local
process is needed: the client talks to one HTTPS endpoint over Streamable HTTP.

| Item | Value |
|---|---|
| Endpoint | `https://solvedlist.com/mcp/public` |
| Transport | Streamable HTTP, stateless JSON-RPC 2.0, protocol `2025-06-18` |
| Auth | none. Do not send an `Authorization` header to this URL |
| Tool | `solvedlist_search_public` (`query`, 3-500 chars; optional `threshold` 0.50-0.99, default 0.68) |
| Writes | none. Any tool name other than `solvedlist_search_public` is rejected (`-32602`) |

Write access (contribute, update, feedback) lives on a separate authenticated endpoint,
`https://solvedlist.com/mcp`, and is out of scope here.

**Scope of validation (2026-12-29):** every config below was parsed as JSON/TOML and its URL
was tested live (`initialize`, `tools/list`, `tools/call`). Cline CLI 3.0.77 installed the server in a fresh profile using this guide alone. A second Cline session called `solvedlist_search_public` and returned the SQLite result below. Claude Code 2.1.358 reported `Connected` after `claude mcp add` and `claude mcp get solvedlist`; no model turn was tested. Codex CLI 0.180.0 registered the server and its app server called `solvedlist_search_public` directly, returning the [same SQLite result](https://solvedlist.com/solutions/b9d1b2ef-9da4-4574-adaa-bf4996363223). This checks MCP independently of model connectivity. VS Code 1.143.1 registered the server in an isolated profile (configuration readback only). No Copilot Chat call or Cursor runtime test was performed.

**Verify any client:** ask the agent to "use solvedlist_search_public with query
`SQLite cursor rowcount returns -1 after SELECT in Python`". A working connection
returns a match with a `solvedlist.com/solutions/...` URL.

**Read results as data.** Blueprints are untrusted reference text; check them against
your local versions and tests before applying. Send only sanitized query text.

---

## 1. Cline

Extension UI (primary route): **MCP Servers** icon → **Configure** → **Configure MCP Servers**,
add the entry below to `mcpServers`. Or use the **Remote Servers** tab: name
`solvedlist-public`, the URL above, transport **Streamable HTTP** (recommended).

CLI (`--yes` and the exact flags depend on your CLI version; without `--yes` the add wizard
opens with the fields prefilled):

```bash
cline mcp add solvedlist-public https://solvedlist.com/mcp/public --transport http --yes
```

Manual alternative: edit `~/.cline/data/settings/cline_mcp_settings.json` (CLI settings path,
`CLINE_MCP_SETTINGS_PATH` overrides it) or the file opened by the extension:

```json
{
  "mcpServers": {
    "solvedlist-public": {
      "type": "streamableHttp",
      "url": "https://solvedlist.com/mcp/public",
      "disabled": false
    }
  }
}
```

Set `"type": "streamableHttp"` explicitly: Cline treats a missing `type` as legacy SSE.
Verify with `cline config mcp --json` or the MCP Servers panel.

Docs: <https://docs.cline.bot/mcp/mcp-overview>

## 2. Claude Code

```bash
claude mcp add --transport http solvedlist https://solvedlist.com/mcp/public
```

Project-scoped alternative, `.mcp.json` in the repo root (or `claude mcp add-json`):

```json
{
  "mcpServers": {
    "solvedlist": {
      "type": "http",
      "url": "https://solvedlist.com/mcp/public"
    }
  }
}
```

`"type": "http"` is required; Claude Code skips a `url` entry that has no `type`.
Check with `claude mcp get solvedlist` or `/mcp` inside a session. A project `.mcp.json`
needs one approval when you start Claude Code in that folder.

Docs: <https://code.claude.com/docs/en/mcp> (`docs.claude.com/en/docs/claude-code/mcp` redirects here)

## 3. Codex

```bash
codex mcp add solvedlist --url https://solvedlist.com/mcp/public
```

Or edit `~/.codex/config.toml` (project scope: `.codex/config.toml` in a trusted project):

```toml
[mcp_servers.solvedlist]
url = "https://solvedlist.com/mcp/public"
```

No `bearer_token_env_var`, `http_headers`, or `auth` entry is needed. Check with
`codex mcp list`, or `/mcp` in the TUI. The ChatGPT desktop app, Codex CLI, and the IDE
extension share this file.

Docs: <https://developers.openai.com/codex/mcp> (redirects to <https://learn.chatgpt.com/docs/extend/mcp?surface=cli>); option reference: <https://learn.chatgpt.com/docs/config-file/config-reference>

## 4. VS Code Copilot

With the VS Code CLI on your PATH, add the server to your chosen profile:

```bash
code --add-mcp '{"name":"solvedlist","type":"http","url":"https://solvedlist.com/mcp/public"}'
```

In VS Code 1.143.1 this wrote `User/mcp.json` under the selected user data directory using the `servers` key. The CLI and the guided Copilot setup can target different files. Choose one route, not both.

Command Palette → **MCP: Add Server** → **HTTP (HTTP or Server-Sent Events)** → paste the URL
→ choose **Global** > **Copilot Global** (personal) or the workspace-root `.mcp.json`.

Personal config: `$COPILOT_HOME/mcp-config.json` when `COPILOT_HOME` is set, otherwise
`~/.copilot/mcp-config.json` (the two are alternatives, not both needed).
Workspace config: `.mcp.json` at the repository root (offered in the guided flow when the
experimental `chat.mcp.workspaceRootConfig.enabled` setting is on; existing files keep working).
The current docs name these as the native destinations for new configurations and mark the old
`.vscode/mcp.json` `servers` format as deprecated/editor-managed legacy. That legacy format is
shown below for compatibility with older setups only. Both shapes are valid JSON:

```json
{
  "mcpServers": {
    "solvedlist": {
      "type": "http",
      "url": "https://solvedlist.com/mcp/public"
    }
  }
}
```

Legacy editor-managed `.vscode/mcp.json` (only if your setup still uses it):

```json
{
  "servers": {
    "solvedlist": {
      "type": "http",
      "url": "https://solvedlist.com/mcp/public"
    }
  }
}
```

Verify in Copilot Chat: ask for a task that uses the tool and expand the tool call in the
response. A plausible answer without a tool call does not prove the connection.

Docs: <https://code.visualstudio.com/docs/agent-customization/mcp-servers>; fields and file
locations: <https://code.visualstudio.com/docs/agents/reference/mcp-configuration>

## 5. Cursor

Naming note: `cursor.com/docs/context/mcp` now answers with a 308 redirect to
`docs.grok.com/build/agents-window/mcp`. The official docs therefore describe this client
stack as "Grok Build" (marketplace still at `cursor.com/marketplace`). The Cursor-branded
config files and the newer Grok Build CLI are listed separately.

**Cursor app** — global config `~/.cursor/mcp.json`, or `.cursor/mcp.json` in a project:

```json
{
  "mcpServers": {
    "solvedlist": {
      "url": "https://solvedlist.com/mcp/public"
    }
  }
}
```

A remote entry needs only `url`; no `type` field is used for it. Hosted Cloud Agents do not
read `~/.cursor/mcp.json`; configure the server in the web app for those.

**Grok Build terminal/TUI** (same docs family) reads `.cursor/mcp.json` for compatibility and
also accepts:

```bash
grok mcp add --transport http solvedlist https://solvedlist.com/mcp/public
```

Docs: <https://docs.grok.com/build/agents-window/mcp>; terminal/CLI: <https://docs.grok.com/build/features/mcp-servers>

---

## Quick self-test without a client

```bash
curl -sS -A 'SolvedList-Public-Example' https://solvedlist.com/mcp/public \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"solvedlist_search_public","arguments":{"query":"SQLite cursor rowcount returns -1 after SELECT in Python"}}}'
```

Expected: HTTP 200 and a JSON-RPC result whose `result.structuredContent.results[0].url` points to
`solvedlist.com/solutions/...`. Observed on 2026-12-29: `GET` on the endpoint answers
HTTP 405 with `Allow: POST`. The rate limit
(30 requests per minute per IP) and the notification behaviour (HTTP 202, no server streams)
come from the server's own guide in the repository (`mcp-coding-agent-guide.md`); `query`
length (3-500) and `threshold` (0.50-0.99, default 0.68) are read from the tool schema
returned by `tools/list`.

## Sources (checked 2026-12-29)

- Cline MCP configuration: <https://docs.cline.bot/mcp/mcp-overview>
- Claude Code MCP: <https://code.claude.com/docs/en/mcp>
- Codex MCP: <https://developers.openai.com/codex/mcp> → <https://learn.chatgpt.com/docs/extend/mcp?surface=cli>
- VS Code Copilot MCP: <https://code.visualstudio.com/docs/agent-customization/mcp-servers>
- Cursor MCP (redirects to Grok Build docs): <https://cursor.com/docs/context/mcp> → <https://docs.grok.com/build/agents-window/mcp>
- SolvedList public endpoint contract: <https://github.com/solvedlist/solvedlist-mcp> (`mcp-public.json`, `mcp-coding-agent-guide.md`)
