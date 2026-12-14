"""Pack the MRI cases for the viewer: build_mri.py [case ids]. Teaching text comes from mri_cases.py. Writes public/cases/<id>/."""
import gzip, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # lets this run with python -I
from mri_ready import *
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = {'O': 'Organs', 'V': 'Vessels', 'B': 'Bones', 'M': 'Muscles'}; AX = {'sagittal': 0, 'coronal': 1, 'axial': 2}
# Outline names as they come from PelvicAtlas, and the wording used here.
FIX = {'sigmoid_rectum': 'Sigmoid colon and rectum', 'lumbar_vertebra_l5': 'L5 vertebra', 'ilioanal_fossa': 'ischioanal fossa', 'iliac_artery_common_external': 'iliac artery', 'iliac_vein_common_external': 'iliac vein', 'iliac_artery_internal': 'internal iliac artery', 'iliac_vein_internal': 'internal iliac vein', 'hip': 'hip bone',
       'gluteal_posterior': 'superior gluteal artery', 'gluteal_superior': 'superior gluteal artery', 'gluteal_inferior': 'inferior gluteal artery', 'ombilical_obliterated': 'umbilical artery remnant', 'vesical_superior': 'superior vesical artery', 'uterine': 'uterine artery', 'vaginal': 'vaginal artery', 'obturator': 'obturator artery', 'obturateur': 'obturator artery', 'pudendal_internal': 'internal pudendal artery', 'iliolumbar': 'iliolumbar artery', 'sacral_lateral': 'lateral sacral artery',
       'anterior_trunk_internal_iliac': 'internal iliac artery, anterior trunk', 'posterior_trunk_internal_iliac': 'internal iliac artery, posterior trunk', 'anterior tronk internal iliac': 'internal iliac artery, anterior trunk', 'ombilical obliterated artery': 'umbilical artery remnant', 'superior vesical': 'superior vesical artery', 'obturated artery': 'obturator artery', 'inferior gluteal': 'inferior gluteal artery', 'superior gluteal': 'superior gluteal artery', 'leteral sacral artery': 'lateral sacral artery',
       'coccygeus & sacrospinous': 'coccygeus and sacrospinous ligament', 'superficial_transverse_perineal': 'Superficial transverse perineal muscles', 'sacral_nerve_root_S1': 'S1 nerve root', 'sacral_nerve_root_S2': 'S2 nerve root', 'sacral_nerve_root_S3': 'S3 nerve root'}


def nice(raw):
    t, side = raw.strip(), ''
    if m := re.match(r'(.+)_(left|right)$', t): t, side = m[1], m[2]
    elif m := re.match(r'(left|right) (.+)$', t): side, t = m[1], m[2].strip()
    t = FIX.get(t, t.replace('_', ' ')); n = f'{side.capitalize()} {t}' if side else t[0].upper() + t[1:]; low = n.lower()
    g = 'V' if re.search('arter|vein', low) else 'M' if re.search('iliopsoas|obturator (in|ex)ternus|piriformis|gluteus|levator|coccygeus|cavernosus|perineal', low) else 'B' if re.search('bone|femur|sacrum|coccyx|vertebra', low) else 'O'
    return n, G[g]


def labels_pelvis(case, shape, sp, o):
    d, seg = 'female' if case == 'pelvis-f' else 'male', []
    for f in sorted(glob.glob(f'{RAW}/pelvis/{d}/Data/*egmentation.seg.nrrd') + glob.glob(f'{RAW}/pelvis/{d}/Data/internal*.seg.nrrd')):
        im = sitk.ReadImage(f); a = sitk.GetArrayFromImage(im); a = a if a.ndim == 4 else a[..., None]; s0, o0 = im.GetSpacing(), im.GetOrigin()
        ix = [np.clip(np.round((o[i] + np.arange(shape[2 - i]) * sp[i] - o0[i]) / s0[i]).astype(int), 0, a.shape[2 - i] - 1) for i in range(3)]
        for q in {int(re.match(r'Segment(\d+)_', k)[1]) for k in im.GetMetaDataKeys() if re.match(r'Segment\d+_Name$', k)}:
            g = lambda t: im.GetMetaData(f'Segment{q}_{t}')
            seg.append((nice(g('Name')), a[..., int(g('Layer'))][np.ix_(ix[2], ix[1], ix[0])] == int(g('LabelValue'))))
    out, names, ids = np.zeros(shape, np.uint8), [], {}
    for (n, g), m in sorted(seg, key=lambda t: -t[1].sum()):     # large regions first, so the rectum shows inside the mesorectum
        if n not in ids: ids[n] = len(ids) + 1; names.append({'id': ids[n], 'name': n, 'group': g})
        out[m] = ids[n]
    return out, names


def labels_abdomen(folder, sid, shape, sp, o):
    im = image(SERIES['abdomen'][sid]); m = np.stack([np.array(Image.open(f)) for f in sorted(glob.glob(f'{RAW}/abdomen/MR/1/{folder}/Ground/*.png'))]); i = [round((o[k] - im.GetOrigin()[k]) / sp[k]) for k in range(2)]
    assert m.shape[0] == shape[0]; m = m[:, i[1]:i[1] + shape[1], i[0]:i[0] + shape[2]]; out = np.zeros(shape, np.uint8); N = {63: 'Liver', 126: 'Right kidney', 189: 'Left kidney', 252: 'Spleen'}
    for k, v in enumerate(N): out[m == v] = k + 1
    return out, [{'id': k + 1, 'name': n, 'group': 'Organs'} for k, n in enumerate(N.values())]


