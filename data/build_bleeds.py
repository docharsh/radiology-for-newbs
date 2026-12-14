"""Pack the CT brain bleed cases: build_bleeds.py [case ids]. Teaching text is in bleed_cases.py; scans come from bleed_ready.py."""
import gzip, json, os, re, sys, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bleed_cases import CASES, CREDIT_CQ, CREDIT_SEG
from scipy.ndimage import binary_opening, label as cc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = {'F': 'Findings', 'O': 'Organs', 'V': 'Vessels', 'B': 'Bones', 'M': 'Muscles'}

def pack(path, a):
    with open(path, 'wb') as f: f.write(gzip.compress(np.ascontiguousarray(a).tobytes(), 6))
    return os.path.getsize(path)

def build(cid):
    c = dict(CASES[cid]); src = c.pop('src'); out = f'{ROOT}/public/cases/{cid}'; os.makedirs(out, exist_ok=True)
    d = np.load(f'{ROOT}/data/ready/bleeds/{src}.npz'); v = d['v']; m = d['mask']; sp = [float(x) for x in d['spacing']]; o = [float(x) for x in d['origin']]
    st = max(1, int(round(1.2 / sp[2])))          # slices about 1.25 mm apart, each the mean of the thin ones it replaces
    if st > 1:
        n = v.shape[0] // st; v = np.rint(v[:n*st].reshape(n, st, *v.shape[1:]).mean(1, dtype=np.float32)).astype(np.int16)
        if m.size: m = (m[:n*st].reshape(n, st, *m.shape[1:]).mean(1) >= .5).astype(np.uint8)
        o[2] += (st - 1) * sp[2] / 2; sp[2] *= st
    # Box around the head, without the table.
    q = binary_opening(v[:, ::2, ::2] > -300, iterations=2); l, k = cc(q)
    sz = np.bincount(l.ravel()); sz[0] = 0; q = l == sz.argmax()
    zz = np.where(q.any((1, 2)))[0]; yy = np.where(q.any((0, 2)))[0]*2; xx = np.where(q.any((0, 1)))[0]*2; pad = int(8 / sp[0])
    lo = [max(0, xx[0]-pad), max(0, yy[0]-pad), max(0, zz[0]-2)]; hi = [min(v.shape[2], xx[-1]+pad), min(v.shape[1], yy[-1]+pad), min(v.shape[0], zz[-1]+3)]
    cut = lambda a: a[lo[2]:hi[2], lo[1]:hi[1], lo[0]:hi[0]]
    v = np.clip(cut(v), -1024, 3071).astype(np.int16)
    c.update(id=cid, modality='ct', region='brain', kind='pathology', dims=[int(hi[i]-lo[i]) for i in range(3)], spacing=sp,
             origin=[o[i] + lo[i]*sp[i] for i in range(3)])
    c['series'] = [{'id': 'ct', 'name': 'Plain CT', 'preset': 'brain', 'file': 'ct.bin', 'bytes': pack(f'{out}/ct.bin', v)}]
    if m.size and c.get('outline'):
        L = cut(m).astype(np.uint8)
        c['labels'] = {'file': 'labels.bin', 'bytes': pack(f'{out}/labels.bin', L), 'by': 'Bleed outline: Seg-CQ500, drawn by radiologists at Karolinska Institutet.',
                       'names': [{'id': 1, 'name': c['outline'], 'group': 'Findings'}]}
    elif os.path.exists(f'{out}/labels.bin'): os.remove(f'{out}/labels.bin')
    c.pop('outline', None)
    c['pins'] = []
    for lv in c['levels']:
        lv.setdefault('focus', [])
        for t in filter(None, (t.strip() for t in lv.pop('mark', '').split(';'))):
            g, n, x, y = re.fullmatch(r'(\w):(.+) (-?[\d.]+),(-?[\d.]+)', t).groups()
            c['pins'].append({'name': n, 'group': G[g], 'p': [float(x), float(y), lv['z']]}); lv['focus'].append(n)
        assert c['origin'][2] <= lv['z'] <= c['origin'][2] + c['dims'][2]*sp[2], (cid, lv['name'])
    c['credits'] = [CREDIT_CQ(src)] + ([CREDIT_SEG] if 'labels' in c else [])
    c['scan'] = {'Slices': str(c['dims'][2]), 'Slice spacing': f'{sp[2]:g} mm', 'Pixel size': f'{sp[0]:.2f} mm', **c.get('scan', {})}
    json.dump(c, open(f'{out}/case.json', 'w', encoding='utf8'), ensure_ascii=False)
    print(cid, c['dims'], [round(x, 1) for x in c['origin']], 'z to', round(c['origin'][2] + (c['dims'][2]-1)*sp[2], 1), round(c['series'][0]['bytes']/1e6), 'MB', len(c['pins']), 'pins')

for cid in sys.argv[1:] or list(CASES): build(cid)
order = 'brain headneck spine thorax abdomen upper lower'.split(); idx = []
for f in glob.glob(ROOT + '/public/cases/*/case.json'):
    c = json.load(open(f, encoding='utf8')); idx.append({k: c[k] for k in ('id', 'modality', 'region', 'title', 'summary', 'kind', 'finding') if k in c})
idx.sort(key=lambda c: (order.index(c['region']), c.get('kind') == 'pathology', c['id'])); json.dump(idx, open(ROOT + '/public/cases/index.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
