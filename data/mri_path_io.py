"""Readers for the MRI pathology scans: DICOM series, NIfTI/MHA, and outlines stored as DICOM SEG or RTSTRUCT, all laid on one image grid (LPS)."""
import glob, os, re
import numpy as np, pydicom, SimpleITK as sitk
from PIL import Image, ImageDraw
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw')

def img(p):
    """DICOM folder (one series) or a NIfTI/MHA file, turned to LPS. 4D files keep their first frame."""
    p = glob.glob(os.path.join(RAW, p))[0] if not os.path.exists(p) else p
    if os.path.isdir(p):
        r = sitk.ImageSeriesReader(); r.SetFileNames(r.GetGDCMSeriesFileNames(p)); im = r.Execute()
    else: im = sitk.ReadImage(p)
    if im.GetDimension() == 4: im = im[:, :, :, 0]
    return sitk.DICOMOrient(im, 'LPS')

def onto(m, ref, nearest=True):
    """Resample image m onto the grid of ref."""
    return sitk.Resample(m, ref, sitk.Transform(), sitk.sitkNearestNeighbor if nearest else sitk.sitkLinear, 0, m.GetPixelID())

def _grid(im):
    D = np.array(im.GetDirection()).reshape(3, 3); return np.linalg.inv(D * np.array(im.GetSpacing())), np.array(im.GetOrigin())

def seg(seg_dir, im, numbers=None):
    """DICOM SEG on im's grid. numbers maps segment number to label id (all segments as their own number if None)."""
    m = np.zeros(sitk.GetArrayFromImage(im).shape, np.uint8); Inv, O = _grid(im)
    for f in glob.glob(os.path.join(seg_dir, '*.dcm')) or glob.glob(os.path.join(seg_dir, '*')):
        s = pydicom.dcmread(f); px = s.pixel_array.reshape(-1, s.Rows, s.Columns); sh = s.SharedFunctionalGroupsSequence[0]
        r, c = np.array(sh.PlaneOrientationSequence[0].ImageOrientationPatient, float).reshape(2, 3); dr, dc = [float(x) for x in sh.PixelMeasuresSequence[0].PixelSpacing]
        for k, fg in enumerate(s.PerFrameFunctionalGroupsSequence):
            sn = int(fg.SegmentIdentificationSequence[0].ReferencedSegmentNumber); v = sn if numbers is None else numbers.get(sn)
            if not v: continue
            ys, xs = np.nonzero(px[k])
            if not len(ys): continue
            # each pixel spread over a few points so that a finer target grid has no holes
            P0 = np.array(fg.PlanePositionSequence[0].ImagePositionPatient, float)
            for fy in (-.25, .25):
                for fx in (-.25, .25):
                    P = P0 + np.outer((xs + fx) * dc, r) + np.outer((ys + fy) * dr, c)
                    q = np.rint((P - O) @ Inv.T).astype(int); ok = np.all((q >= 0) & (q < np.array(im.GetSize())), 1); q = q[ok]; m[q[:, 2], q[:, 1], q[:, 0]] = v
    return m

def seg_names(seg_dir):
    s = pydicom.dcmread((glob.glob(os.path.join(seg_dir, '*.dcm')) or glob.glob(os.path.join(seg_dir, '*')))[0])
    return {int(x.SegmentNumber): x.SegmentLabel for x in s.SegmentSequence}

def rt_names(rt_dir):
    s = pydicom.dcmread(glob.glob(os.path.join(rt_dir, '*'))[0]); return [r.ROIName for r in s.StructureSetROISequence]

def rt(rt_dir, im, names):
    """RTSTRUCT contours filled on im's grid (axial slices). names maps a regex on ROI name to label id."""
    s = pydicom.dcmread(glob.glob(os.path.join(rt_dir, '*'))[0]); a = sitk.GetArrayFromImage(im); m = np.zeros(a.shape, np.uint8); Inv, O = _grid(im)
    roi = {r.ROINumber: r.ROIName for r in s.StructureSetROISequence}
    val = lambda c: next((v for k, v in names.items() if re.search(k, roi[c.ReferencedROINumber], re.I)), 0)
    for c in sorted(s.ROIContourSequence, key=lambda c: -val(c)):     # higher ids first, so a mass drawn inside its oedema stays visible
        v = val(c)
        if not v or not hasattr(c, 'ContourSequence'): continue
        for ct in c.ContourSequence:
            P = np.array(ct.ContourData, float).reshape(-1, 3); q = (P - O) @ Inv.T; z = int(round(q[:, 2].mean()))
            if not 0 <= z < a.shape[0]: continue
            I = Image.new('L', (a.shape[2], a.shape[1])); ImageDraw.Draw(I).polygon([tuple(x) for x in q[:, :2]], fill=1, outline=1)
            m[z] = np.where(np.array(I) > 0, v, m[z])
    return m
