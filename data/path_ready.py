"""Turn downloaded CT pathology scans into data/ready/path/<name>.npz (v int16 z,y,x in LPS order, mask uint8, spacing x,y,z, origin LPS mm).
path_ready.py [names]. Sources are listed in SRC below; every reader returns an axis-aligned LPS grid."""
import glob, gzip, os, struct, sys
import numpy as np, SimpleITK as sitk, pydicom
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW = ROOT + '/data/raw'; OUT = ROOT + '/data/ready/path'

def from_itk(im):
    im = sitk.DICOMOrient(im, 'LPS'); return sitk.GetArrayFromImage(im), list(im.GetSpacing()), list(im.GetOrigin()), im

def dicom_dir(d, acq=None):
    r = sitk.ImageSeriesReader(); f = r.GetGDCMSeriesFileNames(d)
    if acq is not None: f = [x for x in f if int(pydicom.dcmread(x, stop_before_pixels=True).AcquisitionNumber) == acq]
    r.SetFileNames(f); return from_itk(r.Execute())

def nifti(p):
    """NIfTI without ITK's orthonormal check (some TotalSegmentator files have a slightly sheared header)."""
    b = (gzip.open if p.endswith('.gz') else open)(p, 'rb').read()
    dim = struct.unpack('<8h', b[40:56]); dt = struct.unpack('<h', b[70:72])[0]; off = int(struct.unpack('<f', b[108:112])[0])
    sl, inter = struct.unpack('<2f', b[112:120]); S = np.array(struct.unpack('<12f', b[280:328])).reshape(3, 4)
    T = {2: np.uint8, 4: np.int16, 8: np.int32, 16: np.float32, 64: np.float64, 256: np.int8, 512: np.uint16}[dt]
    n = dim[1:4]; a = np.frombuffer(b, T, count=n[0]*n[1]*n[2], offset=off).reshape(n[::-1]).astype(np.float32)
    if sl: a = a * sl + inter
    A = S[:, :3] * np.array([[-1], [-1], [1]]); o = S[:, 3] * np.array([-1, -1, 1])
    ax = [int(np.argmax(abs(A[:, c]))) for c in range(3)]; sp = [float(np.linalg.norm(A[:, c])) for c in range(3)]
    v = np.transpose(a, [2 - ax.index(w) for w in (2, 1, 0)]); org = o.copy()
    for w in range(3):
        c = ax.index(w)
        if A[w, c] < 0: v = np.flip(v, 2 - w); org = org + A[:, c] * (n[c] - 1)
    return np.ascontiguousarray(v), [sp[ax.index(w)] for w in range(3)], [float(x) for x in org]

def seg_on(seg_files, im, numbers):
    """Lay DICOM SEG frames on the CT grid. numbers maps SEG segment number to our label id."""
    m = np.zeros(sitk.GetArrayFromImage(im).shape, np.uint8)
    D = np.array(im.GetDirection()).reshape(3, 3); Inv = np.linalg.inv(D * np.array(im.GetSpacing())); O = np.array(im.GetOrigin())
    for f in seg_files:
        s = pydicom.dcmread(f); px = s.pixel_array.reshape(-1, s.Rows, s.Columns); sh = s.SharedFunctionalGroupsSequence[0]
        r, c = np.array(sh.PlaneOrientationSequence[0].ImageOrientationPatient, float).reshape(2, 3); dr, dc = [float(x) for x in sh.PixelMeasuresSequence[0].PixelSpacing]
        for k, fg in enumerate(s.PerFrameFunctionalGroupsSequence):
            sn = int(fg.SegmentIdentificationSequence[0].ReferencedSegmentNumber)
            if sn not in numbers: continue
            ys, xs = np.nonzero(px[k])
            if not len(ys): continue
            P = np.array(fg.PlanePositionSequence[0].ImagePositionPatient, float) + np.outer(xs * dc, r) + np.outer(ys * dr, c)
            q = np.rint((P - O) @ Inv.T).astype(int); ok = np.all((q >= 0) & (q < np.array(im.GetSize())), 1); q = q[ok]
            m[q[:, 2], q[:, 1], q[:, 0]] = numbers[sn]
    return m

