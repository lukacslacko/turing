"""starjam.py '<json cfg>' limit : repeats a random run and prints what touches the star (and the move rocker) around the first moment the drum torque passes the limit"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from campaign import *; from trace import bname
from collections import deque
a=json.loads(sys.argv[1]); lim=float(sys.argv[2]); seed=a['seed']; c=Core(**a); rng=np.random.default_rng(1000+seed); tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1)
L_=Logic(st,c.tape(),c.pos()); nxt=lambda: rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6); r=nxt(); c.rule(r); sw=False; td=0; al=c.dt/2; H=deque(maxlen=10); n=0; seen=0; f=np.zeros(6)
def con():
    o={}
    for i in range(c.d.ncon):
        q=c.d.contact[i]; A,B=bname(c,q.geom1),bname(c,q.geom2)
        if 'star' in(A,B) or 'M' in(A,B):
            mj.mj_contactForce(c.m,c.d,i,f); F=q.frame.reshape(3,3).T@f[:3]
            if abs(f[0])>.5: o.setdefault((A,B),[]).append(([round(float(x),1) for x in q.pos],[round(float(x),1) for x in F],round(-float(q.dist),3)))
    return o
while c.turn<9 and seen<4:
    c.step(); n+=1; fc=c.d.qfrc_constraint; td+=al*(abs(fc[c.adr['D1'][1]])+abs(fc[c.adr['D2'][1]])-td)
    if c.phi<1: sw=False
    if n%60==0 or (td>lim and n%10==0):
        s='turn %d phi %.1f star x %.2f y %.2f z %.2f ang %.2f v %.3f  M %.2f  tape %.2f Td %.0f'%(c.turn,c.phi,c.q('sx'),c.q('sy'),c.q('sz'),degrees(c.q('sr')),c.d.qvel[c.adr['sr'][1]]*1000,degrees(c.q('M')),c.q('tape'),td); H.append(s)
        if td>lim and c.turn*360+c.phi>3:
            if not seen: print('move rule',r[6] if r else None); print(*H,sep='\n')
            else: print(s)
            seen+=1; print('    ',con())
    if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
