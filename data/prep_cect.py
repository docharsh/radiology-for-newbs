"""Resample the phases of one TCIA study onto one grid so the viewer can link them: prep_cect.py.
KiTS-00000 (C4KC-KiTS, CC BY 3.0): plain, late arterial and delayed series; written to raw/cect/kits0-<phase>.nii.gz."""
import glob, os, sys
import numpy as np, SimpleITK as sitk, pydicom
ROOT = os.path.dirname(os.path.abspath(__file__)); RAW = ROOT + '/raw'
def read(d, acq=None):
    r = sitk.ImageSeriesReader(); f = r.GetGDCMSeriesFileNames(d)
    if acq is not None: f = [x for x in f if int(pydicom.dcmread(x, stop_before_pixels=True).AcquisitionNumber) == acq]
    r.SetFileNames(f); return sitk.DICOMOrient(r.Execute(), 'LPS')
def common(phases, out, z0, z1, dz=2.5):
    ims = {k: read(glob.glob(f'{RAW}/tcia/{d}*')[0], a) for k, (d, a) in phases.items()}
    ref = ims[next(iter(ims))]; sp = ref.GetSpacing(); o = ref.GetOrigin()
    n = int((z1 - z0) / dz) + 1
    g = sitk.Image([ref.GetSize()[0], ref.GetSize()[1], n], sitk.sitkFloat32); g.SetSpacing([sp[0], sp[1], dz]); g.SetOrigin([o[0], o[1], z0])
    for k, im in ims.items():
        # thick plain slices: linear between them; thin arterial: average to the new thickness first
        s = im.GetSpacing()[2]
        if s < dz: im = sitk.SmoothingRecursiveGaussian(sitk.Cast(im, sitk.sitkFloat32), [0.01, 0.01, dz / 2.6])
        r = sitk.Resample(sitk.Cast(im, sitk.sitkFloat32), g, sitk.Transform(), sitk.sitkLinear, -1024.0)
        sitk.WriteImage(sitk.Cast(r, sitk.sitkInt16), f'{out}-{k}.nii.gz'); a = sitk.GetArrayViewFromImage(r)
        print(k, im.GetSize(), round(s, 2), '->', r.GetSize(), 'aorta-ish 99.8 pct', np.percentile(a[n // 2][a[n // 2] > 0], 99.8).round())
os.makedirs(RAW + '/cect', exist_ok=True)
common({'art': ('C4KC-KiTS/KiTS-00000/CT_arterial', None), 'plain': ('C4KC-KiTS/KiTS-00000/CT_noncontrast', None), 'late': ('C4KC-KiTS/KiTS-00000/CT_late', None)}, RAW + '/cect/kits0', -972.5, -672.5)
