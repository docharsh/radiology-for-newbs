"""Download the chosen photographs from the public Imaging Data Commons bucket. Needs heads.json (slice position to file)."""
import sys,json,os,subprocess,concurrent.futures as F; from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); from photo_picks import PICKS
H=json.load(open(sys.argv[1])); out=Path(__file__).parent/'raw/vhf-photos'; todo={}
for z in sorted({z for v in PICKS.values() for z in v}): h=min(H,key=lambda h:abs(-h['pos'][2]-z)); todo[z]=h
def go(i):
    z,h=i; p=out/f'{z}.dcm'
    if not p.exists() or p.stat().st_size!=h['s']: subprocess.run(['curl','-sSf','--retry','4','-o',str(p),'https://idc-open-data.s3.amazonaws.com/'+h['k']],check=True)
    return p.stat().st_size==h['s'],abs(-h['pos'][2]-z)
with F.ThreadPoolExecutor(8) as ex: R=list(ex.map(go,todo.items()))
print(len(R),'photos, all complete:',all(r[0] for r in R),'furthest from asked level',max(r[1] for r in R),'mm,',sum(p.stat().st_size for p in out.glob('*.dcm'))//10**6,'MB')
