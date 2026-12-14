# Download only the CT of chosen TotalSegmentator v2.0.1 subjects (CC BY 4.0), for screening pathology.
# Approved by Harsh 2026-12-13. fetch_ts_screen.py <list.json>; each entry has image_id and file.
import io, json, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remote_zip import R
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'ts_screen')
URL = 'https://zenodo.org/api/records/10047292/files/Totalsegmentator_dataset_v201.zip/content'
L = json.load(open(sys.argv[1])); K, N = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1); L = L[K::N]
z = zipfile.ZipFile(io.BufferedReader(R(URL), 1 << 22))
os.makedirs(OUT, exist_ok=True)
for i, s in enumerate(L):
    d = f"{OUT}/{s['image_id']}.nii.gz"
    if os.path.exists(d): continue
    for k in range(4):
        try:
            with z.open(s['file']) as a, open(d + '.part', 'wb') as b:
                while (x := a.read(1 << 22)): b.write(x)
            os.replace(d + '.part', d); break
        except Exception as e: print('retry', s['image_id'], e, flush=True)
    print(i + 1, len(L), s['image_id'], flush=True)

print('done')
