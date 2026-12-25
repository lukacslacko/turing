"""fallforce.py '<json cfg>' turn phi0 phi1 : average force of every contact pair on the falling gate group (gates, hook, bar), 1 deg bins"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from campaign import *; from trace import bname
a=json.loads(sys.argv[1]); T0=int(sys.argv[2]); p0,p1=map(float,sys.argv[3:5]); seed=a['seed']
c=Core(**a); rng=np.random.default_rng(1000+seed); tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1)
L_=Logic(st,c.tape(),c.pos()); nxt=lambda: rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6); r=nxt(); c.rule(r); sw=False; acc={}; k0=None; f=np.zeros(6)
while c.turn<=T0 and not(c.turn==T0 and c.phi>p1):
    c.step()
    if c.phi<1: sw=False
    if c.turn==T0 and c.phi>=p0:
        k=int(c.phi)
        if k!=k0:
            if k0 is not None: print('%d S %.2f GP %.2f GF %.2f vGP %.0f vGF %.0f mm/s'%(k0,-c.q('S'),-c.q('GP'),-c.q('GF'),-1000*c.d.qvel[c.adr['GP'][1]],-1000*c.d.qvel[c.adr['GF'][1]]),{q:[round(float(x),2) for x in v/n] for q,v in acc.items() if np.abs(v/n).max()>.05})
            k0=k; acc={}; n=0
        n+=1
        for i in range(c.d.ncon):
            q=c.d.contact[i]; mj.mj_contactForce(c.m,c.d,i,f); F=q.frame.reshape(3,3).T@f[:3]; acc.setdefault((bname(c,q.geom1),bname(c,q.geom2)),np.zeros(3)); acc[(bname(c,q.geom1),bname(c,q.geom2))]+=F
    if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
