"""Run from any directory with Python 3 and curl. Network or format failures abort."""
import json, subprocess, time
from pathlib import Path
from urllib.parse import urlencode


def score(expected, matched, ids):
    if expected is None:
        return 'false_positive' if matched else 'abstained'
    if not matched:
        return 'miss'
    if ids[0] == expected:
        return 'first'
    return 'lower' if expected in ids else 'wrong'


def main():
    cases = json.loads(Path(__file__).with_name('cases.json').read_text())
    results = []
    for case in cases:
        url = 'https://solvedlist.com/solutions/search?' + urlencode({'q': case['query']})
        data = json.loads(subprocess.check_output([
            'curl', '-q', '-fsS', '--max-time', '20', '-A', 'SolvedList-Growth-Check',
            '-H', 'Accept: application/json', url]))
        ids = [row['id'] for row in data['results'] or []]
        if data['query'] != case['query'] or data['matched'] is not bool(ids):
            raise ValueError('Unexpected response; do not score this run')
        results.append(dict(outcome=score(case['expected'], data['matched'], ids),
                            threshold=data['threshold'], ids=ids, query=case['query']))
        time.sleep(0.6)
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
