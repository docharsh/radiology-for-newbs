"""Read a DICOM series or NIfTI file into one HU volume in patient (LPS) space."""
import glob, gzip, os, struct
import numpy as np, pydicom

def read_dicom(folder):
    ds=[pydicom.dcmread(f) for f in glob.glob(os.path.join(folder,'**','*.dcm'),recursive=True)]
    ds=[d for d in ds if 'PixelData' in d and d.get('Modality')=='CT' and 'ImagePositionPatient' in d]
    iop=np.array(ds[0].ImageOrientationPatient,float); n=np.cross(iop[:3],iop[3:])
    ds.sort(key=lambda d:float(np.dot(n,np.array(d.ImagePositionPatient,float))))
    pos=np.array([np.dot(n,np.array(d.ImagePositionPatient,float)) for d in ds]); gap=np.diff(pos)
    keep=[0]+[i+1 for i,g in enumerate(gap) if g>1e-3]; ds=[ds[i] for i in keep]; pos=pos[keep]; gap=np.diff(pos)
    vol=np.empty((len(ds),ds[0].Rows,ds[0].Columns),np.int16)
    for i,d in enumerate(ds):
        vol[i]=np.clip(np.rint(d.pixel_array.astype(np.float32)*float(d.get('RescaleSlope',1))+float(d.get('RescaleIntercept',0))),-1024,3071)
    ps=[float(v) for v in ds[0].PixelSpacing]; h=ds[0]
    info={k:str(h.get(k,'')) for k in('Manufacturer','ManufacturerModelName','KVP','ConvolutionKernel','SliceThickness','ContrastBolusAgent','PatientAge','PatientSex','StudyDescription','SeriesDescription','PatientPosition')}
    info['gaps']=[round(float(gap.min()),3),round(float(gap.max()),3)]; info['iop']=iop.round(4).tolist()
    # Rearrange to one fixed layout: x to patient left, y to back, z to head.
    sp=[ps[1],ps[0],float(np.median(gap))]; o=[float(v) for v in ds[0].ImagePositionPatient]; D=[iop[:3],iop[3:],n]
    info['gantry_tilt']=float(max(abs(abs(D[r][r])-1) for r in range(3)))
    for r in range(3):
        assert abs(abs(D[r][r])-1)<1e-3,'not an axial series'
        if D[r][r]<0: vol=np.flip(vol,2-r); o[r]-=sp[r]*(vol.shape[2-r]-1)
    return vol,sp,o,[1,0,0,0,1,0,0,0,1],info

def read_nifti(path):
    """Returns the volume reoriented so x runs to patient left, y to back, z to head."""
    b=gzip.open(path,'rb').read(); e='<'; dim=struct.unpack(e+'8h',b[40:56]); dt=struct.unpack(e+'h',b[70:72])[0]
    off=int(struct.unpack(e+'f',b[108:112])[0]); slope,inter=struct.unpack(e+'2f',b[112:120])
    t={2:np.uint8,4:np.int16,8:np.int32,16:np.float32,64:np.float64,256:np.int8,512:np.uint16}[dt]
    a=np.frombuffer(b,t,count=dim[1]*dim[2]*dim[3],offset=off).reshape(dim[3],dim[2],dim[1])
    if slope not in(0,1) or inter: a=a*(slope or 1)+inter
    assert struct.unpack(e+'h',b[254:256])[0]>0,'no sform'
    A=np.array(struct.unpack(e+'12f',b[280:328])).reshape(3,4); A[:2]*=-1          # RAS to LPS
    M=A[:,:3]; o=A[:,3].copy(); ax=[int(np.argmax(abs(M[r]))) for r in range(3)]; assert sorted(ax)==[0,1,2],'oblique'
    assert abs(M).sum()-sum(abs(M[r,ax[r]]) for r in range(3))<1e-2,'oblique affine'
    v=a.transpose([2-ax[2],2-ax[1],2-ax[0]]); sp=[]
    for r in range(3):
        s=M[r,ax[r]]; sp.append(abs(float(s)))
        if s<0: v=np.flip(v,2-r); o[r]+=s*(dim[1+ax[r]]-1)
    return v,sp,[float(x) for x in o],[1,0,0,0,1,0,0,0,1]
