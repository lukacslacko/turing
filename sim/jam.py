"""jam.py mu rps seed dy dx limit [turns]: stops at the first moment the 2 ms filtered drum torque (or slider force *20) passes the limit; prints the star contacts before and after"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from peak import *
kw=dict(mu=float(sys.argv[1]),rps=float(sys.argv[2]),seed=int(sys.argv[3]),dy=float(sys.argv[4]),dx=float(sys.argv[5])); lim=float(sys.argv[6]); N=int(sys.argv[7]) if len(sys.argv)>7 else 8
c,L_,nxt=setup(kw); r=nxt(); c.rule(r); sw=False; td=0; al=c.dt/2; hist=[]; n=0; hit=0
def full(c):
    out=[]; f=np.zeros(6)
    for i in range(c.d.ncon):
        k=c.d.contact[i]; a,b=bname(c,k.geom1),bname(c,k.geom2)
        if 'star' in(a,b):
            mj.mj_contactForce(c.m,c.d,i,f)
            if f[0]>.5: out.append((a,b,'F %.1f'%f[0],'pos',[round(float(v),1) for v in k.pos],'n',[round(float(v),2) for v in k.frame[:3]],'pen %.3f'%-k.dist))
    return out
while c.turn<N and hit<4:
    c.step(); n+=1; f=c.d.qfrc_constraint; td+=al*(abs(f[c.adr['D1'][1]])+abs(f[c.adr['D2'][1]])-td)
    if c.phi<1: sw=False
    if n%40==0: hist.append('turn %d phi %.2f star x %.2f ang %.2f M %.2f tape %.2f Td %.0f'%(c.turn,c.phi,c.q('sx'),degrees(c.q('sr')),degrees(c.q('M')),c.q('tape'),td)); hist=hist[-6:]
    if td>lim and (c.turn>0 or c.phi>3) and n%20==0:
        if hit==0: print(*hist,sep='\n')
        hit+=1; print('>> turn %d phi %.2f star x %.2f ang %.2f M %.2f tape %.2f Td %.0f'%(c.turn,c.phi,c.q('sx'),degrees(c.q('sr')),degrees(c.q('M')),c.q('tape'),td)); [print('    ',*q) for q in full(c)]
    if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
