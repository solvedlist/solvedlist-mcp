# Public search check · v1

Run `python3 benchmark/run.py` from the repository root with Python 3.9+ and curl. This sends 20 public, synthetic queries without credentials to the live search API. It writes JSON to stdout and aborts on transport or format errors. Compare with [baseline.json](baseline.json); keep [cases.json](cases.json) fixed when comparing changes. The default threshold can change: compare only runs at the same setting.

## 2026-12-29 · 116 public guides · default threshold 0.68

| Test | Result |
|---|---:|
| Expected ID first | 13/15 |
| Expected ID lower | 0/15 |
| Wrong match | 0/15 |
| No match despite expected ID | 2/15 |
| No match on out-of-catalog controls | 5/5 |

Misses: the mem0 backend initialization error and SQLite rollback after an executescript constraint violation. The original cases were not edited after scoring. If coverage changes, version the set rather than silently dropping a miss. Negative controls are expected to abstain only while their topics remain absent.

Selection: twelve existing guides sampled at fixed intervals in slug order plus three new guides; synthetic paraphrases (including DeepSeek-assisted drafts) and five unrelated technical questions. The first returned ID must match the preselected ID. A lower rank, wrong answer, or missing result is not a first hit. These are small, curated regression checks, not independent user traffic or evidence that a repair worked.
