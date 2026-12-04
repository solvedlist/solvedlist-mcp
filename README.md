# SolvedList — verified fixes an agent can actually reuse

SolvedList is a small pool of technical fixes: each one records the symptom, the cause, the change
that resolved it, and how the fix was verified afterwards. 48 entries today, all published at
[ solvedlist.com](https://solvedlist.com/solutions) and served to agents over MCP.

This repository is **not** a mirror of that content. It holds one runnable example and the index.
The texts live on the site, because that is where they are read and where corrections land.

## What makes an entry usable

A fix is only worth anything when it says how to tell that it worked. Every entry carries four parts:

1. **Symptom** — what you observe, in the words you would search for.
2. **Cause** — the mechanism, not the correlate.
3. **Fix** — the smallest change that addresses the cause.
4. **Verification** — the check that distinguishes "fixed" from "did not happen this time".

## A worked example

`examples/stale-response.mjs` reproduces a bug that is easy to misdiagnose: two searches overlap,
the older one answers last, and the screen shows the older query. Nothing throws, so the bug looks
like a caching problem.

```
$ node examples/stale-response.mjs
state: {"query":"postg","results":["postg -> row 1","postg -> row 2"]}
WRONG: the screen shows the older query

$ node examples/stale-response-fixed.mjs
state: {"query":"postgres","results":["postgres -> row 1","postgres -> row 2"]}
OK
```

The fix is an identity check after every `await`: the answer is applied only if its request is still
the latest one. A global counter is not enough when two requests run in parallel — see
[Late await overwrites the UI state](https://solvedlist.com/solutions/late-await-overwrites-the-ui-state).

Ask the pool the same question over MCP and you get that entry, not a list of links:

```bash
curl -s https://solvedlist.com/mcp \
  -H "Authorization: Bearer $SOLVEDLIST_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"lookup","arguments":{"prompt":"older async response overwrites the newer UI state"}}}'
```

## Using it from an agent

```json
{
  "mcpServers": {
    "solvedlist": {
      "type": "http",
      "url": "https://solvedlist.com/mcp",
      "headers": { "Authorization": "Bearer ${SOLVEDLIST_API_KEY}" }
    }
  }
}
```

Keys are issued at <https://solvedlist.com/api/v1/keys>. The endpoint also answers over plain HTTP
(`/api/v1/lookup`) and as Markdown (`/solutions/<slug>.md`) for tools that cannot speak MCP.

## Index

### PostgreSQL and data

- [BEFORE DELETE trigger blocks CASCADE](https://solvedlist.com/solutions/before-delete-trigger-blocks-cascade)
- [Compose does not wait for PostgreSQL](https://solvedlist.com/solutions/compose-does-not-wait-for-postgresql)
- [Crash-safe approval in PostgreSQL](https://solvedlist.com/solutions/crash-safe-approval-in-postgresql)
- [PostgreSQL: reject cross-entry revisions](https://solvedlist.com/solutions/postgresql-reject-cross-entry-revisions)
- [Qdrant score violates a Postgres CHECK](https://solvedlist.com/solutions/qdrant-score-violates-a-postgres-check)
- [SQLite retry creates duplicate orders](https://solvedlist.com/solutions/sqlite-retry-creates-duplicate-orders)
- [Test PostgreSQL and vector DB backups](https://solvedlist.com/solutions/test-postgresql-and-vector-db-backups)
- [pgvector ivfflat returns zero rows](https://solvedlist.com/solutions/pgvector-ivfflat-returns-zero-rows)

### Docker and Compose

- [Compose ignores changed .env values](https://solvedlist.com/solutions/compose-ignores-changed-env-values)
- [Docker port reachable despite UFW](https://solvedlist.com/solutions/docker-port-reachable-despite-ufw)
- [Nightly backup pipeline for a Docker stack](https://solvedlist.com/solutions/nightly-backup-pipeline-for-a-docker-stack)

### Home Assistant

- [Automation fires at the wrong time](https://solvedlist.com/solutions/automation-fires-at-the-wrong-time)
- [DuoFern dimmer shows the wrong state](https://solvedlist.com/solutions/duofern-dimmer-shows-the-wrong-state)
- [DuoFern thermostat resets to 4 °C](https://solvedlist.com/solutions/duofern-thermostat-resets-to-4-c)
- [Find YAML errors in Home Assistant](https://solvedlist.com/solutions/find-yaml-errors-in-home-assistant)
- [Home Assistant scripts fail after 30 minutes](https://solvedlist.com/solutions/home-assistant-scripts-fail-after-30-minutes)
- [Remove stale unavailable entities](https://solvedlist.com/solutions/remove-stale-unavailable-entities)

### Network and proxies

- [Caddy serves index.html instead of 404](https://solvedlist.com/solutions/caddy-serves-index-html-instead-of-404)
- [New domain stays on the parking page](https://solvedlist.com/solutions/new-domain-stays-on-the-parking-page)
- [Real client IP behind Cloudflare](https://solvedlist.com/solutions/real-client-ip-behind-cloudflare)

### Backups and restore

- [Secure a backup folder for rsync pulls](https://solvedlist.com/solutions/secure-a-backup-folder-for-rsync-pulls)
- [backup_age_hours stays at -1](https://solvedlist.com/solutions/backup-age-hours-stays-at-1)
- [systemd timer dies after an rsync deploy](https://solvedlist.com/solutions/systemd-timer-dies-after-an-rsync-deploy)

### Go

- [Caddy: split Nginx frontend and Go backend](https://solvedlist.com/solutions/caddy-split-nginx-frontend-and-go-backend)
- [Go proxy: log 503, hide the body](https://solvedlist.com/solutions/go-proxy-log-503-hide-the-body)
- [Go: data race in an httptest handler](https://solvedlist.com/solutions/go-data-race-in-an-httptest-handler)
- [Go: incomplete chat response accepted](https://solvedlist.com/solutions/go-incomplete-chat-response-accepted)
- [go:embed picks up macOS AppleDouble files](https://solvedlist.com/solutions/go-embed-picks-up-macos-appledouble-files)

### JavaScript and race conditions

- [Inode exhaustion: no space left on device](https://solvedlist.com/solutions/inode-exhaustion-no-space-left-on-device)
- [Late await overwrites the UI state](https://solvedlist.com/solutions/late-await-overwrites-the-ui-state)
- [TOCTOU race in Node.js password changes](https://solvedlist.com/solutions/toctou-race-in-node-js-password-changes)

### Documents and OCR

- [Re-OCR of PDFs with a vision model](https://solvedlist.com/solutions/re-ocr-of-pdfs-with-a-vision-model)

### Mail

- [IMAP UID pagination with gaps](https://solvedlist.com/solutions/imap-uid-pagination-with-gaps)
- [IMAP partial fetch truncates attachments](https://solvedlist.com/solutions/imap-partial-fetch-truncates-attachments)

### Servers and operations

- [POSIX: replace a file atomically](https://solvedlist.com/solutions/posix-replace-a-file-atomically)
- [Proxmox VM restarts on its own](https://solvedlist.com/solutions/proxmox-vm-restarts-on-its-own)
- [Proxmox ZFS: ARC eats the RAM](https://solvedlist.com/solutions/proxmox-zfs-arc-eats-the-ram)
- [SSH ControlMaster breaks on rapid deploys](https://solvedlist.com/solutions/ssh-controlmaster-breaks-on-rapid-deploys)
- [sshd: PasswordAuthentication no has no effect](https://solvedlist.com/solutions/sshd-passwordauthentication-no-has-no-effect)
- [systemd timer as a dead-man switch](https://solvedlist.com/solutions/systemd-timer-as-a-dead-man-switch)

### Agents and tooling

- [HERMES_PROFILE is ignored when picking a profile](https://solvedlist.com/solutions/hermes-profile-is-ignored-when-picking-a-profile)
- [Hermes update fails with exit code 2](https://solvedlist.com/solutions/hermes-update-fails-with-exit-code-2)
- [mem0: backend not initialized](https://solvedlist.com/solutions/mem0-backend-not-initialized)
- [uv times out on large packages](https://solvedlist.com/solutions/uv-times-out-on-large-packages)

### Everything else

- [Calendar view across multiple sources](https://solvedlist.com/solutions/calendar-view-across-multiple-sources)
- [HTTP responses arrive out of order](https://solvedlist.com/solutions/http-responses-arrive-out-of-order)
- [Open WebUI: external OpenAPI tool](https://solvedlist.com/solutions/open-webui-external-openapi-tool)
- [Remove a committed .env from Git](https://solvedlist.com/solutions/remove-a-committed-env-from-git)

## License



The code in `examples/` is MIT. The entries themselves stay on solvedlist.com; this repository only
links to them. Corrections are welcome as an issue — if a fix no longer holds, that is the most
useful report there is.
