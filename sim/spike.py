"""spike.py '<json cfg>' limit : repeats a random run and shows what happens around the first moment the averaged slider force passes the limit"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from campaign import *
from trace import contacts
from collections import deque
def main(a,lim):
    seed=a['seed']; c=Core(**a); rng=np.random.default_rng(1000+seed); tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1)
    L_=Logic(st,c.tape(),c.pos()); nxt=lambda: rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6); r=nxt(); c.rule(r); sw=False; fs=0; al=c.dt/2; H=deque(maxlen=14); n=0; seen=0
    while c.turn<8 and seen<5:
        c.step(); n+=1; fs+=al*(c.d.qfrc_constraint[c.adr['S'][1]]-fs)
        if c.phi<1: sw=False
        if n%30==0 or (abs(fs)>lim and n%6==0):
            q=c.d.qpos[c.adr['B'][0]:c.adr['B'][0]+7]; s='turn %d phi %.1f S %.2f GP %.2f GF %.2f K %.1f fs %.0f bar %s M %.1f tape %.2f'%(c.turn,c.phi,-c.q('S'),-c.q('GP'),-c.q('GF'),degrees(c.q('K')),fs,[round(float(x),2) for x in q[:3]],degrees(c.q('M')),c.q('tape')); H.append(s)
            if abs(fs)>lim and c.turn*360+c.phi>3:
                if not seen: print('rule',r,'state',L_.st,'at head',L_.tape[L_.pos]); print(*H,sep='\n')
                else: print(s)
                seen+=1; print('     ',{k:list(v) for k,v in contacts(c).items() if np.abs(v).max()>.3})
        if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
if __name__=='__main__': main(json.loads(sys.argv[1]),float(sys.argv[2]))
