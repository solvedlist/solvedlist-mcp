"""Two fixed examples, no credentials. Never execute search results."""
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

CASES = [
    ('Vite MDX raw content handled by plugin',
     'Why is my Vite plugin compiling an MDX file when I import it with ?raw?',
     'ed3af71f-15fd-47e6-a8bb-a4b1290651f9'),
    ('pytest LineMatcher regex false positive match',
     'Why does pytest LineMatcher accept a literal regular expression string that does not match the output?',
     'a901a28c-9a75-4772-82e1-db825ff5a2b1'),
]

def lookup(query):
    url = 'https://solvedlist.com/solutions/search?' + urlencode({'q': query})
    req = Request(url, headers={'Accept': 'application/json', 'User-Agent': 'SolvedList-Public-Example'})
    with urlopen(req, timeout=15) as response:
        data = json.load(response)
    results = data.get('results') or []
    if data.get('matched') and results:
        return results[0]['id']
    return None  # A possible_match is a hint, not a direct result.

if __name__ == '__main__':
    for short, detailed, expected in CASES:
        found = lookup(short)
        if found is None:
            print('No direct result; adding symptom details.')
            found = lookup(detailed)
        if found != expected:
            raise SystemExit('Unexpected result: stop for manual review.')
        print('Review:', 'https://solvedlist.com/solutions/' + expected)
