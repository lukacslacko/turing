"""slicetest.py <plate number> [seconds]: slices every part of a plate on its own, with a time limit, to find the one that hangs or upsets the slicer. Run plates.py slice <plate number> first"""
import sys,os,glob,subprocess,shutil,time; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from multiprocessing.pool import ThreadPool
import bambu
def one(f):
    d=f[:-4]+'_alone'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); t=time.time(); g=os.path.dirname(f)+'/cfg/'
    a=[bambu.APP,'--load-settings',g+'machine.json;'+g+'process.json','--load-filaments',g+'filament.json','--curr-bed-type','Textured PEI Plate','--arrange','0','--orient','0','--ensure-on-bed','--allow-newer-file','--slice','0','--debug','2','--export-3mf','x.3mf','--outputdir',d,f]
    try: r=subprocess.run(a,capture_output=True,text=True,timeout=LIM); m=[q[q.index(']   ')+4 if ']   ' in q else 0:] for q in (r.stdout+r.stderr).splitlines() if 'oronoi' in q]; s='ok' if os.path.exists(d+'/x.3mf') else 'FAILED'
    except subprocess.TimeoutExpired: s='HANGS'; m=[]
    shutil.rmtree(d,ignore_errors=True); return os.path.basename(f),s,round(time.time()-t),m[:2]
if __name__=='__main__':
    LIM=float(sys.argv[2]) if len(sys.argv)>2 else 60; F=sorted(glob.glob(ROOT+'/out/tmp/%02d/*.stl'%int(sys.argv[1]))); names=sys.argv[3].split(',') if len(sys.argv)>3 else None
    F=[f for f in F if not names or any(os.path.basename(f).startswith(n) for n in names)]
    with ThreadPool(6) as p:
        for r in p.imap_unordered(one,F): print(*r,flush=True) if r[1]!='ok' or r[3] else None
    print('parts',len(F))
