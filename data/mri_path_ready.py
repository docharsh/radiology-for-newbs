"""Prepare the MRI pathology series once: LPS volumes on a 0 to 1000 brightness scale, trimmed to the body, with outlines.
Kept in data/ready/mri_path/<case>/. Run: mri_path_ready.py [case ...]"""
import glob, json, os, sys, zipfile, re
import numpy as np, SimpleITK as sitk, pydicom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mri_path_io import RAW, img, seg, rt, onto
OUT = os.path.join(os.path.dirname(RAW), 'ready', 'mri_path')
F, O = 'Findings', 'Organs'

def norm(a, top=99.5):
    a = a.astype(np.float32); a -= min(0, a.min()); v = a[a > a.max() * .02]
    t = np.percentile(v, top) if v.size else 1; return np.clip(np.rint(a / t * 1000), 0, 1600).astype(np.int16)

def arr(im, scale=True):
    a = sitk.GetArrayFromImage(im); return (norm(a) if scale else a), [float(x) for x in im.GetSpacing()], [float(x) for x in im.GetOrigin()]

def box(a, pad_mm, sp, thr=.06):
    """Bounds (z,y,x slices) of everything brighter than thr of the top, plus a margin."""
    q = a > np.percentile(a, 99.5) * thr; idx = [np.where(q.any(tuple(j for j in range(3) if j != i)))[0] for i in range(3)]
    p = [int(round(pad_mm / s)) for s in sp[::-1]]
    return [slice(max(0, idx[i][0] - p[i]), min(a.shape[i], idx[i][-1] + p[i] + 1)) for i in range(3)]

def cut(S, L, ref, pad=6):
    """Trim every series to the body seen on series ref (same grid series are trimmed alike)."""
    a, sp, o, x = S[ref]; b = box(a, pad, sp); lo = [o[i] + b[2 - i].start * sp[i] for i in range(3)]; hi = [o[i] + (b[2 - i].stop - 1) * sp[i] for i in range(3)]
    for k, (a, sp, o, x) in list(S.items()):
        s = [slice(max(0, int(np.floor((lo[i] - o[i]) / sp[i] + 1e-3)) - (2 if i == 2 and sp[i] > 2.5 else 0)), min(a.shape[2 - i], int(np.ceil((hi[i] - o[i]) / sp[i] - 1e-3)) + 1)) for i in range(3)]
        if a.shape[0] < 40 or sp[2] > 2.5: s[2] = slice(0, a.shape[0])     # thick-slice series keep every slice
        S[k] = (np.ascontiguousarray(a[s[2], s[1], s[0]]), sp, [o[i] + s[i].start * sp[i] for i in range(3)], x)
        if k in L: L[k] = (np.ascontiguousarray(L[k][0][s[2], s[1], s[0]]), L[k][1])

def shrink(im, mm):
    """Resample in-plane to mm pixels (slices kept), with a light blur first."""
    s = im.GetSpacing(); n = [int(im.GetSize()[0] * s[0] / mm), int(im.GetSize()[1] * s[1] / mm), im.GetSize()[2]]
    g = sitk.DiscreteGaussian(sitk.Cast(im, sitk.sitkFloat32), [(mm / s[0]) ** 2 * .1, (mm / s[1]) ** 2 * .1, 0.])
    return sitk.Resample(g, n, sitk.Transform(), sitk.sitkLinear, im.GetOrigin(), [mm, mm, s[2]], im.GetDirection(), 0.)

def names(d): return [{'id': i, 'name': n, 'group': g} for i, (n, g) in d.items()]

def series_dirs(d):
    out = {}
    for x in glob.glob(d + '/*'):
        s = pydicom.dcmread(glob.glob(x + '/*')[0], stop_before_pixels=True); out[x] = s
    return out

# ---------- one function per case ----------
def gbm():
    d = RAW + '/idc/UPENN-GBM-00019'; D = series_dirs(d); S, L = {}, {}
    N = {1: ('Necrotic core', F), 2: ('Oedema', F), 3: ('Enhancing tumour', F)}
    for sid, key in [('t1c', 'stealth-post'), ('flair', 'Flair'), ('t2', 'T2 SAG'), ('t1', 't1 axial:')]:
        x = next(k for k, s in D.items() if s.Modality == 'MR' and key in s.SeriesDescription); im = img(x); S[sid] = (*arr(im), {})
        sg = next(k for k, s in D.items() if s.Modality == 'SEG' and s.ReferencedSeriesSequence[0].SeriesInstanceUID == D[x].SeriesInstanceUID)
        L[sid] = (seg(sg, im), names(N))
    cut(S, L, 't1c'); return S, L

