"""How far do links and bars lean? (1) belt: lean of the link and bar under the gate at every stop. (2) gate: rules with links that lean and a belt
that stands off, pushed up to the point where something goes wrong.   tilt.py belt | gate [turns] | limit [turns]"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def b1(a):
    import beltphys as B; from beltphys import radians,degrees,kin,belt,NBAR
    a=dict(a); n=a.pop('n'); b=B.Belt(**a); out=[]
    for _ in range(int(60/b.dt)): b.step(True)
    for k in range(n):
        b.phi=213.; b.turn=k
        while b.phi<362.: b.step()
        for _ in range(int(30/b.dt)): b.step(True)
        i=(-(k+1))%NBAR; y,z,t=b.bar(i); p0=belt.poses(0.)[i]; lt=(p0[2]+degrees(b.d.qpos[b.a['La%d'%i][0]])+180)%360-180; out.append((y,round(lt,2),t))
    return a,out
def g1(a):
    import campaign as C; return C.run(a)
if __name__=='__main__':
    if sys.argv[1]=='belt':
        J=[dict(mu=m,rps=r,gate=g,hole=h,err=e,seed=s,n=5) for s,(m,r,g,h,e) in enumerate(((.2,.5,.4,.1,.05),(.2,1.,-.4,.2,.05),(.3,1.,0.,.1,.08),(.3,1.5,0.,.2,.08),(.45,.5,0.,.25,.08),(.45,1.,.4,.1,.05),(.45,1.5,-.4,.2,.05),(.6,.5,0.,.1,.08),(.6,1.,.4,.25,.08),(.6,1.5,0.,.15,.05)))]; Q=[]
        with Pool(10) as p:
            for a,o in p.imap(b1,J): print(a['mu'],a['rps'],o,flush=True); Q+=o
        print('bar y %.2f..%.2f  link lean %.2f..%.2f deg  bar lean %.2f..%.2f deg'%tuple(f(q[i] for q in Q) for i in range(3) for f in(min,max)))
    else:
        n=int(sys.argv[2]) if len(sys.argv)>2 else 6; J=[dict(prog='rand',turns=n,mu=mu,rps=1.,seed=40+k,dy=dy,ltilt=t) for dy,t in(((-2.,-.5),(-2.5,-.5),(2.5,.5),(2.8,.5)) if sys.argv[1]=='limit' else ((1.3,2.3),(1.3,-2.3),(-1.3,2.3),(-1.3,-2.3),(2.,2.3),(-2.,-2.3),(2.5,2.3),(-2.5,-2.3),(3.,2.3))) for k,mu in enumerate((.3,.45,.6))]
        with Pool(10) as p:
            for r in p.imap(g1,J): print('dy %+.1f lean %+.1f mu %.2f turns %d'%(r[0]['dy'],r[0]['ltilt'],r[0]['mu'],r[2]),'ERRORS %s'%str(r[3])[:260] if r[3] else 'ok',r[4]['Fpush'],r[4]['Flift'],r[5],flush=True)
