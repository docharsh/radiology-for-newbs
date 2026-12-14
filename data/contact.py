"""Contact sheet for checking a study: contact.py <dicom folder|ct.nii.gz> <out.png> [WL WW]"""
import sys; import numpy as np; from PIL import Image
from volume_io import *
p,out=sys.argv[1:3]; L,W=(float(v) for v in (sys.argv[3:5] or (40,400)))
if p.endswith('.gz'): v,sp,o,d=read_nifti(p); info={}
else: v,sp,o,d,info=read_dicom(p)
print(v.shape,[round(s,3) for s in sp],'HU',v.min(),v.max(),info)
g=lambda a:(np.clip((a.astype(np.float32)-(L-W/2))/W,0,1)*255).astype(np.uint8)
def fit(a,sx,sy,S=300):
    im=Image.fromarray(g(a)); w,h=a.shape[1]*sx,a.shape[0]*sy; k=S/max(w,h); im=im.resize((max(1,int(w*k)),max(1,int(h*k)))); c=Image.new('L',(S,S)); c.paste(im,((S-im.width)//2,(S-im.height)//2)); return c
Z=v.shape[0]; t=[fit(v[int((i+.5)*Z/10)][:, :],sp[0],sp[1]) for i in reversed(range(10))]
body=v>-300; yy=int(np.median(np.where(body)[1])); xx=int(np.median(np.where(body)[2]))
t+=[fit(v[::-1,yy,:],sp[0],sp[2]),fit(v[::-1,:,xx],sp[1],sp[2])]
s=Image.new('L',(1200,900)); [s.paste(x,(i%4*300,i//4*300)) for i,x in enumerate(t)]; s.save(out)
