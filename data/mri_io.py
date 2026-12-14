"""Read MRI series into volumes laid out x to patient left, y to back, z to head, with brightness put on a common 0 to 1000 scale."""
import glob, os
import numpy as np, pydicom, SimpleITK as sitk
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'mri')
K = 'knee/oks003/1.3.12.2.1107.5.2.19.45406.20141202'
SERIES = {
 'brain': {'t1': 'brain/sub-ON00400/*MPRAGE*T1w.nii.gz', 't2': 'brain/sub-ON00400/*CUBE*T2w.nii.gz', 'flair': 'brain/sub-ON00400/*FLAIR.nii.gz', 't2star': 'brain/sub-ON00400/*T2starw.nii.gz'},
 'spine': {'t1': 'spine/sub-amuVC/*T1w.nii.gz', 't2': 'spine/sub-amuVC/*T2w.nii.gz'},
 'neck': {'t1': 'neck/MRI/001_MRI.nii.gz'},
 'abdomen': {'in': 'abdomen/MR/1/T1DUAL/DICOM_anon/InPhase', 'out': 'abdomen/MR/1/T1DUAL/DICOM_anon/OutPhase', 't2': 'abdomen/MR/1/T2SPIR/DICOM_anon'},
 'pelvis-f': {'t2': 'pelvis/female/Data/T2*.nrrd'}, 'pelvis-m': {'t2': 'pelvis/male/Data/3D_T2*.nrrd'},
 'knee': {'t1': K + '10113*.nii', 't1fs': K + '10325*.nii', 'pdsag': K + '11045*.nii', 'pdcor': K + '11095*.nii', 'pdax': K + '11145*.nii'},
}
def image(path):
    """SimpleITK image turned to LPS axes. Tilts of a few degrees are kept as they are, so no pixel is resampled."""
    p = glob.glob(os.path.join(RAW, path))[0]
    if os.path.isdir(p):
        r = sitk.ImageSeriesReader(); r.SetFileNames(r.GetGDCMSeriesFileNames(p)); im = r.Execute()
    else: im = sitk.ReadImage(p)
    return im if im.GetNumberOfComponentsPerPixel() > 1 else sitk.DICOMOrient(im, 'LPS')
def volume(path, scale=True):
    im = image(path); a = sitk.GetArrayFromImage(im); tilt = np.degrees(np.arccos(min(1, min(abs(im.GetDirection()[i]) for i in (0, 4, 8)))))
    assert tilt < 6, f'tilted {tilt}'
    if scale:
        a = a.astype(np.float32); a -= max(0, a.min()) if a.min() > 0 else a.min() if a.min() < 0 else 0
        t = np.percentile(a[a > a.max() * .02], 99); a = np.clip(np.rint(a / t * 1000), 0, 1600).astype(np.int16)
    return a, list(im.GetSpacing()), list(im.GetOrigin())
def even(a, sp, mm=45):
    """Surface coils make skin bright and deep tissue dark. Divide by a very smooth version to even that out."""
    from scipy.ndimage import gaussian_filter, zoom
    s = [max(1, round(6 / x)) for x in sp[::-1]]; q = a[::s[0], ::s[1], ::s[2]].astype(np.float32); t = q > np.percentile(q, 45)
    f = [mm / (x * y) for x, y in zip(sp[::-1], s)]; b = gaussian_filter(q * t, f) / (gaussian_filter(t.astype(np.float32), f) + .05)
    b = np.stack([zoom(b, [1, *[n / m for n, m in zip(a.shape[1:], b.shape[1:])]], order=1)[k] for k in range(b.shape[0])]); i = np.clip(np.arange(a.shape[0]) / s[0], 0, b.shape[0] - 1); lo = i.astype(int); w = (i - lo)[:, None, None]
    out = np.empty(a.shape, np.float32)
    for k in range(a.shape[0]): g = b[lo[k]] * (1 - w[k]) + b[min(lo[k] + 1, b.shape[0] - 1)] * w[k]; out[k] = a[k] / (g + np.percentile(b, 99) * .06)
    return np.clip(out / np.percentile(out[t.repeat(1, 0).any() and (out > 0)], 99) * 1000, 0, 1600).astype(np.int16)
def line_up(moving, fixed):
    """Rigid shift and turn that puts `moving` on `fixed` (same person, moved between series). Returns the transform."""
    f, m = (sitk.Cast(image(p), sitk.sitkFloat32) for p in (fixed, moving)); R = sitk.ImageRegistrationMethod()
    R.SetMetricAsMattesMutualInformation(40); R.SetMetricSamplingStrategy(R.REGULAR); R.SetMetricSamplingPercentage(.08); R.SetInterpolator(sitk.sitkLinear)
    c = [f.TransformContinuousIndexToPhysicalPoint([x / 2 for x in f.GetSize()])][0]; t = sitk.Euler3DTransform(); t.SetCenter(c); t.SetTranslation((0, -5, -16))
    R.SetInitialTransform(t, False); R.SetOptimizerAsRegularStepGradientDescent(2, .01, 200); R.SetOptimizerScalesFromPhysicalShift(); R.SetShrinkFactorsPerLevel([4, 2, 1]); R.SetSmoothingSigmasPerLevel([3, 1, 0])
    return R.Execute(f, m), R.GetMetricValue()
