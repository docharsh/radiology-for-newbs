# Download chosen TCIA MRI series (MRI pathology downloads approved by Harsh 2026-12-13 07:06 UTC).
# fetch_tcia_mr.py <collection> <patient> [description substrings, comma separated; SEG/RTSTRUCT always kept]
# Uses curl because Python's certificate check fails on this server now and then.
import io, json, os, subprocess, sys, zipfile, time
B = 'https://services.cancerimagingarchive.net/nbia-api/services/v1'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'tcia_mr')
col, pat = sys.argv[1], sys.argv[2]; keep = [k.lower() for k in sys.argv[3].split(',')] if len(sys.argv) > 3 else None

def get(u):
    for i in range(5):
        r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '1800', '-A', 'dataset-search-script/1.0', u], capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(5 * (i + 1))
    raise SystemExit(f'failed {u}')

S = json.loads(get(f'{B}/getSeries?Collection={col}&PatientID={pat}'))
for s in S:
    d_ = (s.get('SeriesDescription') or 'none')
    if s['Modality'] not in ('SEG', 'RTSTRUCT') and keep and not any(k in d_.lower() for k in keep): continue
    if s['Modality'] not in ('MR', 'SEG', 'RTSTRUCT'): continue
    d = os.path.join(OUT, col, pat, f"{s['Modality']}_{d_.replace('/', '-').replace(':', '')[:48]}_{s['SeriesInstanceUID'][-8:]}")
    if os.path.isdir(d) and os.listdir(d): continue
    os.makedirs(d, exist_ok=True)
    zipfile.ZipFile(io.BytesIO(get(f"{B}/getImage?SeriesInstanceUID={s['SeriesInstanceUID']}"))).extractall(d)
    print(pat, s['Modality'], d_, len(os.listdir(d)), flush=True)
