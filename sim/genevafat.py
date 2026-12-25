"""The belt's Geneva wheel with all outlines 0.1 mm too thin, exact, 0.1 and 0.14 mm too fat, 768 runs. Model: genevaphys.py. Peaks as in genevareal.py."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim'); sys.path.insert(0,ROOT+'/cad')
import p_drive as dr, genevaphys as G, numpy as np
from multiprocessing import Pool
W0,L0=dr.geneva_wheel,dr.geneva_lock
fr=lambda mu: mu*362
def one(v):
    fat,a=v
    if not hasattr(dr,'_w'): dr._w=W0(); dr._l=L0()
    dr.geneva_wheel=lambda: dr._w.buffer(fat); dr.geneva_lock=lambda rel=None: dr._l.buffer(fat)
    return fat,G.run(a)
if __name__=='__main__':
    J=[(fat,(mu,rps,R,round(k*fr(mu),1),s,tq)) for fat in(0.,.1,.14,-.1) for mu in(.35,.5) for rps in(.4,1.3) for R in(.1,.3,.5) for k in(.35,1.) for tq in(41.,-41.) for s in((0,0),(6,0),(-6,0),(0,-10))]; T={}; print(len(J),'runs')
    with Pool(10) as p:
        for fat,r in p.imap_unordered(one,J,chunksize=4): T.setdefault((fat,r[0][0]),[]).append(r)
    for k in sorted(T): v=sorted(T[k],key=lambda r:-r[1]); print('outlines %+.2f mm, mu %.2f'%k,'over 5000: %d of %d'%(sum(r[1]>5000 for r in v),len(v)),'peaks',[(r[1],r[2]) for r in v[:5]],'median',v[len(v)//2][1],'wheel angle error %.2f..%.2f'%(min(r[3] for r in v),max(r[4] for r in v)))
