# Download chosen series from the Imaging Data Commons public bucket (MRI pathology, approved 2026-12-13 07:06 UTC).
# fetch_idc.py <out folder under raw/idc> <crdc_series_uuid> ...   UPENN-GBM is CC BY 4.0.
import os, re, subprocess, sys, time
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'idc', sys.argv[1])
def get(u, f=None):
    for i in range(5):
        r = subprocess.run(['curl', '-s', '-f', '-m', '600', '-A', 'dataset-search-script/1.0', u] + (['-o', f] if f else []), capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(5 * (i + 1))
    raise SystemExit('failed ' + u)
for uid in sys.argv[2:]:
    d = os.path.join(OUT, uid); os.makedirs(d, exist_ok=True)
    keys = re.findall(r'<Key>([^<]+)</Key>', get(f'https://idc-open-data.s3.amazonaws.com/?list-type=2&prefix={uid}/').decode())
    for k in keys:
        f = os.path.join(d, k.split('/')[-1])
        if not os.path.exists(f): get('https://idc-open-data.s3.amazonaws.com/' + k, f)
    print(uid, len(keys), flush=True)
