"""Prepare each MRI series once: one brightness scale, lined up, trimmed. Kept in data/ready/ so rebuilding is quick."""
import json, sys
from mri_io import *
OUT = os.path.join(os.path.dirname(RAW), '..', 'ready')
def heart(folder, frames=None):
    import pydicom
    s = [pydicom.dcmread(f) for f in glob.glob(f'{RAW}/heart/x/01_bSSFP_Cine/{folder}/*.dcm')]; s.sort(key=lambda h: float(h.TriggerTime))
    return s
def lps(h):
    d = [float(x) for x in h.ImageOrientationPatient]; w = lambda v: max(((abs(v[i]), 'RL AP IS'.split()[i][v[i] > 0]) for i in range(3)))[1]
    n = lambda v: [-x for x in v]; return {'L': w(d[:3]), 'R': w(n(d[:3])), 'P': w(d[3:]), 'A': w(n(d[3:]))}
VIEWS = {'4ch': 'LAX/3ch+144*', '2ch': 'LAX/3ch+72*', '3ch': 'LAX/3ch_tf*', 'base': 'SAX/SAX10*', 'mid': 'SAX/SAX08*', 'apex': 'SAX/SAX04*'}
def norm(a):
    t = np.percentile(a[a > a.max() * .02], 99); return np.clip(np.rint(a.astype(np.float32) / t * 1000), 0, 1600).astype(np.int16)
def make(case, sid):
    x = {}
    if case == 'heart':
        if sid == 'stack':                       # filled heart, apex first. Slices lie side by side along the heart's own long axis
            S = [heart(os.path.relpath(f, f'{RAW}/heart/x/01_bSSFP_Cine'))[0] for f in sorted(glob.glob(f'{RAW}/heart/x/01_bSSFP_Cine/SAX/*'))]
            a = np.stack([h.pixel_array for h in S]); n = np.cross([float(q) for q in S[0].ImageOrientationPatient[:3]], [float(q) for q in S[0].ImageOrientationPatient[3:]])
            d = [float(np.dot(n, [float(q) for q in h.ImagePositionPatient])) for h in S]; assert np.allclose(np.diff(d), 8, atol=.1); sz = 8.; x['ends'] = lps(S[0]); h = S[0]
        else:
            S = heart(VIEWS[sid]); h = S[0]; a = np.stack([q.pixel_array for q in S]); sz = 3.; x['ends'] = lps(h); x['ms'] = [round(float(q.TriggerTime)) for q in S]
        p = float(h.PixelSpacing[0]); return norm(a), [p, p, sz], [-a.shape[2] * p / 2, -a.shape[1] * p / 2, 0.], x
    if case == 'spine':
        T2 = SERIES['spine']['t2']
        if sid == 't2': a, sp, o = volume(T2, False)
        else:
            T, m = line_up(SERIES['spine']['t1'], T2); f = image(T2); g = sitk.Image([151, f.GetSize()[1], f.GetSize()[2]], sitk.sitkFloat32); g.SetSpacing([1, 1, 1]); o = [-75., *f.GetOrigin()[1:]]; g.SetOrigin(o); sp = [1., 1., 1.]
            a = sitk.GetArrayFromImage(sitk.Resample(sitk.Cast(image(SERIES['spine']['t1']), sitk.sitkFloat32), g, T, sitk.sitkLinear, 0.)); print('lined up', m)
        return even(a.astype(np.float32), sp), list(sp), list(o), x
    a, sp, o = volume(SERIES[case][sid])
    if case.startswith('pelvis'):
        im = sitk.GetImageFromArray(a); im.SetSpacing(sp); n = [int(a.shape[2] * sp[0] / .75), int(a.shape[1] * sp[1] / .75), a.shape[0]]
        r = sitk.Resample(sitk.DiscreteGaussian(im, [.08, .08, 0.]), n, sitk.Transform(), sitk.sitkLinear, [0, 0, 0], [.75, .75, sp[2]], im.GetDirection(), 0); a = sitk.GetArrayFromImage(r); sp = [.75, .75, sp[2]]
    b = {'brain': [-82, 78, -112, 80, -62, 102], 'neck': [-92, 108, -104, 96, -99, 99], 'abdomen': [-165, 165, -125, 95, -99, 999], 'knee': [-62, 70, -76, 62, -82, 82], 'pelvis-f': [-999, 999, -125, 999, -999, 999], 'pelvis-m': [-999, 999, -999, 999, -999, 999]}[case]
    s = []
    for i in range(3): l = max(0, round((b[2 * i] - o[i]) / sp[i])); h = min(a.shape[2 - i], round((b[2 * i + 1] - o[i]) / sp[i]) + 1); s.append(slice(l, h)); o[i] += l * sp[i]
    return np.ascontiguousarray(a[s[2], s[1], s[0]]), sp, o, x
def ready(case, sid, fresh=False):
    f = f'{OUT}/{case}-{sid}'
    if fresh or not os.path.exists(f + '.json'):
        os.makedirs(OUT, exist_ok=True); a, sp, o, x = make(case, sid); np.save(f + '.npy', a.astype(np.int16)); json.dump({'sp': [float(q) for q in sp], 'o': [float(q) for q in o], **x}, open(f + '.json', 'w'))
    j = json.load(open(f + '.json')); return np.load(f + '.npy', mmap_mode='r'), j.pop('sp'), j.pop('o'), j
if __name__ == '__main__':
    for c, ss in {**SERIES, 'heart': [*VIEWS, 'stack']}.items():
        for s in ss:
            if len(sys.argv) < 2 or c in sys.argv[1:]: a, sp, o, x = ready(c, s, True); print(c, s, a.shape[::-1], [round(q, 2) for q in sp], [round(q, 1) for q in o], round(a.nbytes / 1e6), 'MB', x.get('ends', ''), flush=True)
