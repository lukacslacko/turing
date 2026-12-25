"""How far is the edge of the printed area from the outline of the design? Point by point along the outlines of every kind of part, on seven
layers above the first one. "Plain edges" leaves out corners and walls that are too thin for a full line. gdist.py [plate numbers]"""
import sys,json,glob,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/cad',ROOT+'/sim']
import numpy as np, shapely, gcheck as g, plates as pl
from shapely.geometry import Polygon
from multiprocessing import Pool
def one(a):
    i,P,f=a
    if not pl.PARTS: pl.layout()
    L=g.parse(f); zs=np.array(sorted(L)); out=[]; seen=set(); B=[pl.placed(*q).bounding_box() for q in P['put']]; lo=np.min([b[:3] for b in B],0); hi=np.max([b[3:] for b in B],0)
    A=np.vstack(list(L.values())); w2=A[:,4]/2; off=[(min((A[:,k]-w2).min(),(A[:,k+2]-w2).min())+max((A[:,k]+w2).max(),(A[:,k+2]+w2).max())-lo[k]-hi[k])/2 for k in(0,1)]          # nozzle offset of the printer
    for q,b in zip(P['put'],B):
        if q[0] in seen: continue
        seen.add(q[0]); s=pl.placed(*q); lay=[z for z in zs if .25<z<=b[5]+.05]
        for z in [lay[int(k)] for k in np.unique(np.linspace(0,len(lay)-1,7).astype(int))]:
            v=L[z].copy(); v[:,[0,2]]-=off[0]; v[:,[1,3]]-=off[1]; v=v[(np.minimum(v[:,0],v[:,2])<b[3]+1)&(np.maximum(v[:,0],v[:,2])>b[0]-1)&(np.minimum(v[:,1],v[:,3])<b[4]+1)&(np.maximum(v[:,1],v[:,3])>b[1]-1)]
            if not len(v): continue
            Pr=shapely.union_all(shapely.buffer(shapely.linestrings(v[:,:4].reshape(-1,2,2)),v[:,4]/2,quad_segs=6)); M=None
            for r in s.slice(float(z)-.1).to_polygons(): p=Polygon(r).buffer(0); M=p if M is None else M.symmetric_difference(p)
            if M is None or M.is_empty: continue
            E=M.boundary; pts=np.concatenate([shapely.line_interpolate_point(e,np.arange(0,e.length,.25)) for e in getattr(E,'geoms',[E])]); thin=shapely.distance(pts,Pr); plain=shapely.distance(pts,shapely.buffer(M,-.45))<.47
            X=Pr.difference(M); fat=max([float(shapely.distance(shapely.points(np.array(e.exterior.coords)),M).max()) for e in getattr(X,'geoms',[X]) if not e.is_empty and e.geom_type=='Polygon'] or [0.])
            out.append((i,q[0],round(float(z),2),float(thin[plain].max()) if plain.any() else 0.,float(thin.max()),fat,int(plain.sum()),int((thin[plain]>.05).sum())))
    return out
if __name__=='__main__':
    pl.layout(); L_=json.load(open(ROOT+'/out/layout.json')); w=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else range(len(L_)); J=[(i,L_[i],glob.glob(ROOT+'/out/plates/%02d_*.3mf'%i)[0]) for i in w]
    with Pool(8) as p: Q=[r for o in p.imap_unordered(one,J,chunksize=1) for r in o]
    n=sum(r[6] for r in Q); print(len(Q),'layers,',n,'points on plain edges, %.2f %% of them within .05 mm'%(100-100*sum(r[7] for r in Q)/n))
    for t,k in(('too thin on plain edges, mm:',3),('too thin at corners and thin walls:',4),('too fat:',5)): print(t,[(r[0],r[1],r[2],round(r[k],2)) for r in sorted(Q,key=lambda r:-r[k])[:6]])
