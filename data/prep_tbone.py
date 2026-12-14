"""Join the right and left temporal bone reconstructions of CQ500-CT-93 into one volume: prep_tbone.py.
CQ500 (qure.ai, CC BY-NC-SA 4.0). The two 0.21 mm series share their slices but sit 2.4 mm apart front to back;
both are resampled onto one grid, right half from the right series, left half from the left. Written to raw/tbone/cq93.nii.gz."""
import glob, os
import numpy as np, SimpleITK as sitk
ROOT = os.path.dirname(os.path.abspath(__file__)); RAW = ROOT + '/raw'
def read(d):
    r = sitk.ImageSeriesReader(); r.SetFileNames(r.GetGDCMSeriesFileNames(d)); return sitk.DICOMOrient(r.Execute(), 'LPS')
base = glob.glob(f'{RAW}/bleeds/dcm/93/*/*/')[0]
R, L = read(base + 'CT RT THIN BONE'), read(base + 'CT LT THIN BONE')
sp = R.GetSpacing(); x0, x1, y0, y1, z0, z1 = -76, 74, -42, 22, -16, 22
n = [int((x1 - x0) / sp[0]), int((y1 - y0) / sp[1]), int((z1 - z0) / sp[2])]
g = sitk.Image(n, sitk.sitkFloat32); g.SetSpacing(sp); g.SetOrigin([x0, y0, z0])
a = [sitk.GetArrayFromImage(sitk.Resample(sitk.Cast(im, sitk.sitkFloat32), g, sitk.Transform(), sitk.sitkLinear, -1024.0)) for im in (R, L)]
xs = x0 + np.arange(n[0]) * sp[0]; v = np.where(xs < 0, a[0], a[1])
out = sitk.GetImageFromArray(np.rint(v).astype(np.int16)); out.CopyInformation(g)
os.makedirs(RAW + '/tbone', exist_ok=True); sitk.WriteImage(out, RAW + '/tbone/cq93.nii.gz')
print(R.GetOrigin(), L.GetOrigin(), sp, '->', n)
