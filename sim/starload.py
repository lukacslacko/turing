"""force of the drive pin on the star against its place in the slot (2 ms average), worst of several runs"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from peak import *
from multiprocessing import Pool
def one(kw,turns=5):
    c,L_,nxt=setup(kw); r=nxt(); c.rule(r); sw=False; al=c.dt/2; F=dict(D1=np.zeros(3),D2=np.zeros(3)); f=np.zeros(6); B={}
    while c.turn<turns:
        c.step()
        if c.phi<1: sw=False
        if 235<c.phi<342:
            now=dict(D1=np.zeros(3),D2=np.zeros(3))
            for i in range(c.d.ncon):
                k=c.d.contact[i]; a,b=bname(c,k.geom1),bname(c,k.geom2)
                if 'star' in(a,b) and (a[:1]=='D' or b[:1]=='D'):
                    o=a if a[:1]=='D' else b; mj.mj_contactForce(c.m,c.d,i,f); now[o]+=k.frame.reshape(3,3).T@f[:3]
            for o in F: F[o]+=al*(now[o]-F[o]); n=np.linalg.norm(F[o]); b=int(c.phi//5)*5; B[b]=max(B.get(b,0),float(n))
        else: F=dict(D1=np.zeros(3),D2=np.zeros(3))
        if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
    return kw,B
if __name__=='__main__':
    J=[dict(mu=m,rps=r,seed=s,dy=0.,dx=0.) for m,r,s in((.6,1.,1),(.6,1.,2),(.6,1.,5),(.6,1.5,7),(.45,1.,3),(.45,1.5,6),(.6,.5,9),(.3,1.,4),(.6,1.5,11),(.45,2.,12))]
    with Pool(10) as p: R=p.map(lambda_,J,chunksize=1) if False else p.map(one,J,chunksize=1)
    ks=range(235,342,5); print('phi  '+' '.join('%5d'%k for k in ks))
    for kw,B in R: print('%.2f %.1f'%(kw['mu'],kw['rps']),' '.join('%5.1f'%B.get(k,0) for k in ks))
