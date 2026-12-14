"""Crop the chosen photographs and save them as web images beside each case. Adds public/cases/<case>/photos/*.jpg."""
import sys,json,io; from pathlib import Path; import numpy as np, pydicom; from PIL import Image; from scipy import ndimage as ni
sys.path.insert(0,str(Path(__file__).parent)); from photo_picks import PICKS
R=Path(__file__).parent; OUT=R.parent/'public/cases'; MM=1/3
TORSO={'ct-thorax','ct-abdomen','ct-trunk'}
# spine photographs are cut to 150 mm around the canal; centre in pixels of the upright photograph
def photo(z):
    d=pydicom.dcmread(R/f'raw/vhf-photos/{z}.dcm'); a=np.frombuffer(d.PixelData,np.uint8)[:3*d.Rows*d.Columns].reshape(3,d.Rows,d.Columns).transpose(1,2,0)
    return a[::-1]   # stored face down; turned so the front is at the top and the donor's right is on the left
def tissue(a):
    s=a[::4,::4].astype(int); m=(s[...,0]>s[...,2]+12)&(s[...,0]>55); m[:, :60]=0; m[:,475:]=0
    m=ni.binary_opening(m,iterations=2); m=ni.binary_fill_holes(ni.binary_closing(m,iterations=3)); L,n=ni.label(m); sz=ni.sum(m,L,range(1,n+1)); return L,sz
def box(c,z,a):
    L,sz=tissue(a); objs=ni.find_objects(L); order=np.argsort(sz)[::-1]
    if c=='ct-hand': ids=[max((i for i in order[:6] if sz[i]>150),key=lambda i:objs[i][1].stop)]
    elif c in TORSO: ids=[order[0]]
    else: ids=[i for i in order if sz[i]>max(600,sz[order[0]]*.05)]
    y0=min(objs[i][0].start for i in ids); y1=max(objs[i][0].stop for i in ids); x0=min(objs[i][1].start for i in ids); x1=max(objs[i][1].stop for i in ids)
    p=8; return [max(0,(x0-p)*4),max(0,(y0-p)*4),min(2048,(x1+p)*4),min(1216,(y1+p)*4)]
BOX=json.loads((R/'photo_boxes.json').read_text()) if (R/'photo_boxes.json').exists() else {}
if __name__=='__main__':
    only=sys.argv[1:]; tot=0
    for c,zs in PICKS.items():
        if only and c not in only: continue
        (OUT/c/'photos').mkdir(exist_ok=True)
        for z in zs:
            a=photo(z); b=BOX.get(f'{c}/{z}') or box(c,z,a); im=Image.fromarray(a[b[1]:b[3],b[0]:b[2]].copy()); f=OUT/c/'photos'/f'{z}.jpg'; im.save(f,quality=88,optimize=True); tot+=f.stat().st_size; print(c,z,b,im.size)
    print(tot//1024,'KB')
