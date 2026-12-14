"""Download the approved normal MRI sets into data/raw/mri. Skips files that are already there."""
import io, json, os, re, sys, urllib.parse, urllib.request, zipfile
from remote_zip import R
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'mri'); H = {'User-Agent': 'dataset-search-script/1.0'}
total = 0
def open_(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=120)
def save(u, to):
    global total
    p = os.path.join(OUT, to); os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p): return
    with open_(u) as r, open(p + '.part', 'wb') as f:
        while b := r.read(1 << 20): f.write(b); total += len(b)
    os.replace(p + '.part', p); print(to, round(os.path.getsize(p) / 1e6, 1), 'MB', flush=True)
def s3(prefix, keep, to):
    x = open_('https://s3.amazonaws.com/openneuro.org?list-type=2&max-keys=1000&prefix=' + urllib.parse.quote(prefix)).read().decode()
    for k in re.findall(r'<Key>([^<]*)</Key>', x):
        if re.search(keep, k): save('https://s3.amazonaws.com/openneuro.org/' + urllib.parse.quote(k), to + '/' + os.path.basename(k))
def member(u, keep, to):
    z = zipfile.ZipFile(io.BufferedReader(R(u), 1 << 20))
    for i in z.infolist():
        if i.is_dir() or not re.search(keep, i.filename): continue
        parts = [re.sub(r'[^\w.-]', '_', q) for q in i.filename.split('/') if q not in ('', '.', '..')]; p = os.path.join(OUT, to, *parts[1:])
        if os.path.exists(p): continue
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(z.read(i))
    print(to, 'done', flush=True)
def brain():
    for s in ('sub-ON00400',): s3(f'ds005752/{s}/ses-01/anat/', r'(acq-3dCUBE_rec-SCIC_FLAIR|acq-CUBE_rec-SCIC_T2w|acq-MPRAGE_rec-SCIC_T1w|T2starw)\.(json|nii\.gz)$', 'brain/' + s)
def spine(): s3('ds005616/sub-amuVC/anat/', r'(T1w|T2w)\.(json|nii\.gz)$', 'spine/sub-amuVC')
def neck(): member('https://www.campar.in.tum.de/public_datasets/2022_plosone_eilers/MRI_data.zip', r'/001_', 'neck')
def abdomen(): member('https://zenodo.org/api/records/3431873/files/CHAOS_Train_Sets.zip/content', r'/MR/1/', 'abdomen')
def record(i, to):
    for f in json.load(open_(f'https://zenodo.org/api/records/{i}'))['files']: save(f['links']['self'], f"{to}/{f['key']}")
def pelvis(): record(23049974, 'pelvis')
def knee():
    b = 'http://archive.simtk.org/oks/MRI_JointMech/'; save(b + 'readme.txt', 'knee/readme.txt'); save(b + 'license.txt', 'knee/license.txt')
    for f in re.findall(r'href="([^"]*\.nii)"', open_(b + 'mri/mri-oks003/').read().decode()): save(urllib.parse.urljoin(b + 'mri/mri-oks003/', f), 'knee/oks003/' + os.path.basename(f))
def heart(): save('https://stacks.stanford.edu/file/xt223hz2438/Healthy_Volunteer_010.zip', 'heart/Healthy_Volunteer_010.zip')
for n in sys.argv[1:] or 'brain spine neck abdomen pelvis knee heart'.split():
    try: globals()[n]()
    except Exception as e: print('FAILED', n, repr(e), flush=True)
print('downloaded', round(total / 1e6), 'MB')
