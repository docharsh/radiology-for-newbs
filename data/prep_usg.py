"""Turn ultrasound from sources other than the clinical repository into frames that build_usg.py can pack.
Each output is raw/usg/prep/<name>.npz with a (frames, h, w, 3) uint8, mm (pixel size) and ms (time of each frame, empty for a still).
Pins for these views are written in the pixels of the prepared picture; prep prints label centres where the source has labels."""
import glob, io, json, os, re, sys, zipfile
import numpy as np, pydicom
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW = ROOT + '/data/raw/usg'; OUT = RAW + '/prep'
os.makedirs(OUT, exist_ok=True)

THY = [{'id': 1, 'name': 'Thyroid, left lobe', 'group': 'Organs'}, {'id': 2, 'name': 'Common carotid artery', 'group': 'Vessels'}, {'id': 3, 'name': 'Internal jugular vein', 'group': 'Vessels'}]

def save(name, a, mm, ms=(), lab=None, names=None):
    """lab: outlines with the shape of the frames (n, h, w), as numbers listed in names."""
    if a.ndim == 3: a = np.stack([a] * 3, -1)
    if a.ndim == 3 + 1 and a.shape[-1] != 3: a = np.stack([a] * 3, -1)
    extra = {} if lab is None else {'lab': lab.astype(np.uint8), 'labnames': json.dumps(names)}
    np.savez(f'{OUT}/{name}.npz', a=a.astype(np.uint8), mm=mm, ms=np.array(list(ms), int), **extra); print(name, a.shape, mm, len(ms), 'with outlines' if extra else '')

def segthy():
    """Healthy volunteer thyroid, tracked 3D sweep (0.12 mm voxels). Labels: 1 thyroid, 2 carotid, 3 jugular (left lobe)."""
    import SimpleITK as sitk
    D = RAW + '/segthy/US_volunteer_dataset__ground_truth_data__'
    a = sitk.GetArrayFromImage(sitk.ReadImage(D + 'US__001_P1_1_left_US.nii'))
    l = sitk.GetArrayFromImage(sitk.ReadImage(D + 'US_thyroid_label__001_P1_1_left.nii'))
    a = a[:, ::-1, :]; l = l[:, ::-1, :]          # skin at the top
    zs = np.nonzero((l == 1).any((1, 2)))[0]; z0, z1 = zs[0], zs[-1]
    keep = np.arange(z0, z1 + 1, 3)                 # one frame every 0.36 mm through the lobe
    ys, xs = np.nonzero(a[keep].max(0) > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    frames = a[keep, y0:y1, x0:x1]
    save('thy-sweep', (frames.astype(float) * (255 / 247)).clip(0, 255), 0.12, [i * 100 for i in range(len(keep))], l[keep, y0:y1, x0:x1], THY)
    mid = len(keep) // 2; m = l[keep[mid], y0:y1, x0:x1]
    for v, n in ((1, 'thyroid'), (2, 'carotid'), (3, 'jugular')):
        yy, xx = np.nonzero(m == v)
        if len(yy): print('  sweep frame', mid, n, int(xx.mean()), int(yy.mean()))
    # long view through the middle of the lobe: depth down, along the neck across
    zz, yy, xx = np.nonzero(l == 1); xc = int(xx.mean())
    s = a[:, :, xc].T                                  # rows depth, columns along the neck
    ys, xs = np.nonzero(s > 0); s = s[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    m = l[:, :, xc].T[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    save('thy-long', (s.astype(float) * (255 / 247)).clip(0, 255)[None], 0.12, lab=m[None], names=THY)
    yy, xx = np.nonzero(m == 1); print('  long thyroid', int(xx.mean()), int(yy.mean()))

def tn5000(ids, mm=0.08):
    """Thyroid nodules with biopsy result (0 benign, 1 malignant) and a box round the nodule."""
    z = zipfile.ZipFile(RAW + '/tn5000/tn5000.zip')
    for i in ids:
        im = np.array(Image.open(io.BytesIO(z.read(f'TN5000_forReview/JPEGImages/{i}.jpg'))).convert('RGB'))
        t = z.read(f'TN5000_forReview/Annotations/{i}.xml').decode()
        c, a, b, cc, d = map(int, re.findall(r'<name>(\d)</name>.*?<xmin>(\d+)</xmin>\s*<ymin>(\d+)</ymin>\s*<xmax>(\d+)</xmax>\s*<ymax>(\d+)</ymax>', t, re.S)[0])
        save(f'tn-{i}', im[None], mm); print('  class', c, 'box centre', (a + cc) // 2, (b + d) // 2, 'size px', cc - a, d - b)

def thrombus(files, step=3, scale=0.8):
    """Compression clips of leg veins (ThrombUS+). Frames are already RGB."""
    for name, f in files:
        s = pydicom.dcmread(glob.glob(f'{RAW}/thrombus/train/train__{f}*.dcm')[0]); a = s.pixel_array[::step]
        reg = [r for r in s.SequenceOfUltrasoundRegions if r.get('PhysicalUnitsXDirection') == 3]; mm = float(reg[0].PhysicalDeltaX) * 10
        ft = float(s.get('FrameTime', 33)) * step
        h, w = a.shape[1:3]; W, H = int(w * scale), int(h * scale)
        a = np.stack([np.array(Image.fromarray(x).resize((W, H), Image.LANCZOS)) for x in a])
        save(name, a, mm / scale, [round(i * ft) for i in range(len(a))])

def fetal(items, mm=0.14):
    """Standard fetal planes (FETAL_PLANES_DB, CC BY 4.0). No calibration in the files: mm is an estimate."""
    for name, f in items: save(name, np.array(Image.open(f'{RAW}/fetal/{f}.png').convert('RGB'))[None], mm)

def commons(items):
    for name, f, mm, box in items:
        im = Image.open(f'{RAW}/commons/{f}').convert('RGB')
        if box: im = im.crop(box)
        save(name, np.array(im)[None], mm)

if __name__ == '__main__':
    w = sys.argv[1:] or ['segthy', 'tn', 'thrombus', 'commons']
    if 'segthy' in w: segthy()
    if 'tn' in w: tn5000(['000152', '000153', '000270', '000738', '000036', '000016', '000005', '000101', '000095'])
    if 'thrombus' in w: thrombus([('fv-normal', 'f11dfded'), ('fv-dvt', 'bb965644'), ('cfv-dvt', 'adfbd93d')])
    if 'fetal' in w: fetal([('fe-tt', 'Patient00716_Plane3_1_of_6'), ('fe-abd', 'Patient00716_Plane2_1_of_1'), ('fe-femur', 'Patient00716_Plane5_1_of_1'), ('fe-4ch', 'Patient00716_Plane6_4_of_5')])
    if 'commons' in w: commons([('achilles', 'c1.jpg', 0.1, (290, 0, 888, 1096)), ('baker', 'c2.jpg', 0.1, None), ('cuff-full', 'c3.jpg', 0.1, None),
                                ('knee-eff', 'c4.jpg', 0.1, None), ('ssp-normal', 'c5.jpg', 0.05, None), ('biceps', 'c6.jpg', 0.1, None),
                                ('cuff-tear', 'c7.jpg', 0.1, None), ('ssp-partial', 'c10.jpg', 0.05, None), ('fibular-dvt', 'c11.jpg', 0.1, None)])
