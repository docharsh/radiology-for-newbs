"""Prepare the CT brain bleed scans: bleed_ready.py [scan numbers]
Reads the thin plain series from CQ500 and, where there is one, the Seg-CQ500 bleed outline.
Tilted series are resampled to straight axial slices. Writes data/ready/bleeds/<n>.npz
with the volume (HU, z y x, x to patient left, y to back, z to head), spacing, origin and mask."""
import glob, os, sys
import numpy as np, SimpleITK as sitk

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = f'{ROOT}/raw/bleeds'; OUT = f'{ROOT}/ready/bleeds'
SERIES = {'137': 'CT PRE CONTRAST THIN', '86': 'CT Thin Plain', '210': 'CT Plain THIN',
          '202': 'CT PLAIN THIN', '249': 'CT 0.625mm', '95': 'CT PRE CONTRAST THIN'}

def series_dir(n):
    want = SERIES[n]
    for d in glob.glob(f'{RAW}/dcm/{n}/*/*/*'):
        if want is None or os.path.basename(d) == want: return d
    raise SystemExit(f'no series for {n}')

def read_dicom(d):
    r = sitk.ImageSeriesReader(); ids = r.GetGDCMSeriesIDs(d); assert len(ids) == 1, ids
    r.SetFileNames(r.GetGDCMSeriesFileNames(d, ids[0])); return r.Execute()

def straight(img, sp=None):
    """A grid aligned with the patient axes (LPS) that covers the image."""
    sz = img.GetSize(); pts = [img.TransformIndexToPhysicalPoint((i, j, k)) for i in (0, sz[0]-1) for j in (0, sz[1]-1) for k in (0, sz[2]-1)]
    lo = np.min(pts, 0); hi = np.max(pts, 0)
    s = sp or [img.GetSpacing()[0], img.GetSpacing()[1], img.GetSpacing()[2]]
    if sp is None:   # a tilted slice is thinner along z than its stated spacing
        D = np.array(img.GetDirection()).reshape(3, 3); s[2] = abs(img.GetSpacing()[2] * D[2, 2])
    n = [int(np.floor((hi[i]-lo[i])/s[i]))+1 for i in range(3)]
    ref = sitk.Image(n, sitk.sitkInt16); ref.SetSpacing(s); ref.SetOrigin(lo.tolist()); ref.SetDirection((1, 0, 0, 0, 1, 0, 0, 0, 1)); return ref

def raw_nifti(p):
    """Voxels as stored (z y x), ignoring the header's orientation, which is sheared for tilted scans."""
    import gzip, struct
    b = (gzip.open if p.endswith('.gz') else open)(p, 'rb').read()
    dim = struct.unpack('<8h', b[40:56]); dt = struct.unpack('<h', b[70:72])[0]; off = int(struct.unpack('<f', b[108:112])[0])
    t = {2: np.uint8, 4: np.int16, 8: np.int32, 16: np.float32, 64: np.float64, 256: np.int8, 512: np.uint16}[dt]
    return np.frombuffer(b, t, count=dim[1]*dim[2]*dim[3], offset=off).reshape(dim[3], dim[2], dim[1])

def mask_on(img, mp, cp):
    """The Seg-CQ500 mask laid on the DICOM image: find the flips that make their CT match the DICOM voxels."""
    d = sitk.GetArrayFromImage(img).astype(np.float32); c = raw_nifti(cp).astype(np.float32); m = raw_nifti(mp)
    assert c.shape == d.shape, (c.shape, d.shape)
    best = None
    for fz in (0, 1):
        for fy in (0, 1):
            for fx in (0, 1):
                ax = tuple(i for i, f in zip((0, 1, 2), (fz, fy, fx)) if f)
                e = float(np.abs((np.flip(c, ax) if ax else c)[::7, ::7, ::7] - d[::7, ::7, ::7]).mean())
                if best is None or e < best[0]: best = (e, ax)
    print('  mask match error', round(best[0], 2), 'flips', best[1]); assert best[0] < 5
    mm = sitk.GetImageFromArray((np.flip(m, best[1]) if best[1] else m).astype(np.uint8)); mm.CopyInformation(img); return mm

def ready(n):
    img = read_dicom(series_dir(n)); D = np.array(img.GetDirection()).reshape(3, 3)
    tilt = float(np.degrees(np.arccos(min(1, abs(D[2, 2])))))
    ref = straight(img)
    ct = sitk.Resample(img, ref, sitk.Transform(), sitk.sitkLinear, -1024, sitk.sitkInt16)
    v = sitk.GetArrayFromImage(ct)                  # z y x
    mask = None; mp = f'{RAW}/seg/data/volumes/CQ500-CT-{n}/ICH_mask.nii.gz'
    if os.path.exists(mp):
        m = mask_on(img, mp, f'{RAW}/seg/data/volumes/CQ500-CT-{n}/CT.nii')
        mask = (sitk.GetArrayFromImage(sitk.Resample(m, ref, sitk.Transform(), sitk.sitkNearestNeighbor, 0, sitk.sitkUInt8)) > 0).astype(np.uint8)
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(f'{OUT}/{n}.npz', v=v, mask=mask if mask is not None else np.zeros(0, np.uint8),
                        spacing=np.array(ref.GetSpacing()), origin=np.array(ref.GetOrigin()))
    print(n, 'tilt', round(tilt, 1), 'shape', v.shape, 'spacing', [round(x, 3) for x in ref.GetSpacing()],
          'bleed ml', None if mask is None else round(mask.sum()*np.prod(ref.GetSpacing())/1000, 1))

for n in sys.argv[1:] or list(SERIES): ready(n)
