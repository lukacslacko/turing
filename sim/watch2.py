"""watch2.py mu rps seed dy dx turn phi0 phi1 step names... : gate, hook, bar positions and contacts of the named bodies"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from peak import *
kw=dict(mu=float(sys.argv[1]),rps=float(sys.argv[2]),seed=int(sys.argv[3]),dy=float(sys.argv[4]),dx=float(sys.argv[5])); T0=int(sys.argv[6]); a,b,st_=map(float,sys.argv[7:10]); N=set(sys.argv[10:])
c,L_,nxt=setup(kw); r=nxt(); c.rule(r); sw=False; last=-9
while c.turn<=T0 and not(c.turn==T0 and c.phi>b):
    c.step()
    if c.phi<1: sw=False
    if c.turn==T0 and c.phi>=a and c.phi-last>=st_:
        last=c.phi; q=c.d.qpos[c.adr['B'][0]:c.adr['B'][0]+7]
        print('%.2f S %.2f GP %.2f GF %.2f K %.1f bar'%(c.phi,-c.q('S'),-c.q('GP'),-c.q('GF'),degrees(c.q('K'))),[round(float(x),2) for x in q[:3]],[round(float(degrees(2*x)),2) for x in q[4:]],{k:[round(float(x),1) for x in v] for k,v in contacts(c).items() if set(k)&N})
    if not sw and c.phi>=cams.T['belt']: sw=True; m=L_.step(r); r=nxt(); c.rule(r); print('  turn',c.turn,'next rule',r) if c.turn>=T0-1 else None
