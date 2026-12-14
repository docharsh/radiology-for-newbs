"""Slices with a millimetre grid, for placing labels: grid.py <case> <plane a|c|s> <series> <L> <W> <mm ...> -> out.png
Set ZOOM='x0,x1,y0,y1' in mm to enlarge one area, AVG for slab thickness in mm."""
import sys,json,gzip,os,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out,cid,pl,ser,L,W=sys.argv[1:7]; L,W=float(L),float(W); pos=[float(x) for x in sys.argv[7:]]
c=json.load(open(f'{R}/public/cases/{cid}/case.json',encoding='utf8')); X,Y,Z=c['dims']; o,s=c['origin'],c['spacing']
v=np.frombuffer(gzip.open(f'{R}/public/cases/{cid}/{ser}.bin').read(),np.int16).reshape(Z,Y,X)
a={'s':0,'c':1,'a':2}[pl]; u=1 if a==0 else 0; w=1 if a==2 else 2; avg=float(os.environ.get('AVG',3)); S=int(os.environ.get('PX',760)); ims=[]
for p in pos:
    k=int(round((p-o[a])/s[a])); n=max(0,int(avg/s[a]/2)); ix=[slice(None)]*3; ix[2-a]=slice(max(0,k-n),k+n+1); m=v[tuple(ix)].astype(np.float32).mean(2-a)
    g=float(os.environ.get('SM',0)); m=gaussian_filter(m,g) if g else m
    z=os.environ.get('ZOOM'); u0,u1,w0,w1=[float(t) for t in z.split(',')] if z else (o[u],o[u]+m.shape[1]*s[u],o[w],o[w]+m.shape[0]*s[w])
    i=lambda t,q,N:int(np.clip(round((t-o[q])/s[q]),0,N)); m=m[i(w0,w,m.shape[0]):i(w1,w,m.shape[0]),i(u0,u,m.shape[1]):i(u1,u,m.shape[1])]
    if w==2: m=m[::-1]
    f=S/max(u1-u0,w1-w0); im=Image.fromarray((np.clip((m-(L-W/2))/W,0,1)*255).astype(np.uint8)).resize((int((u1-u0)*f),int((w1-w0)*f)),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im)
    st=10 if max(u1-u0,w1-w0)<160 else 20
    for t in range(int(np.ceil(u0/st))*st,int(u1)+1,st): q=(t-u0)*f; d.line([(q,0),(q,im.height)],fill=(0,110,130) if t%50 else (190,140,0)); d.text((q+1,0),str(t),fill=(255,230,0))
    for t in range(int(np.ceil(w0/st))*st,int(w1)+1,st): q=(w1-t)*f if w==2 else (t-w0)*f; d.line([(0,q),(im.width,q)],fill=(0,110,130) if t%50 else (190,140,0)); d.text((1,q+1),str(t),fill=(255,230,0))
    d.text((im.width//2,im.height-12),f'{pl}={p}',fill=(255,120,255)); ims.append(im)
r=Image.new('RGB',(sum(i.width for i in ims)+6*len(ims),max(i.height for i in ims))); x=0
for i in ims: r.paste(i,(x,0)); x+=i.width+6
r.save(out); print(r.size)
