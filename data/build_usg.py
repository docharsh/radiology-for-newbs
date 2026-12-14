"""Pack the ultrasound cases: build_usg.py [case ids]. Text in usg_cases.py; pictures are read straight from the study zips in raw/usg.
Grey pictures are stored with the brightest echo at 1000. Colour (Doppler) pictures are stored as palette numbers with their palette.
Pins are given in pixels of the original picture and turned into mm here."""
import glob, gzip, io, json, os, re, sys, zipfile
import numpy as np, pydicom
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from usg_cases import CASES
import usg_more  # noqa: F401  (adds the other regions to CASES)
import xray_cases  # noqa: F401  (adds the radiographs to CASES)
import more_cases  # noqa: F401  (more pathology from Wikimedia Commons)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW = ROOT + '/data/raw/usg'
G = {'F': 'Findings', 'O': 'Organs', 'V': 'Vessels', 'B': 'Bones', 'M': 'Muscles'}
BLANK = {'L': '', 'R': '', 'A': '', 'P': '', 'S': '', 'I': ''}

def pack(f, a):
    with open(f, 'wb') as h: h.write(gzip.compress(np.ascontiguousarray(a).tobytes(), 6, mtime=0))
    return os.path.getsize(f)

_zips = {}
def dicom(study, tag):
    """One picture of a study: study is the patient code (A10173), tag the series and instance (1-6400)."""
    if study not in _zips: _zips[study] = zipfile.ZipFile(glob.glob(f'{RAW}/*/zips/{study}_*.zip')[0])
    z = _zips[study]; n = [x for x in z.namelist() if re.search(rf'/{study}-{tag}-[^/]+\.dcm$', x)]; assert len(n) == 1, (study, tag, n)
    return pydicom.dcmread(io.BytesIO(z.read(n[0])))

def picture(s, frames=None):
    """Frames as (n, h, w, 3) uint8, the pixel size in mm, and the time of each frame in ms (None for a still)."""
    a = s.pixel_array; nf = int(s.get('NumberOfFrames', 1))
    if nf == 1: a = a[None]
    if s.PhotometricInterpretation.startswith('YBR'):
        from pydicom.pixels import convert_color_space; a = convert_color_space(a, s.PhotometricInterpretation, 'RGB')
    if a.ndim == 3: a = np.stack([a] * 3, -1)
    if frames: a = a[frames[0]:frames[1]]
    reg = [r for r in s.get('SequenceOfUltrasoundRegions', []) if r.get('PhysicalUnitsXDirection') == 3]
    mm = float(reg[0].PhysicalDeltaX) * 10 if reg else 0.2
    ft = float(s.get('FrameTime', 0) or 0) or (1000 / float(s.get('CineRate', 0) or s.get('RecommendedDisplayFrameRate', 0) or 25))
    return a.astype(np.uint8), mm, ([round(i * ft) for i in range(len(a))] if len(a) > 1 else None)

def colour(a):
    d = np.abs(a[..., 0].astype(int) - a[..., 1]) + np.abs(a[..., 1].astype(int) - a[..., 2])
    return (d > 40).mean() > 0.002

def crop_box(a):
    """Rows and columns that hold anything brighter than near-black, over all frames, with a small margin."""
    m = a.max(axis=(0, 3)) > 12; r = np.where(m.any(1))[0]; c = np.where(m.any(0))[0]
    return max(0, r[0] - 4), min(a.shape[1], r[-1] + 5), max(0, c[0] - 4), min(a.shape[2], c[-1] + 5)

