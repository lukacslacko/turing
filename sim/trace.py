"""prints what happens in one failing case"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from campaign import *
def bname(c,g): return mj.mj_id2name(c.m,mj.mjtObj.mjOBJ_BODY,c.m.geom_bodyid[g])
def contacts(c):
    out={}; f=np.zeros(6)
    for i in range(c.d.ncon):
        k=c.d.contact[i]; mj.mj_contactForce(c.m,c.d,i,f); F=k.frame.reshape(3,3).T@f[:3]; a,b=bname(c,k.geom1),bname(c,k.geom2); n=(a,b); o=out.setdefault(n,np.zeros(3)); o+=F
    return {k:np.round(v,2) for k,v in out.items()}
if __name__=='__main__':
    kw=dict(mu=float(sys.argv[1]),rps=float(sys.argv[2]),seed=int(sys.argv[3]),dy=float(sys.argv[4]),dx=float(sys.argv[5])); c=Core(**kw); rng=np.random.default_rng(1000+kw['seed'])
    tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1); L_=Logic(st,c.tape(),c.pos()); r=rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6); c.rule(r); print(r,st,L_.tape[L_.pos])
    a,b=float(sys.argv[6]),float(sys.argv[7]); last=-9; vg=[]
    while c.phi<b and c.turn==0:
        c.step()
        if c.phi>=a and c.phi-last>=float(sys.argv[8]):
            last=c.phi; print('%5.1f S%6.2f GP%6.2f GF%6.2f K%6.1f v%6.3f Feq%5.2f'%(c.phi,-c.q('S'),-c.q('GP'),-c.q('GF'),degrees(c.q('K')),c.d.qvel[c.adr['GP'][1]],c.Feq),{k:list(v) for k,v in contacts(c).items()})
