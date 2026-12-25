"""REV F. Full DOWN stroke of one bar: teeth of the test key against the nose, write key against the arm, for every key pair, lever
position, sideways error dx, starting angle error and error in y (which changes how early the teeth are clear of the nose).
Kinematic contact tracking in the (x,z) plane. The way back up is checked by the 3D sweep and the physics runs."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from cell import *
from multiprocessing import Pool
arm=U(lever_arm(),lever_tail()).intersection(rect(-20,6,20,60)); ns=nose()
ALLOW=((-1,),(0,),(1,),(-1,0),(0,1),(-1,1),(-1,0,1)); WK={t:write_key(t) for t in(-1,0,1)}; WK[None]=None
TK={(a,dy):(test_teeth(a,dy*tan(radians(BEV))) if len(a)<3 else None) for a in ALLOW for dy in(-2.5,0,1.3,2.5)}
def area(g,k,dx,d,th): return 0. if k is None else mov(k,dx,ZU-d).intersection(put(g,th)).area
def run(args):
    al,t,p,dx,err,dy=args; th=p*TH+err; first=None; tk,wk=TK[al,dy],WK[t]
    for d in np.arange(0,DIP+.001,.2):
        if area(ns,tk,dx,d,th)>.004 and first is None: return (args,'block',d,None)
        if area(arm,wk,dx,d,th)>.004:
            if first is None: first=d
            for q in np.arange(.05,4,.05):
                if area(arm,wk,dx,d,th+q)<=.004: th+=q; break
                if area(arm,wk,dx,d,th-q)<=.004: th-=q; break
            else: return (args,'JAM write',d,first)
            if abs(th)>STOP+.8: return (args,'over the stop',d,first)
            if area(ns,tk,dx,d,th)>.004: return (args,'NOSE HITS TEST KEY',d,first)
    seat=min((-1,0,1),key=lambda s:abs(th-s*TH)); off=(th-seat*TH)*pi/180*L; want=p if t is None else t
    return (args,'ok' if seat==want and abs(off)<1.65 else 'WRONG %d'%seat,round(off,2),first)
if __name__=='__main__':
    D=(-1.3,0,1.3); A=(-1.2,0,1.2); Y=(-2.5,0,1.3,2.5)
    jobs=[(a,t,p,dx,e,dy) for a in ALLOW for t in(-1,0,1,None) for p in(-1,0,1) for dx in D for e in A for dy in Y]
    with Pool(9) as P_: R=P_.map(run,jobs,chunksize=8)
    bad=[]; miss=[]; first=[]; left=[]
    for (a,t,p,dx,e,dy),res,x,f in R:
        if p in a:
            if res!='ok': bad.append(((a,t,p,dx,e,dy),res,x))
            else: left.append(abs(x)); first+= [f] if f else []
        elif res!='block': bad.append(((a,t,p,dx,e,dy),res,x))
        else: miss.append(x)
    print('strokes',len(jobs),'bad',len(bad)); [print('  ',b) for b in bad[:12]]
    print('miss stops the gate at %.1f .. %.1f mm'%(min(miss),max(miss)))
    print('write keys first touch a lever at depth %.1f mm or later; largest leftover at the tip %.2f mm (notch catches 1.65)'%(min(first),max(left)))
    for lim in(1.8,2.2,2.6,3.0,3.5):
        q=[(a,None,p,s*lim,0,0) for a in ALLOW for p in(-1,0,1) for s in(-1,1)]; r=list(map(run,q))
        print('  sideways error %.1f: false match %d, false miss %d'%(lim,sum(x[1]=='ok' and x[0][2] not in x[0][0] for x in r),sum(x[1]!='ok' and x[0][2] in x[0][0] for x in r)))