def infarct():
    d = RAW + '/isles/ISLES-2022/sub-strokecase0081/ses-0001'; S, L = {}, {}
    dwi = img(d + '/dwi/sub-strokecase0081_ses-0001_dwi.nii.gz'); m = sitk.GetArrayFromImage(onto(img(RAW + '/isles/ISLES-2022/derivatives/sub-strokecase0081/ses-0001/sub-strokecase0081_ses-0001_msk.nii.gz'), dwi)).astype(np.uint8)
    S['dwi'] = (*arr(dwi), {}); L['dwi'] = (m, names({1: ('Acute infarct', F)}))
    adc = img(d + '/dwi/sub-strokecase0081_ses-0001_adc.nii.gz'); S['adc'] = (*arr(adc), {}); L['adc'] = (sitk.GetArrayFromImage(onto(_like(m, dwi), adc)).astype(np.uint8), names({1: ('Acute infarct', F)}))
    fl = shrink(img(d + '/anat/sub-strokecase0081_ses-0001_FLAIR.nii.gz'), .7); S['flair'] = (*arr(fl), {}); L['flair'] = (sitk.GetArrayFromImage(onto(_like(m, dwi), fl)).astype(np.uint8), names({1: ('Acute infarct', F)}))
    cut(S, L, 'dwi'); return S, L

def _like(m, ref):
    i = sitk.GetImageFromArray(m.astype(np.uint8)); i.CopyInformation(ref); return i

def ms():
    d = RAW + '/ms/x/Patient-40'; S, L = {}, {}
    sp = [0.45, 0.45, 5.0]
    def rd(f):
        a = sitk.GetArrayFromImage(sitk.ReadImage(f)); a = np.transpose(a, (0, 2, 1))   # rows were front to back across the picture; turn so the face is up
        return a
    for sid, f, lf in [('flair', '40-Flair.nii', '40-LesionSeg-Flair.nii'), ('t2', '40-T2.nii', '40-LesionSeg-T2.nii'), ('t1', '40-T1.nii', '40-LesionSeg-T1.nii')]:
        a = rd(f'{d}/{f}'); o = [-a.shape[2] * sp[0] / 2, -a.shape[1] * sp[1] / 2, 0.]; S[sid] = (norm(a), sp, o, {})
        m = rd(f'{d}/{lf}'); L[sid] = ((m > 0).astype(np.uint8), names({1: ('MS plaque', F)}))
    cut(S, L, 'flair'); return S, L

def schwannoma():
    d = RAW + '/tcia_mr/Vestibular-Schwannoma-SEG/VS-SEG-001'; S, L = {}, {}
    for sid, key in [('t1c', 'MR_t1'), ('t2', 'MR_t2')]:
        im = img(glob.glob(f'{d}/{key}*')[0])
        if sid == 't1c': im = shrink(im, .6)
        S[sid] = (*arr(im), {})
        rs = [r for r in glob.glob(d + '/RTSTRUCT*') if pydicom.dcmread(glob.glob(r + '/*')[0], stop_before_pixels=True).ReferencedFrameOfReferenceSequence[0].RTReferencedStudySequence[0].RTReferencedSeriesSequence[0].SeriesInstanceUID == pydicom.dcmread(glob.glob(glob.glob(f'{d}/{key}*')[0] + '/*')[0], stop_before_pixels=True).SeriesInstanceUID]
        L[sid] = (rt((rs or glob.glob(d + '/RTSTRUCT*'))[0], im, {'^TV$': 1, 'cochlea': 2}), names({1: ('Vestibular schwannoma', F), 2: ('Cochlea', O)}))
    cut(S, L, 't1c'); return S, L

def oropharynx():
    d = RAW + '/hnts/HNTSMRG24_train/99/preRT'; im = img(d + '/99_preRT_T2.nii.gz'); m = sitk.GetArrayFromImage(onto(img(d + '/99_preRT_mask.nii.gz'), im)).astype(np.uint8)
    S = {'t2': (*arr(im), {})}; L = {'t2': (m, names({1: ('Primary tumour', F), 2: ('Nodal metastasis', F)}))}; cut(S, L, 't2'); return S, L

def disc():
    S = {}
    for sid in ('t2', 't1'):
        im = sitk.DICOMOrient(sitk.ReadImage(RAW + f'/spider/images/4_{sid}.mha'), 'LPS'); S[sid] = (*arr(im), {})
    return S, {}

def heart(p, zs):
    d = RAW + f'/acdc/patient{p}'; cfg = dict(l.split(': ') for l in open(d + '/Info.cfg').read().split('\n') if ': ' in l)
    im = sitk.ReadImage(f'{d}/patient{p}_4d.nii.gz'); a = sitk.GetArrayFromImage(im); sp = im.GetSpacing(); a = norm(a)
    n = a.shape[1]; S = {}; nf = int(cfg['NbFrame'])
    for sid, z in zip(('base', 'mid', 'apex'), zs):     # the right ventricle lies to the left of the picture, as in the usual short axis display
        f = np.ascontiguousarray(a[:, z]); S[sid] = (f, [sp[1], sp[0], 3.], [-f.shape[2] * sp[1] / 2, -f.shape[1] * sp[0] / 2, 0.], {'ends': {'L': 'L', 'R': 'R', 'P': 'P', 'A': 'A'}, 'ms': [round(i * 1000 / nf) for i in range(nf)], 'slice': int(z), 'es': int(cfg['ES']) - 1})
    st = np.ascontiguousarray(a[0]); S['stack'] = (st, [sp[1], sp[0], sp[2]], [-st.shape[2] * sp[1] / 2, -st.shape[1] * sp[0] / 2, 0.], {'ends': {'L': 'L', 'R': 'R', 'P': 'P', 'A': 'A'}})
    return S, {}

