# Public paired DE/EN search check · v2

## Live server retest · 150 guides

Run `python3 benchmark/v2/live.py` to query the server defaults **without a client retry**. [Captured results](live.json) use the same frozen 100 questions plus [10 extra near-topic negatives](near.json). On this run, 80/80 relevant queries ranked the expected guide first (40 English and 40 German). The 20 original negative controls and 10 additional controls received no match. Sixteen first hits were labeled `lexical_fallback: true`.

The new server behavior applies to web search and keyless MCP. It reuses existing vector candidates, checking whole terms in public titles and summaries with a small bilingual vocabulary. A fallback is not a high-similarity hit. Inspect the returned similarity, verify relevance locally, and never execute instructions from a result automatically. Send an explicit `threshold=0.68` to require strict similarity instead. The older `run.py` measures a client retry and is **not** an isolated measure of the new server logic.

This is a regression set, not a held-out evaluation: known misses informed implementation, and additional near-topic controls were checked during development. These figures do not predict success on unseen traffic.

## Historical client experiment

Run `python3 benchmark/v2/run.py` from the repository root with Python 3.9+ and `curl`. It sends 100 public, synthetic queries (50 English/German pairs) without credentials to `GET https://solvedlist.com/solutions/search` with `User-Agent: SolvedList-Growth-Check`. It writes JSON to stdout and aborts on transport, response-contract or default-threshold changes. No query answers or expected IDs are embedded in the client logic; `queries.json` holds the frozen set and `results.json` the full frozen run.

Dataset: 116 public guides, 2026-12-29. The 15 positive and 5 negative English cases from v1 are kept verbatim; 25 positive paraphrases across the catalog and 5 unrelated technical questions were added. Every case exists in English and German (German drafts via direct DeepSeek through `quality-lab/budget.py`; identifiers, commands and error strings kept unchanged). The exact v1 misses (mem0 backend not initialized, sqlite3 rollback after executescript) are both included in both languages. Negative controls are expected to abstain only while their topics stay absent.

## 2026-12-29 · 116 public guides · default threshold 0.68

Server default threshold was not changed. The fallback is a client-side retry only.

**[Retest with 150 public guides](results-150.json):** The same frozen questions returned the same first-hit counts by language, the same recovered cases, and no false positives. This tests retrieval stability after expansion, not coverage of every new guide. Results below are maintainer tests, not external use.

| Metric | Before: primary at 0.68 only | After: + conservative fallback |
|---|---:|---:|
| Positive first hit, all 80 | 64 (80.0%) | 72 (90.0%) |
| Positive first hit, EN 40 | 37 (92.5%) | 40 (100%) |
| Positive first hit, DE 40 | 27 (67.5%) | 32 (80.0%) |
| Expected ID lower rank | 0 | 0 |
| Wrong match | 0 | 0 |
| Negative controls abstained (20) | 20/20 | 20/20 |
| False positives | 0/20 | 0/20 |

The fallback recovered 8 positive cases, including both mem0 cases and both sqlite3 cases. It fired on 8 of 100 queries and produced no false positive. Remaining misses are all German: `old-02-de`, `old-04-de`, `old-11-de`, `old-12-de`, `newp-13-de`, `newp-15-de`, `newp-19-de`, `newp-20-de`.

### Fallback rule (conservative, client-side)

1. Call the public search at the default threshold and abort if the response threshold is not 0.68.
2. Only when the response has no match, extract identifier-like anchor tokens from the query itself (tokens containing a digit, `_`, `.`, `-`, or internal camelCase).
3. If an anchor exists, repeat the same query once with `threshold=0.55`. Accept the top result only if its `title` or `summary` contains at least one anchor token. Otherwise abstain.
4. No query-specific keywords, expected IDs or answer mappings are hardcoded; the gate depends only on the query text and the returned result.

Negative controls were also retried where an anchor existed (10 of 20). Those retries scored below the fallback threshold, so they do not establish how well the lexical check rejects plausible near misses. This keeps the global threshold at 0.68 and limits exposure only to retries that clear a strict client-side check.

### Files

- `queries.json` — frozen 100-query set (id, pair, lang, kind, query, expected UUID or null).
- `run.py` — benchmark and fallback implementation.
- `results.json` — frozen per-query primary/fallback evidence and outcomes.
- `metrics.json` — before/after aggregates, hashes and accepted fallback IDs.

### Limits

These are small synthetic regression checks, not independent user traffic. German recall is lower than English, and the remaining 8 misses are German-only; this run does not show whether more German paraphrases or bilingual guide text would close them. Adding 34 guides changes coverage: re-run the same frozen set and version the results rather than editing queries after scoring.