def tcia(col, pat, ct, segs, numbers, acq=None):
    d = glob.glob(f'{RAW}/tcia/{col}/{pat}/{ct}*')[0]; v, sp, o, im = dicom_dir(d, acq)
    files = [f for s in segs for f in glob.glob(f'{RAW}/tcia/{col}/{pat}/{s}*/*.dcm')]
    m = seg_on(files, im, numbers) if files else np.zeros(0, np.uint8)
    return v, m, sp, o

def ts(n):
    v, sp, o = nifti(f'{RAW}/ts_screen/{n}.nii.gz'); return v, np.zeros(0, np.uint8), sp, o

def ts2(n):
    v, sp, o = nifti(f'{RAW}/ts_scr2/{n}/ct.nii.gz'); return v, np.zeros(0, np.uint8), sp, o

def cq(n, series):
    d = glob.glob(f'{RAW}/bleeds/dcm/{n}/*/*/{series}')[0]; v, sp, o, _ = dicom_dir(d); return v, np.zeros(0, np.uint8), sp, o

def verse(n, keep):
    v, sp, o, _ = from_itk(sitk.ReadImage(f'{RAW}/verse/ct/sub-verse{n}_ct.nii.gz')); m, _, mo, _ = from_itk(sitk.ReadImage(f'{RAW}/verse/msk/sub-verse{n}_seg-vert_msk.nii.gz'))
    assert np.allclose(mo, o, atol=.5) and m.shape == v.shape
    return v, sum((m == k) * i for k, i in keep.items()).astype(np.uint8), sp, o

def pengwin(n, keep):
    v, sp, o, im = from_itk(sitk.ReadImage(f'{RAW}/pengwin/ct_{n}.mha')); m = from_itk(sitk.ReadImage(f'{RAW}/pengwin/lab_{n}.mha'))[0]
    return v, sum((m == k) * i for k, i in keep.items()).astype(np.uint8), sp, o

SRC = {
 'lung-nodule': lambda: tcia('LIDC-IDRI', 'LIDC-IDRI-0001', 'CT', ['SEG_Segmentation of Nodule 1 - Annotation No'], {1: 1}),
 'liver-hcc': lambda: tcia('HCC-TACE-Seg', 'HCC_001', 'CT_C-A-P', ['SEG'], {2: 1, 1: 2}, acq=2),
 'appendicitis': lambda: ts2('s0721'),
 'aaa': lambda: ts2('s1374'),
 'pns-355': lambda: cq('355', 'CT THIN BONE PNS'),
 'head-bone-355': lambda: cq('355', 'CT THIN BONE'),
 'tb-93-r': lambda: cq('93', 'CT RT THIN BONE'),
 'tb-93-l': lambda: cq('93', 'CT LT THIN BONE'),
 'hires-93': lambda: cq('93', 'CT 0.625 MM HI RES'),
 'bone2-313': lambda: cq('313', 'CT BONE-2'),
 'bone-329': lambda: cq('329', 'CT BONE'),
 'bone-62': lambda: cq('62', 'CT Thin Bone'),
 'bone-298': lambda: cq('298', 'CT Thin Bone'),
 'bone-397': lambda: cq('397', 'CT BONE'),
 'bone-66': lambda: cq('66', 'CT BONE THIN'),
 'liver-mets': lambda: tcia('Colorectal-Liver-Metastases', 'CRLM-CT-1001', 'CT_none', ['SEG'], {1: 2, 3: 3, 4: 4, 5: 1}),
 'kidney-tumour': lambda: tcia('C4KC-KiTS', 'KiTS-00000', 'CT_arterial', ['SEG'], {2: 1, 1: 2}),
 'aortic-dissection': lambda: ts('s0654'),
 'chest-trauma': lambda: ts('s0821'),
 'neck-abscess': lambda: ts('s0925'),
 'pancreatitis': lambda: ts('s0059'),
 'vertebral-fracture': lambda: verse('026', {19: 1}),
 'pelvic-fracture': lambda: pengwin('036', {12: 1, 13: 2, 14: 3}),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[1:] or SRC:
        v, m, sp, o = SRC[n](); v = np.clip(np.rint(v), -1024, 3071).astype(np.int16)
        np.savez_compressed(f'{OUT}/{n}.npz', v=v, mask=m, spacing=sp, origin=o)
        print(n, v.shape, [round(x, 2) for x in sp], [round(x, 1) for x in o], 'mask', {int(k): int(c) for k, c in zip(*np.unique(m, return_counts=True))} if m.size else '-', flush=True)
