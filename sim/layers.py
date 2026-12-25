"""lists every flat face that does not lie on a 0.2 mm layer (print pose)"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, machine as mc
from solid import *; from reg import PARTS
mc.build(); n=0
for k,p in PARTS.items():
    v,f=mesh(p['solid']); a=v[f]; c=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); A=np.linalg.norm(c,axis=1)/2; nz=c[:,2]/(2*A+1e-12); m=np.abs(nz)>.9999; z=np.round(a[m][:,:,2].mean(1),2); out={}
    for zz,aa,s in zip(z,A[m],nz[m]): out[(float(zz),'top' if s>0 else 'under')]=out.get((float(zz),'top' if s>0 else 'under'),0)+aa
    bad=[(q,round(float(w),1)) for q,w in sorted(out.items()) if w>1.5 and abs(q[0]/.2-round(q[0]/.2))>.12]
    if bad: n+=1; print('%-18s'%k,', '.join('%.2f %s (%.0f mm2)'%(q[0],q[1],w) for q,w in bad))
print(n,'parts with off-layer faces of',len(PARTS))
