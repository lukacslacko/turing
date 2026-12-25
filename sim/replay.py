"""replay.py '<json cfg>' turn phi0 phi1 step names... : repeats a run of final.py/campaign.py and prints what touches what"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from campaign import *
from trace import contacts
a=json.loads(sys.argv[1]); T0=int(sys.argv[2]); p0,p1,st_=map(float,sys.argv[3:6]); N=set(sys.argv[6:]); seed=a['seed']
c=Core(**a); rng=np.random.default_rng(1000+seed); tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1)
L_=Logic(st,c.tape(),c.pos()); nxt=lambda: rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6); r=nxt(); c.rule(r); sw=False; last=-9
print('rule',r,'state',L_.st,'tape at head',L_.tape[L_.pos])
while c.turn<=T0 and not(c.turn==T0 and c.phi>p1):
    c.step()
    if c.phi<1: sw=False
    if c.turn==T0 and c.phi>=p0 and c.phi-last>=st_:
        last=c.phi; q=c.d.qpos[c.adr['B'][0]:c.adr['B'][0]+7]
        print('%.1f S %.2f GP %.2f GF %.2f K %.1f bar'%(c.phi,-c.q('S'),-c.q('GP'),-c.q('GF'),degrees(c.q('K'))),[round(float(x),2) for x in q[:3]],[round(float(degrees(2*x)),2) for x in q[4:]],'flex',[round(float(c.q('F_'+k)*24),2) for k in('S1','S2','T')],'lev',[round(float(degrees(c.q(k))),1) for k in('S1','S2','T%d'%c.head0,'M')],{k:[round(float(x),1) for x in v] for k,v in contacts(c).items() if (not N or set(k)&N) and np.abs(v).max()>.05})
    if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r); print('  next rule',r,'state',L_.st,'tape at head',L_.tape[L_.pos])
