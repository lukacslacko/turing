"""genevaplay.py : same question as starplay.py for the 8-slot Geneva of the belt. The wheel may sit off centre by R (play in its bushing and of the driver on its axle)
and be off in angle. While the pin is in a slot the lock disc must never be what stops the wheel."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from multiprocessing import Pool
from params import *; from shapes import *; import p_drive as dr, numpy as np
R=float(sys.argv[1]) if len(sys.argv)>1 else .35; ST=.1; OF=[(0,0)]+[(R*cos(k*pi/6),R*sin(k*pi/6)) for k in range(12)]; AA=np.arange(-4,4.01,ST)
def runs(ok):
    k=[i for i in range(len(AA)) if ok[i]]
    if not k: return None
    j=min(k,key=lambda i:abs(AA[i])); a=b=j
    while a-1 in k: a-=1
    while b+1 in k: b+=1
    return AA[a],AA[b]
def one(d):
    rp,rw,lock,depth=dr.geneva_geom(); phi=T_BELT+d if 'T_BELT' in globals() else dr.T_BELT+d
    W=dr.geneva_wheel(); LK=mov(rot(dr.geneva_lock(),dr.G_PIN0-phi),YG,ZG); a=radians(dr.G_PIN0-phi); pin=circ(dr.GP/2,YG+rp*cos(a),ZG+rp*sin(a)); o_=[]
    for o in OF:
        SS=[mov(rot(W,dr.geneva_wheel_angle(phi)+x),YD+o[0],ZD+o[1]) for x in AA]
        P=[s.intersection(pin).area<.004 for s in SS]; D=[s.intersection(LK).area<.004 for s in SS]; o_.append((o,runs(P),runs(D),runs([x and y for x,y in zip(P,D)])))
    return d,o_
if __name__=='__main__':
    lim=90-180/NDRUM; print('pin engaged within +/- %.1f deg'%lim); w={}
    with Pool(10) as p:
        for d,o_ in p.map(one,[float(x) for x in np.arange(-78,78.1,3.)]):
            m=9; c=9
            for o,P,D,C in o_:
                c=min(c,-1 if C is None else C[1]-C[0])
                if P is None: continue
                m=min(m,-9 if D is None else min(P[0]-D[0] if D[0]>-3.9 else 9,D[1]-P[1] if D[1]<3.9 else 9))
            w[d]=(m,c)
    print('room of the lock beyond the pin (deg):',' '.join('%d:%.1f'%(d,x[0]) for d,x in w.items() if abs(d)<=lim)); print('common play (deg):',' '.join('%d:%.1f'%(d,x[1]) for d,x in w.items()))