def build(c):
    c = json.loads(json.dumps(c)); out = f"{ROOT}/public/cases/{c['id']}"; os.makedirs(out, exist_ok=True)
    for f in glob.glob(out + '/*.bin'): os.remove(f)
    c.update(modality=c.get('modality', 'usg'), flat=True); S = {}
    for v in c['series']:
        study, tag = v.pop('src')
        if study == 'npz':      # a picture prepared from another source by prep_usg.py: frames (n, h, w, 3) uint8, mm per pixel, ms per frame
            z = np.load(f'{RAW}/prep/{tag}.npz'); a, mm = z['a'], float(z['mm']); ms = [int(x) for x in z['ms']] if len(z['ms']) else None
            fr = v.pop('frames', None)
            if fr: a = a[fr[0]:fr[1]]; ms = ms and ms[fr[0]:fr[1]]
            if 'pre' in z: v['_pre'] = [float(x) for x in z['pre']]   # pins are in pixels of the source picture: x0, y0 of the crop, and the scale
        else: a, mm, ms = picture(dicom(study, tag), v.pop('frames', None))
        r0, r1, c0, c1 = crop_box(a); a = a[:, r0:r1, c0:c1]; v['_off'] = (c0, r0); v['_mm'] = mm
        if colour(a):
            P = Image.fromarray(a[0]).quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            pal = np.array(P.getpalette()[:768]).reshape(-1, 3)[:255]
            order = np.argsort(pal @ [0.299, 0.587, 0.114] + (np.ptp(pal, 1) > 40) * 1000)     # greys first in order of brightness, then colours
            rank = np.empty(len(order), int); rank[order] = np.arange(len(order))
            idx = np.stack([np.array(Image.fromarray(f).quantize(palette=P, dither=Image.Dither.NONE)) for f in a])
            data = rank[idx].astype(np.int16); v['palette'] = pal[order].ravel().astype(int).tolist()
        else:
            data = np.rint(a[..., 0].astype(np.float32) * (1000 / 255)).astype(np.int16)
        n = len(data); v.update(file=v['id'] + '.bin', bytes=pack(f"{out}/{v['id']}.bin", data), dims=[data.shape[2], data.shape[1], n], spacing=[mm, mm, 1.0], origin=[0.0, 0.0, 0.0], group=v['id'], ends=BLANK, plane='axial')
        if ms: v['ms'] = ms
        if study == 'npz' and 'lab' in z:   # outlines drawn by the dataset's authors, cut and cropped like the picture
            lab = z['lab'][fr[0]:fr[1]] if fr else z['lab']; lab = np.ascontiguousarray(lab[:, r0:r1, c0:c1])
            assert lab.shape == data.shape, (lab.shape, data.shape)
            v['labels'] = {'file': v['id'] + '-lab.bin', 'bytes': pack(f"{out}/{v['id']}-lab.bin", lab), 'names': json.loads(str(z['labnames'])), 'by': 'the dataset authors'}
        S[v['id']] = v
    c['pins'] = []
    for l in c['levels']:
        v = S[l['series']]; l['z'] = float(min(l.pop('frame', 0), v['dims'][2] - 1)); l['plane'] = 'axial'; l['focus'] = []
        for t in filter(None, (t.strip() for t in l.pop('mark', '').split(';'))):
            g, name, x, y = re.fullmatch(r'(\w):(.+?) (-?[\d.]+),(-?[\d.]+)', t).groups()
            if '_pre' in v: x0, y0, s = v['_pre']; x, y = (float(x) - x0) * s, (float(y) - y0) * s
            p = [round((float(x) - v['_off'][0]) * v['_mm'], 2), round((float(y) - v['_off'][1]) * v['_mm'], 2), l['z']]
            assert 0 <= p[0] <= v['dims'][0] * v['_mm'] and 0 <= p[1] <= v['dims'][1] * v['_mm'], (c['id'], l['name'], name)
            if not any(q['name'] == name and q['in'] == v['group'] for q in c['pins']): c['pins'].append({'name': name, 'group': G[g], 'p': p, 'in': v['group']})
            l['focus'].append(name)
    for v in S.values(): v.pop('_off'); v.pop('_mm'); v.pop('_pre', None)
    for k in ('dims', 'spacing', 'origin'): c[k] = c['series'][0][k]
    json.dump(c, open(out + '/case.json', 'w', encoding='utf8'), ensure_ascii=False)
    print(c['id'], len(c['series']), 'views', len(c['levels']), 'levels', len(c['pins']), 'pins', round(sum(v['bytes'] for v in c['series']) / 1e6, 1), 'MB', flush=True)

if __name__ == '__main__':
    for c in CASES:
        if len(sys.argv) < 2 or c['id'] in sys.argv[1:]: build(c)
    order, idx = 'brain headneck spine thorax abdomen upper lower'.split(), []
    for f in glob.glob(ROOT + '/public/cases/*/case.json'): c = json.load(open(f, encoding='utf8')); idx.append({k: c[k] for k in ('id', 'modality', 'region', 'title', 'summary', 'kind', 'finding') if k in c})
    idx.sort(key=lambda c: (order.index(c['region']), c.get('kind') == 'pathology', c['id'])); json.dump(idx, open(ROOT + '/public/cases/index.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
