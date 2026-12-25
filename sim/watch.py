"""watch.py mu rps seed dy dx turn phi0 phi1 step names...  prints contacts of the named bodies"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from peak import *
kw=dict(mu=float(sys.argv[1]),rps=float(sys.argv[2]),seed=int(sys.argv[3]),dy=float(sys.argv[4]),dx=float(sys.argv[5])); T0=int(sys.argv[6]); a,b,st_=map(float,sys.argv[7:10]); N=sys.argv[10:]
c,L_,nxt=setup(kw); r=nxt(); c.rule(r); sw=False; last=-9
while c.turn<=T0 and not(c.turn==T0 and c.phi>b):
    c.step()
    if c.phi<1: sw=False
    if c.turn==T0 and c.phi>=a and c.phi-last>=st_:
        last=c.phi; print('%.2f'%c.phi,'star x %.2f vx %.3f ang %.2f M %.2f tape %.2f'%(c.q('sx'),c.d.qvel[c.adr['sx'][1]],degrees(c.q('sr')),degrees(c.q('M')),c.q('tape')),{k:list(map(float,v)) for k,v in contacts(c).items() if set(k)&set(N)})
    if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
