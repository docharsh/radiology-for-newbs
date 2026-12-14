# Download the CT brain bleed cases (approved by Harsh 2026-12-13).
# CQ500 by qure.ai, CC BY-NC-SA 4.0 (plus its EULA): whole scans.
# Seg-CQ500 (Zenodo 8063221), CC BY 4.0: bleed outlines and the matching CT volume.
import os, sys, io, zipfile, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from remote_zip import R

UA = {'User-Agent': 'dataset-search-script/1.0'}
OUT = os.path.join(os.path.dirname(__file__), 'raw', 'bleeds')
SCANS = ['137', '86', '210', '202', '249', '95']
SEG = ['137', '210', '202', '249', '95']
SEGZIP = 'https://zenodo.org/api/records/8063221/files/Seg-CQ500.zip/content'

def get(url, path):
    if os.path.exists(path): return
    tmp = path + '.part'
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(tmp, 'wb') as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)
    os.replace(tmp, path)

os.makedirs(os.path.join(OUT, 'cq500'), exist_ok=True)
get('https://s3.ap-south-1.amazonaws.com/qure.headct.study/reads.csv', os.path.join(OUT, 'cq500', 'reads.csv'))
for n in SCANS:
    get(f'https://s3.ap-south-1.amazonaws.com/qure.headct.study/CQ500-CT-{n}.zip', os.path.join(OUT, 'cq500', f'CQ500-CT-{n}.zip'))
    print('scan', n, flush=True)

z = zipfile.ZipFile(io.BufferedReader(R(SEGZIP), 1 << 20))
want = ['Seg-CQ500/LICENSE', 'Seg-CQ500/README.md', 'Seg-CQ500/data/volumes/info.csv']
for n in SEG:
    for f in ('CT.nii', 'ICH_mask.nii.gz', 'brain.nii.gz'):
        want.append(f'Seg-CQ500/data/volumes/CQ500-CT-{n}/{f}')
for name in want:
    dst = os.path.join(OUT, 'seg', *name.split('/')[1:])
    if os.path.exists(dst): continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with z.open(name) as s, open(dst + '.part', 'wb') as d:
        while True:
            b = s.read(1 << 20)
            if not b: break
            d.write(b)
    os.replace(dst + '.part', dst)
    print('seg', name, flush=True)
print('done')
