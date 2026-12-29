import json,subprocess,time
from pathlib import Path
from urllib.parse import urlencode
root=Path(__file__).resolve().parent
cases=json.loads((root/'queries.json').read_text())+json.loads((root/'near.json').read_text())
assert len(cases)==110
out=[]
for case in cases:
 q=case['query'];url='https://solvedlist.com/solutions/search?'+urlencode({'q':q})
 d=json.loads(subprocess.check_output(['curl','-q','-fsS','--max-time','20','--retry','4','-A','SolvedList-Growth-Check','-H','Accept: application/json',url]))
 ids=[x['id'] for x in d['results'] or []];assert d['query']==q and d['matched']==bool(ids) and d['threshold']==.68
 out.append(dict(id=case['id'],expected=case['expected'],top=ids[0] if ids else None,lexical=d.get('lexical_fallback',False),threshold=d['threshold']))
 time.sleep(2.05)
print(json.dumps(out,indent=2))
