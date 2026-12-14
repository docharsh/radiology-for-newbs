"""Pack the MRI pathology cases: build_mri_path.py [case ids]. Text in mri_path_cases.py, scans from mri_path_ready.py. Writes public/cases/<id>/."""
import gzip, json, os, re, sys, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mri_path_ready import ready
from mri_path_cases import CASES
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = {'F': 'Findings', 'O': 'Organs', 'V': 'Vessels', 'B': 'Bones', 'M': 'Muscles'}; AX = {'sagittal': 0, 'coronal': 1, 'axial': 2}

def pack(f, a):
    with open(f, 'wb') as h: h.write(gzip.compress(np.ascontiguousarray(a).tobytes(), 6, mtime=0))
    return os.path.getsize(f)

def on_outline(lab, sp, o, a, n, idx):
    """The point of outline idx on slice n of axis a that lies nearest the middle of that part of it."""
    sl = [slice(None)] * 3; sl[2 - a] = n; m = lab[tuple(sl)] == idx; w = np.argwhere(m)
    assert len(w), f'outline {idx} is not on this slice'
    c = w.mean(0); q = w[np.argmin(((w - c) ** 2).sum(1))]
    ax = [k for k in (0, 1, 2) if k != a]                          # remaining world axes, x before y before z
    return [o[ax[0]] + q[1] * sp[ax[0]], o[ax[1]] + q[0] * sp[ax[1]]]

def build(c):
    c = json.loads(json.dumps(c)); out = f"{ROOT}/public/cases/{c['id']}"; os.makedirs(out, exist_ok=True); c['modality'] = 'mri'
    R = ready(c['id']); by = c.pop('labels_by', ''); S = {}
    for f in glob.glob(out + '/*.bin'): os.remove(f)
    for s in c['series']:
        a, sp, o, x, lab = R[s['id']]
        s.update(file=s['id'] + '.bin', bytes=pack(f"{out}/{s['id']}.bin", a), dims=list(a.shape[::-1]), spacing=sp, origin=o, **{k: v for k, v in x.items() if k in ('ends', 'ms')})
        if lab is not None:
            have = set(np.unique(lab[0]).tolist()); f = f"labels-{s['id']}.bin"
            s['labels'] = {'file': f, 'bytes': pack(f'{out}/{f}', lab[0]), 'by': by, 'names': [q for q in lab[1] if q['id'] in have]}
        S[s['id']] = s
    for k in ('dims', 'spacing', 'origin'): c[k] = c['series'][0][k]
    c['pins'] = []
    for l in c['levels']:
        a = AX[l['plane']]; s = S[l['series']]; n = round((l['z'] - s['origin'][a]) / s['spacing'][a]); assert 0 <= n < s['dims'][a], (c['id'], l['name'])
        l['z'] = round(s['origin'][a] + n * s['spacing'][a], 2)
        for t in filter(None, (t.strip() for t in l.pop('mark').split(';'))):
            g, name, rest = re.fullmatch(r'(\w):(.+?) (@\d+|-?[\d.]+,-?[\d.]+)', t).groups()
            if rest[0] == '@':
                arr, sp, o, x, lab = R[l['series']]; u, v = on_outline(lab[0], sp, o, a, n, int(rest[1:]))
            else: u, v = map(float, rest.split(','))
            p = [0, 0, 0]; p[a] = l['z']; p[1 if a == 0 else 0] = round(u, 1); p[1 if a == 2 else 2] = round(v, 1)
            for q in range(3): assert s['origin'][q] - 1 <= p[q] <= s['origin'][q] + s['dims'][q] * s['spacing'][q], (c['id'], l['name'], name)
            c['pins'].append({'name': name, 'group': G[g], 'p': p, **({'in': s['group']} if 'group' in s else {})}); l['focus'].append(name)
    json.dump(c, open(out + '/case.json', 'w', encoding='utf8'), ensure_ascii=False)
    print(c['id'], len(c['levels']), 'levels', len(c['pins']), 'pins', {s['id']: round(s['bytes'] / 1e6, 1) for s in c['series']}, flush=True)

if __name__ == '__main__':
    for c in CASES:
        if len(sys.argv) < 2 or c['id'] in sys.argv[1:]: build(c)
    order, idx = 'brain headneck spine thorax abdomen upper lower'.split(), []
    for f in glob.glob(ROOT + '/public/cases/*/case.json'): c = json.load(open(f, encoding='utf8')); idx.append({k: c[k] for k in ('id', 'modality', 'region', 'title', 'summary', 'kind', 'finding') if k in c})
    idx.sort(key=lambda c: (order.index(c['region']), c.get('kind') == 'pathology', c['id'])); json.dump(idx, open(ROOT + '/public/cases/index.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
