"""Unpack the MRI downloads safely and print the geometry of every series."""
import glob, os, re, zipfile, json
import SimpleITK as sitk, pydicom
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'mri'))
def unpack(f, keep, to):
    for i in zipfile.ZipFile(f).infolist():
        if i.is_dir() or '__MACOSX' in i.filename or not re.search(keep, i.filename): continue
        p = os.path.join(to, *[re.sub(r'[^\w.+-]', '_', q) for q in i.filename.split('/')[1:] if q not in ('', '.', '..')])
        if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(zipfile.ZipFile(f).read(i))
for s in ('male', 'female'): unpack(f'pelvis/PelvicAtlas_{s}_V1.mrb', r'\.nrrd$|\.mrk\.json$', f'pelvis/{s}')
unpack('heart/Healthy_Volunteer_010.zip', r'01_bSSFP_Cine|00_Localizers', 'heart/x')
for f in sorted(glob.glob('**/*.nii*', recursive=True) + glob.glob('**/*.nrrd', recursive=True)):
    r = sitk.ImageFileReader(); r.SetFileName(f); r.ReadImageInformation(); print(f[-70:], r.GetSize(), [round(x, 2) for x in r.GetSpacing()], [round(x, 2) for x in r.GetDirection()][:9], [round(x) for x in r.GetOrigin()][:3], r.GetNumberOfComponents())
for d in sorted({os.path.dirname(f) for f in glob.glob('**/*.dcm', recursive=True)}):
    h = pydicom.dcmread(sorted(glob.glob(d + '/*.dcm'))[0], stop_before_pixels=True); print(d[-75:], len(glob.glob(d + '/*.dcm')), h.Rows, h.Columns, h.get('PixelSpacing'), h.get('SliceThickness'), [round(float(x), 2) for x in h.get('ImageOrientationPatient', [])], h.get('SeriesDescription'), h.get('PatientAge'), h.get('PatientSex'))
