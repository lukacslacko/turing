"""The belt's Geneva wheel with the friction and the weight of the real belt, 576 runs with different friction, speed and play. Model: genevaphys.py.
Peaks are the highest torque over 2 ms in N mm, and the crank angle. The two jams that genevafat.py finds at +0.14 mm go above 45,000. Short knocks stay below 6,000, and below 2,100 when averaged over 5 degrees of crank."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim'); sys.path.insert(0,ROOT+'/cad')
from genevaphys import *
# friction that holds the belt: brake washers 2 x 56 mu + weight in the bearings (12 N x 10 mm x mu) + links sliding in the groove (5 N x 26 mm x mu); weight that can push: 41 N mm at most (four loaded bars against four empty ones)
fr=lambda mu: mu*(112+120+130)
if __name__=='__main__':
    J=[(mu,rps,R,round(k*fr(mu),1),s,tq) for mu in(.2,.35,.5,.65) for rps in(.4,1.,1.5) for R in(.2,.4,.6) for k in(.35,1.) for tq in(41.,-41.) for s in((0,0),(6,0),(-6,0),(0,-10))]; T={}; print(len(J),'runs')
    with Pool(10) as p:
        for r in p.imap_unordered(run,J,chunksize=2): T.setdefault((r[0][0],r[0][1]),[]).append(r)
    for k in sorted(T): v=sorted(T[k],key=lambda r:-r[1]); print('mu %.2f %.1f turns/s'%k,'over 5000: %d of %d'%(sum(r[1]>5000 for r in v),len(v)),'peaks',[(r[1],r[2]) for r in v[:4]],'median',v[len(v)//2][1],'wheel angle error %.2f..%.2f'%(min(r[3] for r in v),max(r[4] for r in v)),[r[0] for r in v if r[1]>5000][:2])
