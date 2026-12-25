"""where the belt stops, for a grid of friction and crank speed (tolerance of the gate channel: see p_gate CHAN/WINDOW)"""
from beltphys import *
if __name__=='__main__':
    ex=eval('dict('+sys.argv[1]+')') if len(sys.argv)>1 else {}
    J=[dict(dict(mu=mu,rps=r,gate=g,hole=h,err=.05,seed=int(100*mu+10*r),n=6),**ex) for mu in(.2,.3,.45,.6) for r,g,h in((.5,.4,.1),(1.,-.4,.2),(1.5,0.,.15))]; out=[]
    with Pool(11) as p:
        for r in p.imap(run,J):
            a=r[0]; ok=r[1]=='torque per step'; print('mu %.2f rps %.1f'%(a['mu'],a['rps']),'torque max',max(r[2]) if ok else r[1:],'stops',r[5] if ok else '',r[-1],flush=True); out+=[(a['mu'],a['rps'],y) for y in r[5]] if ok else []
    print('all stops %.2f .. %.2f'%(min(o[2] for o in out),max(o[2] for o in out)))
