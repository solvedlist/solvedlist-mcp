"""Public 100-question paired DE/EN search check. Python 3 + curl, network/format errors abort.

Primary call: GET /solutions/search at the server default threshold (must be 0.68).
Conservative client-side fallback on a miss only: retry the SAME query at threshold 0.55
and accept the first result only if its title or summary contains a technical anchor
token taken from the query (identifier-like: digit, underscore, dot/hyphen or camelCase).
The fallback never changes the server's default threshold and never knows the expected IDs.
"""
import json, re, subprocess, time
from pathlib import Path
from urllib.parse import urlencode

UA = 'SolvedList-Growth-Check'
PRIMARY_THRESHOLD = 0.68
FALLBACK_THRESHOLD = 0.55
ANCHOR = re.compile(r'[A-Za-z][A-Za-z0-9_.-]{2,}')
STOP = {'not','the','and','for','with','from','that','after','when','why','how','does','can'}


def anchors(query):
    out = []
    for tok in ANCHOR.findall(query):
        if tok.lower() in STOP or len(tok) < 3:
            continue
        technical = (any(c.isdigit() for c in tok) or '_' in tok or '.' in tok or '-' in tok
                     or any(a.islower() and b.isupper() for a, b in zip(tok, tok[1:])))
        if technical:
            out.append(tok.lower())
    return out


def search(query, threshold=None):
    params = {'q': query}
    if threshold is not None:
        params['threshold'] = threshold
    url = 'https://solvedlist.com/solutions/search?' + urlencode(params)
    for attempt in range(5):
        p = subprocess.run(['curl', '-q', '-fsS', '--max-time', '25', '-A', UA,
                            '-H', 'Accept: application/json', url], capture_output=True, text=True)
        if p.returncode == 0:
            data = json.loads(p.stdout)
            if data['query'] != query or data['matched'] is not bool(data['results'] or []):
                raise ValueError('Unexpected response; do not score this run')
            return data
        if '429' in p.stderr or '503' in p.stderr or '502' in p.stderr:
            time.sleep(8 * (attempt + 1))
            continue
        raise RuntimeError(p.stderr.strip() or 'curl failed')
    raise RuntimeError('retry limit reached')


def score(expected, outcome_ids, accepted):
    if expected is None:
        return 'false_positive' if accepted else 'abstained'
    if not accepted:
        return 'miss'
    if outcome_ids[0] == expected:
        return 'first'
    return 'lower' if expected in outcome_ids else 'wrong'


def main():
    cases = json.loads(Path(__file__).with_name('queries.json').read_text())
    results = []
    for case in cases:
        d = search(case['query'])
        if d['threshold'] != PRIMARY_THRESHOLD:
            raise ValueError('Server default threshold changed; do not score this run')
        ids = [r['id'] for r in d.get('results') or []]
        row = dict(id=case['id'], pair=case['pair'], lang=case['lang'], kind=case['kind'],
                   query=case['query'], expected=case['expected'],
                   primary=dict(matched=d['matched'], best_similarity=d.get('best_similarity'), ids=ids),
                   fallback=None)
        accepted = bool(ids)
        used_ids = ids
        if not accepted:
            keys = anchors(case['query'])
            if keys:
                f = search(case['query'], FALLBACK_THRESHOLD)
                fids = [r['id'] for r in f.get('results') or []]
                top = (f.get('results') or [None])[0]
                text = ((top['title'] + ' ' + top['summary']).lower()) if top else ''
                gate = bool(fids) and any(k in text for k in keys)
                row['fallback'] = dict(threshold=FALLBACK_THRESHOLD, matched=f['matched'],
                                       best_similarity=f.get('best_similarity'), ids=fids,
                                       anchors=keys, accepted=gate)
                if gate:
                    accepted, used_ids = True, fids
                time.sleep(2.1)
        row['accepted_ids'] = used_ids if accepted else []
        row['outcome'] = score(case['expected'], used_ids, accepted)
        row['used_fallback'] = row['fallback'] is not None and row['fallback']['accepted']
        results.append(row)
        time.sleep(2.1)
    print(json.dumps(results, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
