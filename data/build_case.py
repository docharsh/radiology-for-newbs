"""Pack one study for the viewer: build_case.py <case id> [...]
Reads data/cases/<id>.json (hand-written teaching content), writes public/cases/<id>/."""
import glob, gzip, json, os, re, sys
import numpy as np
from volume_io import read_dicom, read_nifti
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIDE={'left':'Left','right':'Right'}
PRETTY={'esophagus':'Oesophagus','autochthon':'erector spinae','atrial_appendage':'atrial appendage','brachiocephalic_trunk':'Brachiocephalic trunk','costal_cartilages':'Costal cartilages','hip':'hip bone','heart':'Heart','portal_vein_and_splenic_vein':'Portal and splenic veins','inferior_vena_cava':'Inferior vena cava','superior_vena_cava':'Superior vena cava','small_bowel':'Small bowel','spinal_cord':'Spinal cord','thyroid_gland':'Thyroid gland','urinary_bladder':'Urinary bladder','pulmonary_vein':'Pulmonary veins','iliac_vena':'iliac vein','iliac_artery':'iliac artery','subclavian_artery':'subclavian artery','common_carotid_artery':'common carotid artery','brachiocephalic_vein':'brachiocephalic vein'}
VESSEL='aorta vena vein artery trunk appendage'.split(); MUSCLE='gluteus autochthon iliopsoas'.split(); BONE='rib vertebra sacrum hip femur humerus scapula clavicula sternum skull costal'.split()
def label(raw):
    g='Vessels' if any(w in raw for w in VESSEL) else 'Muscles' if any(w in raw for w in MUSCLE) else 'Bones' if any(w in raw for w in BONE) else 'Organs'
    if m:=re.match(r'rib_(left|right)_(\d+)',raw):
        n=int(m[2]); return f"{SIDE[m[1]]} {n}{ {1:'st',2:'nd',3:'rd'}.get(n,'th')} rib",g
    if raw.startswith('vertebrae_'): return raw[10:]+' vertebra',g
    if m:=re.match(r'lung_(\w+)_lobe_(left|right)',raw): return f"{SIDE[m[2]]} {m[1]} lobe",g
    if m:=re.match(r'(.+)_(left|right)(?:_(\w))?$',raw):
        b=PRETTY.get(m[1],m[1].replace('_',' ')).replace('clavicula','clavicle'); return f"{SIDE[m[2]]} {b[0].lower()+b[1:]}",g
    p=PRETTY.get(raw,raw.replace('_',' ')); return p[0].upper()+p[1:],g
def pack(path,a):
    with open(path,'wb') as f: f.write(gzip.compress(a.tobytes(),6))
    return os.path.getsize(path)