def labels_neck(shape):
    a, *_ = volume('neck/*/*jugular_carotid_label.nii.gz', False); assert a.shape == shape
    N = [('Thyroid gland', 'Organs'), ('Left carotid artery', 'Vessels'), ('Left internal jugular vein', 'Vessels'), ('Right carotid artery', 'Vessels'), ('Right internal jugular vein', 'Vessels')]
    return a.astype(np.uint8), [{'id': i + 1, 'name': n, 'group': g} for i, (n, g) in enumerate(N)]


def pack(f, a):
    with open(f, 'wb') as h: h.write(gzip.compress(a.tobytes(), 6, mtime=0))
    return os.path.getsize(f)


def build(c):
    c = json.loads(json.dumps(c)); src = c.pop('src'); out = f"{ROOT}/public/cases/{c['id']}"; os.makedirs(out, exist_ok=True); c['modality'] = 'mri'; by, S, made = c.pop('labels_by', ''), {}, {}
    for s in c['series']:
        a, sp, o, x = ready(src, s['id']); a = np.ascontiguousarray(a); L = None
        s.update(file=s['id'] + '.bin', bytes=pack(f"{out}/{s['id']}.bin", a), dims=list(a.shape[::-1]), spacing=sp, origin=o, **x); S[s['id']] = s
        if src == 'abdomen': key = 'T2SPIR' if s['id'] == 't2' else 'T1DUAL'; L = made.get(key) or labels_abdomen(key, s['id'], a.shape, sp, o)
        if src == 'neck': key = 'neck'; L = labels_neck(a.shape)
        if src.startswith('pelvis'): key = 'pelvis'; L = labels_pelvis(src, a.shape, sp, o)
        if L:
            f = f'labels-{key.lower()}.bin'; made[key] = L; have = set(np.unique(L[0]))
            s['labels'] = {'file': f, 'bytes': pack(f'{out}/{f}', L[0]), 'by': by, 'names': [n for n in L[1] if n['id'] in have]}
    for k in ('dims', 'spacing', 'origin'): c[k] = c['series'][0][k]
    c['pins'], photos = [], []
    for l in c['levels']:
        a = AX[l['plane']]; s = S[l['series']]; n = round((l['z'] - s['origin'][a]) / s['spacing'][a]); assert 0 <= n < s['dims'][a], l['name']
        l['z'] = round(s['origin'][a] + n * s['spacing'][a], 2)     # the centre of a real slice
        for t in filter(None, (t.strip() for t in l.pop('mark').split(';'))):
            g, name, u, v = re.fullmatch(r'(\w):(.+) (-?[\d.]+),(-?[\d.]+)', t).groups(); p = [0, 0, 0]; p[a] = l['z']; p[1 if a == 0 else 0] = float(u); p[1 if a == 2 else 2] = float(v)
            for q in range(3): assert s['origin'][q] <= p[q] <= s['origin'][q] + s['dims'][q] * s['spacing'][q], (l['name'], name)
            c['pins'].append({'name': name, 'group': G[g], 'p': p, **({'in': s['group']} if 'group' in s else {})}); l['focus'].append(name)
        known = {p['name'] for p in c['pins']} | {n['name'] for q in c['series'] for n in q.get('labels', {}).get('names', [])}; assert set(l['focus']) <= known, (l['name'], set(l['focus']) - known)
        ph = l.pop('photo', None)
        if ph: e = json.load(open(f'{ROOT}/public/cases/{ph[0]}/photos.json', encoding='utf8'))[ph[1]]; photos.append({**e, 'file': f"../{ph[0]}/{e['file']}", 'same': False, 'note': ph[2]})
        else: photos.append(None)
    if any(photos): json.dump(photos, open(out + '/photos.json', 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(c, open(out + '/case.json', 'w', encoding='utf8'), ensure_ascii=False)
    print(c['id'], len(c['levels']), 'levels', len(c['pins']), 'pins', sum(map(bool, photos)), 'photos', {s['id']: round(s['bytes'] / 1e6, 1) for s in c['series']}, [len(s['labels']['names']) for s in c['series'] if 'labels' in s], flush=True)


if __name__ == '__main__':
    from mri_cases import CASES
    for c in CASES:
        if len(sys.argv) < 2 or c['id'] in sys.argv[1:]: build(c)
    order, idx = 'brain headneck spine thorax abdomen upper lower'.split(), []
    for f in glob.glob(ROOT + '/public/cases/*/case.json'): c = json.load(open(f, encoding='utf8')); idx.append({k: c[k] for k in ('id', 'modality', 'region', 'title', 'summary', 'kind', 'finding') if k in c})
    idx.sort(key=lambda c: (order.index(c['region']), c.get('kind') == 'pathology', c['id'])); json.dump(idx, open(ROOT + '/public/cases/index.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
