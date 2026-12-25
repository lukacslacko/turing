"""Does the G-code really contain what was designed? Compares the printed lines with the model's cross section at several heights of every part.
gcheck.py [plate numbers]   missing = outline areas without plastic, extra = plastic outside of the outline"""
import sys,re,zipfile,json,glob,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, shapely
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from multiprocessing import Pool
OUT=ROOT+'/out'
def parse(f):
    z=zipfile.ZipFile(f); g=z.read('Metadata/plate_1.gcode').decode(); L={}; x=y=0.; zz=0.; w=.42; feat=''; h=None
    for l in g.splitlines():
        if l.startswith('; FEATURE:'): feat=l[10:].strip(); continue
        if l.startswith('; LINE_WIDTH:'): w=float(l.split(':')[1]); continue
        if l.startswith('; Z_HEIGHT:'): zz=round(float(l.split(':')[1]),3); continue
        if l[:3] in('G1 ','G2 ','G3 ','G0 '):
            q=dict((c,float(v)) for c,v in re.findall(r'([XYZEIJ])(-?\d*\.?\d+)',l)); nx,ny=q.get('X',x),q.get('Y',y)
            if q.get('E',0)>0 and (nx!=x or ny!=y) and feat not in('Skirt','Brim','Prime tower','Custom',''):
                if l[1] in'23':
                    cx,cy=x+q.get('I',0),y+q.get('J',0); r=np.hypot(x-cx,y-cy); a0=np.arctan2(y-cy,x-cx); a1=np.arctan2(ny-cy,nx-cx); d=(a0-a1)%(2*np.pi) if l[1]=='2' else (a1-a0)%(2*np.pi); d=d or 2*np.pi; n=max(2,int(d*r/.4)); t=a0+np.linspace(0,1,n+1)*(d if l[1]=='3' else -d); px,py=cx+r*np.cos(t),cy+r*np.sin(t)
                    for i in range(n): L.setdefault(zz,[]).append((px[i],py[i],px[i+1],py[i+1],w))
                else: L.setdefault(zz,[]).append((x,y,nx,ny,w))
            x,y=nx,ny
    return {k:np.array(v) for k,v in L.items()}
def one(a):
    import manifold3d as m3, trimesh
    i,f,parts=a; L=parse(f); zs=np.array(sorted(L)); out=[]; seen={}
    # the slicer moves the whole plate a little: line up the outlines first
    B=np.array([trimesh.load(q).bounds for q in parts]); lo=B[:,0].min(0); hi=B[:,1].max(0); A=np.vstack(list(L.values())); w2=A[:,4]/2
    gx=[min((A[:,0]-w2).min(),(A[:,2]-w2).min()),max((A[:,0]+w2).max(),(A[:,2]+w2).max())]; gy=[min((A[:,1]-w2).min(),(A[:,3]-w2).min()),max((A[:,1]+w2).max(),(A[:,3]+w2).max())]
    off=np.array([(gx[0]+gx[1]-lo[0]-hi[0])/2,(gy[0]+gy[1]-lo[1]-hi[1])/2]); print('plate',i,'offset',off.round(2),'size error',round(gx[1]-gx[0]-(hi[0]-lo[0]),2),round(gy[1]-gy[0]-(hi[1]-lo[1]),2),flush=True)
    for v in L.values(): v[:,[0,2]]-=off[0]; v[:,[1,3]]-=off[1]
    for stl in parts:
        nm=re.sub(r'_\d+\.stl$','',stl.split('/')[-1]); seen[nm]=seen.get(nm,0)+1
        if seen[nm]>1: continue
        t=trimesh.load(stl); s=m3.Manifold(m3.Mesh(np.array(t.vertices,np.float32),np.array(t.faces,np.uint32))); b=t.bounds; lay=zs[(zs>.05)&(zs<=b[1][2]+.05)]; n=len(lay)
        pick=sorted(set([0,1,2,3]+[int(v) for v in np.linspace(4,max(4,n-1),9)])&set(range(n))); wm=we=0; am=ae=None
        for k in pick:
            z=lay[k]; S=L[z]; q=S[(np.minimum(S[:,0],S[:,2])<b[1][0]+1)&(np.maximum(S[:,0],S[:,2])>b[0][0]-1)&(np.minimum(S[:,1],S[:,3])<b[1][1]+1)&(np.maximum(S[:,1],S[:,3])>b[0][1]-1)]
            if not len(q): out.append((i,nm,round(float(z),2),'NOTHING PRINTED',0)); continue
            lines=shapely.linestrings(q[:,:4].reshape(-1,2,2)); P=shapely.union_all(shapely.buffer(lines,q[:,4]/2+.02,quad_segs=3))
            c=s.slice(float(z)-.1).to_polygons(); M=None
            for r in c: p_=Polygon(r).buffer(0); M=p_ if M is None else M.symmetric_difference(p_)
            if M is None: continue
            rim=M.difference(M.buffer(-.5)); miss=rim.difference(P).buffer(-.12).buffer(.12); ex=P.difference(M).buffer(-.12).buffer(.12)
            if miss.area>wm: wm,am=miss.area,(round(float(z),2),[round(float(v),1) for v in np.array(max(getattr(miss,'geoms',[miss]),key=lambda g:g.area).centroid.coords[0])-b[0][:2]])
            if ex.area>we: we,ae=ex.area,(round(float(z),2),[round(float(v),1) for v in np.array(max(getattr(ex,'geoms',[ex]),key=lambda g:g.area).centroid.coords[0])-b[0][:2]])
        out.append((i,nm,round(wm,2),am,round(we,2),ae))
    return out
if __name__=='__main__':
    L_=json.load(open(OUT+'/layout.json')); w=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else range(len(L_))
    import plates as pl; pl.layout()          # registers the parts
    J=[(i,glob.glob(OUT+'/plates/%02d_*.3mf'%i)[0],sorted(pl.stls(i,L_[i],'check')[1])) for i in w]
    with Pool(6) as p:
        for r in p.imap_unordered(one,J,chunksize=1):
            for q in r: print(*q,flush=True)