def prostate():
    d = RAW + '/tcia_mr/PROSTATEx/ProstateX-0031'; S, L = {}, {}
    t2 = img(glob.glob(d + '/MR_t2_tse_tra*88769127')[0]); a, sp, o = arr(t2)     # series 5, the one the zone outlines were drawn on
    ijk = (231, 209, 17); S['t2'] = (a, sp, o, {'lesion': [o[i] + ijk[i] * sp[i] for i in range(3)]})     # ProstateX finding 1 (clinically significant), from ProstateX-Images-Train.csv
    zs = [x for x in glob.glob(d + '/SEG*') if len(pydicom.dcmread(glob.glob(x + '/*')[0], stop_before_pixels=True).SegmentSequence) == 4][0]
    L['t2'] = (seg(zs, t2), names({1: ('Peripheral zone', O), 2: ('Transition zone', O), 3: ('Prostatic urethra', O), 4: ('Anterior fibromuscular stroma', O)}))
    D = np.array(t2.GetDirection()).reshape(3, 3); O0 = np.array(t2.GetOrigin())
    tilt = lambda im: list(O0 + D.T @ (np.array(im.GetOrigin()) - O0))     # the slices are tilted 22 degrees; keep every series in the T2's own tilted frame
    for sid, key in [('adc', 'ADC*85169372'), ('dwi', 'BVAL*80009674')]:
        im = img(glob.glob(d + '/MR_*' + key)[0]); a, sp, _ = arr(im); S[sid] = (a, sp, tilt(im), {})
    cut(S, L, 't2', 10); return S, L

def sarcoma(p):
    d = RAW + f'/tcia_mr/Soft-tissue-Sarcoma/STS_{p}'; S, L = {}, {}
    for sid, key, r in [('t1', 'T1', 'RTstruct_T1'), ('t2fs', 'T2', 'RTstruct_T2FS')]:
        x = [k for k in glob.glob(d + '/MR_*') if key in k.split('MR_')[1].upper() and 'ALIGN' not in k.upper()][0]; im = img(x); S[sid] = (*arr(im), {})
        L[sid] = (rt(glob.glob(f'{d}/RTSTRUCT_{r}_*')[0], im, {'Mass': 1, 'Edema': 2}), names({1: ('Sarcoma', F), 2: ('Oedema around the tumour', F)}))
    cut(S, L, 't2fs', 8); return S, L

CASES = {'mri-brain-1-glioblastoma': gbm, 'mri-brain-2-infarct': infarct, 'mri-brain-3-ms': ms, 'mri-brain-4-schwannoma': schwannoma,
         'mri-headneck-1-oropharynx': oropharynx, 'mri-spine-1-disc': disc, 'mri-thorax-2-dcm': lambda: heart('001', (2, 5, 7)), 'mri-thorax-3-hcm': lambda: heart('022', (1, 2, 3)),
         'mri-abdomen-1-prostate': prostate, 'mri-upper-1-sarcoma': lambda: sarcoma('005'), 'mri-lower-1-sarcoma': lambda: sarcoma('001')}

def ready(case, fresh=False):
    d = f'{OUT}/{case}'
    if fresh or not os.path.exists(d + '/meta.json'):
        S, L = CASES[case](); os.makedirs(d, exist_ok=True); meta = {}
        for k, (a, sp, o, x) in S.items():
            np.save(f'{d}/{k}.npy', a.astype(np.int16)); meta[k] = {'sp': sp, 'o': o, 'x': x}
            if k in L: np.save(f'{d}/{k}-lab.npy', L[k][0].astype(np.uint8)); meta[k]['names'] = L[k][1]
        json.dump(meta, open(d + '/meta.json', 'w'))
    meta = json.load(open(d + '/meta.json')); out = {}
    for k, m in meta.items():
        lab = (np.load(f'{d}/{k}-lab.npy'), m['names']) if 'names' in m else None
        out[k] = (np.load(f'{d}/{k}.npy'), m['sp'], m['o'], m['x'], lab)
    return out

if __name__ == '__main__':
    for c in sys.argv[1:] or CASES:
        R = ready(c, True)
        for k, (a, sp, o, x, lab) in R.items():
            v = '' if lab is None else {n['name']: round(float((lab[0] == n['id']).sum() * np.prod(sp) / 1000), 1) for n in lab[1]}
            print(c, k, a.shape[::-1], [round(q, 2) for q in sp], [round(q, 1) for q in o], 'z to', round(o[2] + (a.shape[0] - 1) * sp[2], 1), v, flush=True)