def build(cid):
    c=json.load(open(f'{ROOT}/data/cases/{cid}.json',encoding='utf8')); src=c.pop('source'); out=f'{ROOT}/public/cases/{cid}'; os.makedirs(out,exist_ok=True)
    vols=[]
    for s in src['series']:
        p=f"{ROOT}/data/raw/{s['path']}"
        if p.endswith('.gz'): v,sp,o,_=read_nifti(p); info={}
        else: v,sp,o,_,info=read_dicom(p)
        if vols: assert v.shape==vols[0].shape and np.allclose(o,o0,atol=.05),'series do not line up'
        else: sp0,o0=sp,o
        vols.append(np.clip(np.rint(v),-1024,3071).astype(np.int16))
    if (st:=src.get('step',1))>1:              # keep every nth slice, each averaged with its neighbours
        n=vols[0].shape[0]//st; vols=[np.rint(v[:n*st].reshape(n,st,*v.shape[1:]).mean(1,dtype=np.float32)).astype(np.int16) for v in vols]; o0=[o0[0],o0[1],o0[2]+(st-1)*sp0[2]/2]; sp0=[sp0[0],sp0[1],sp0[2]*st]
    lab=None; names=[]
    if 'totalseg' in src:
        lab=np.zeros(vols[0].shape,np.uint8)
        for f in sorted(glob.glob(f"{ROOT}/data/raw/totalseg/{src['totalseg']}/segmentations/*.nii.gz")):
            m,_,mo,_=read_nifti(f); m=m>0
            if m.sum()<30: continue
            assert m.shape==lab.shape and np.allclose(mo,o0,atol=.05); i=len(names)+1; n,g=label(os.path.basename(f)[:-7])
            if not re.search(src.get('keep',''),n): continue
            lab[m]=i; names.append({'id':i,'name':n,'group':g})
    if 'labelfile' in src:
        m,_,mo,_=read_nifti(f"{ROOT}/data/labels/{src['labelfile']['path']}"); print('label origin',mo,'ct origin',o0,m.shape)
        assert m.shape==vols[0].shape; lab=np.zeros(m.shape,np.uint8)
        for k,(n,g) in src['labelfile']['names'].items(): lab[m==int(k)]=int(k); names.append({'id':int(k),'name':n,'group':g})
    # Trim: chosen z range, then the box around the body.
    z0,z1=src.get('z',[-1e9,1e9]); zs=o0[2]+np.arange(vols[0].shape[0])*sp0[2]; ki=np.where((zs>=z0)&(zs<=z1))[0]; lo=[0,0,int(ki[0])]; hi=[vols[0].shape[2],vols[0].shape[1],int(ki[-1])+1]
    b=src.get('box')
    if not b:
        body=vols[0][lo[2]:hi[2]]>-400
        from scipy.ndimage import binary_opening,label as cc
        q=binary_opening(body[::4,::2,::2],iterations=2); l,n=cc(q); 
        if n: sz=np.bincount(l.ravel()); sz[0]=0; q=np.isin(l,np.where(sz>sz.max()*.15)[0])
        yy=np.where(q.any((0,2)))[0]*2; xx=np.where(q.any((0,1)))[0]*2; pad=[int(12/sp0[0]),int(12/sp0[1])]
        lo[0],hi[0]=max(0,xx[0]-pad[0]),min(hi[0],xx[-1]+pad[0]); lo[1],hi[1]=max(0,yy[0]-pad[1]),min(hi[1],yy[-1]+pad[1])
    else: lo[0],hi[0],lo[1],hi[1]=b
    cut=lambda a:np.ascontiguousarray(a[lo[2]:hi[2],lo[1]:hi[1],lo[0]:hi[0]])
    c['id']=cid; c['dims']=[int(hi[i]-lo[i]) for i in range(3)]; c['spacing']=sp0; c['origin']=[o0[i]+lo[i]*sp0[i] for i in range(3)]
    c['series']=[{'id':s['id'],'name':s['name'],'preset':s.get('preset'),'file':s['id']+'.bin','bytes':pack(f"{out}/{s['id']}.bin",cut(v))} for s,v in zip(src['series'],vols)]
    if lab is not None:
        L=cut(lab); have=set(np.unique(L)); c['labels']={'file':'labels.bin','bytes':pack(out+'/labels.bin',L),'by':src['labels_by'],'names':[n for n in names if n['id'] in have]}
    G={'F':'Findings','O':'Organs','V':'Vessels','B':'Bones','M':'Muscles'}; c['pins']=[]
    for l in c.setdefault('levels',[]):        # "O:Trachea 8,-162" is group, name, then x,y in mm
        l.setdefault('focus',[])
        for t in filter(None,(t.strip() for t in l.pop('mark','').split(';'))):
            g,n,x,y=re.fullmatch(r'(\w):(.+) (-?[\d.]+),(-?[\d.]+)',t).groups()   # a coronal level gives x,z and keeps its y in 'z'
            c['pins'].append({'name':n,'group':G[g],'p':[float(x),l['z'],float(y)] if l.get('plane')=='coronal' else [float(x),float(y),l['z']]}); l['focus'].append(n)
        a={'coronal':1,'sagittal':0}.get(l.get('plane'),2); assert c['origin'][a]<=l['z']<=c['origin'][a]+c['dims'][a]*sp0[a],l['name']
    c['scan']={'Slices':str(c['dims'][2]),'Slice spacing':f"{sp0[2]:g} mm",'Pixel size':f'{sp0[0]:.2f} mm',**c.get('scan',{})}
    json.dump(c,open(out+'/case.json','w',encoding='utf8'),ensure_ascii=False)
    print(cid,c['dims'],[round(x,2) for x in c['origin']],'z to',round(c['origin'][2]+(c['dims'][2]-1)*sp0[2],1),[round(s['bytes']/1e6) for s in c['series']],'MB',len(names),'labels')
for cid in sys.argv[1:]: build(cid)
order='brain headneck spine thorax abdomen upper lower'.split()
idx=[]
for f in glob.glob(ROOT+'/public/cases/*/case.json'):
    c=json.load(open(f,encoding='utf8')); idx.append({k:c[k] for k in('id','modality','region','title','summary','kind','finding') if k in c})
idx.sort(key=lambda c:(order.index(c['region']),c.get('kind')=='pathology',c['id'])); json.dump(idx,open(ROOT+'/public/cases/index.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
