"""Collect the credits of every case into public/cases/credits.json for the Credits and licences page: python -I write_credits.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = ROOT + '/public/cases'
out = []
for e in json.load(open(C + '/index.json', encoding='utf8')):
    c = json.load(open(f"{C}/{e['id']}/case.json", encoding='utf8'))
    for k in c.get('credits', []):
        out.append({'id': e['id'], 'title': e['title'], 'modality': e['modality'], **{x: k.get(x, '') for x in ('what', 'text', 'licence', 'url')}})
json.dump(out, open(C + '/credits.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(out), 'credits;', sorted({k['licence'] for k in out}))
