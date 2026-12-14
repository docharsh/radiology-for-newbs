# list a remote zip by reading only its index
import sys,io,zipfile,urllib.request,time
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u; s.p=0; r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'dataset-search-script/1.0','Range':'bytes=0-0'}),timeout=60); s.n=int(r.headers['Content-Range'].split('/')[-1]); s.used=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def readinto(s,b):
        if s.p>=s.n: return 0
        e=min(s.n,s.p+len(b))-1
        for k in range(6):
            try: d=urllib.request.urlopen(urllib.request.Request(s.u,headers={'User-Agent':'dataset-search-script/1.0','Range':f'bytes={s.p}-{e}'}),timeout=120).read(); break
            except Exception:
                if k==5: raise
                time.sleep(3*(k+1))
        b[:len(d)]=d; s.p+=len(d); s.used+=len(d); return len(d)
if __name__=='__main__':
    r=R(sys.argv[1]); z=zipfile.ZipFile(io.BufferedReader(r,1<<18)); L=z.infolist(); print('total',round(r.n/1e6),'MB, files',len(L),'index read KB',r.used//1000)
    from collections import Counter
    d=int(sys.argv[2]); c=Counter(); n=Counter()
    for i in L:
        k='/'.join(i.filename.split('/')[:d]); c[k]+=i.compress_size; n[k]+=1
    for k in sorted(c)[:int(sys.argv[3])]: print(k,n[k],round(c[k]/1e6,1))
