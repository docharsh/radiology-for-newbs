# Download chosen TCIA series as DICOM (approved by Harsh 2026-12-13): fetch_tcia.py <collection> <patient> [modalities]
# LIDC-IDRI CC BY 3.0; HCC-TACE-Seg and C4KC-KiTS CC BY 4.0.
import io, json, os, sys, urllib.request, zipfile
B = 'https://services.cancerimagingarchive.net/nbia-api/services/v1'
UA = {'User-Agent': 'dataset-search-script/1.0'}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'tcia')
col, pat = sys.argv[1], sys.argv[2]; mods = sys.argv[3].split(',') if len(sys.argv) > 3 else None
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600).read()
S = json.loads(get(f'{B}/getSeries?Collection={col}&PatientID={pat}'))
for s in S:
    if mods and s['Modality'] not in mods: continue
    d = os.path.join(OUT, col, pat, f"{s['Modality']}_{(s.get('SeriesDescription') or 'none').replace('/', '-').replace(':', '')[:40]}_{s['SeriesInstanceUID'][-8:]}")
    if os.path.isdir(d) and os.listdir(d): continue
    os.makedirs(d, exist_ok=True)
    zipfile.ZipFile(io.BytesIO(get(f"{B}/getImage?SeriesInstanceUID={s['SeriesInstanceUID']}"))).extractall(d)
    print(pat, s['Modality'], s.get('SeriesDescription'), len(os.listdir(d)), flush=True)
