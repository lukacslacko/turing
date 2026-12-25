"""Star of the tape mover. For every drum angle d and every off-centre position of the star (play on its rod) this finds
  A_pin  = the star angles the drive pin allows,  A_drum = the star angles the lock drum allows.
While the pin is well inside a slot the drum must never be what stops the star (A_pin inside A_drum), otherwise pin and drum can wedge it.
At the hand-over (pin just entering or leaving) both may touch, but some common angle must always be left.   starplay.py [play] [clear RPLAY]"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from multiprocessing import Pool
from mover import *
import mover
R=float(sys.argv[1]) if len(sys.argv)>1 else .25; ST=.15
OF=[(0,0)]+[(R*cos(k*pi/6),R*sin(k*pi/6)) for k in range(12)]; AA=np.arange(-6,6.01,ST)
def runs(ok):
    """the allowed interval nearest to 0"""
    k=[i for i in range(len(AA)) if ok[i]]
    if not k: return None
    j=min(k,key=lambda i:abs(AA[i])); a=b=j
    while a-1 in k: a-=1
    while b+1 in k: b+=1
    return AA[a],AA[b]
def one(v):
    d,kw=v; st=star(); B=rot(drum(**kw),d); pin=circ(PD/2,RPIN*cos(radians(d)),RPIN*sin(radians(d))); o_=[]
    for o in OF:
        SS=[mov(rot(st,45-float(star_angle(d))+a),CT+o[0],o[1]) for a in AA]
        P=[s.intersection(pin).area<.004 for s in SS]; D=[s.intersection(B).area<.004 for s in SS]; o_.append((o,runs(P),runs(D),runs([x and y for x,y in zip(P,D)])))
    return d,o_
def rep(nm,kw,p):
    w={}; lock=[]
    for d,o_ in p.map(one,[(float(d),kw) for d in np.r_[np.arange(-60,-48,3.),np.arange(-48,48.1,2.),np.arange(51,61,3.)]]):
        m=9; c=9
        for o,P,D,C in o_:
            if P is None: continue
            c=min(c,-1 if C is None else C[1]-C[0])
            m=min(m,-9 if D is None else min(P[0]-D[0] if D[0]>-5.9 else 9,D[1]-P[1] if D[1]<5.9 else 9))
        w[d]=(m,c)
    print(nm); print('  room of the drum beyond the pin (deg):',' '.join('%d:%.1f'%(d,x[0]) for d,x in w.items() if abs(d)<=44)); print('  common play at the hand-over (deg):   ',' '.join('%d:%.1f'%(d,x[1]) for d,x in w.items() if abs(d)>=36))
if __name__=='__main__':
    with Pool(10) as p:
        rep('now',dict(),p)
