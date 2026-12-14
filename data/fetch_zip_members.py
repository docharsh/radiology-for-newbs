# Copy chosen files out of a large remote zip, reading only their bytes (MRI pathology, approved 2026-12-13 07:06 UTC).
# fetch_zip_members.py <url> <regex> <out dir> [--list]
import io, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remote_zip import R
url, rx, out = sys.argv[1], re.compile(sys.argv[2]), sys.argv[3]
r = R(url); z = zipfile.ZipFile(io.BufferedReader(r, 1 << 20))
L = [i for i in z.infolist() if rx.search(i.filename) and not i.is_dir()]
print(len(L), 'files,', round(sum(i.compress_size for i in L) / 1e6, 1), 'MB', flush=True)
if '--list' in sys.argv:
    for i in L[:400]: print(i.filename, round(i.compress_size / 1e6, 2))
    raise SystemExit
for i in L:
    p = os.path.join(out, *i.filename.split('/'))
    if os.path.exists(p) and os.path.getsize(p) == i.file_size: continue
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with z.open(i) as f, open(p + '.part', 'wb') as g:
        while b := f.read(1 << 22): g.write(b)
    os.replace(p + '.part', p)
print('read', round(r.used / 1e6, 1), 'MB')
