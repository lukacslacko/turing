"""finds the moment of the largest torque on the pin drums (or force on the slider) and prints the contacts there"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from trace import *
def setup(kw):
    c=Core(**kw); rng=np.random.default_rng(1000+kw['seed']); tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1); L_=Logic(st,c.tape(),c.pos())
    nxt=lambda: rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6); return c,L_,nxt
if __name__=='__main__':
    kw=dict(mu=float(sys.argv[1]),rps=float(sys.argv[2]),seed=int(sys.argv[3]),dy=float(sys.argv[4]),dx=float(sys.argv[5])); what=sys.argv[6]; turns=int(sys.argv[7]); lim=float(sys.argv[8]); c,L_,nxt=setup(kw); r=nxt(); c.rule(r); n=0; sw=False
    while c.turn<turns and n<14:
        c.step(); f=c.d.qfrc_constraint
        if c.phi<1: sw=False
        v=abs(f[c.adr['D1'][1]])+abs(f[c.adr['D2'][1]]) if what=='drum' else abs(f[c.adr['S'][1]])
        if v>lim and c.phi>3 or (c.phi<3 and c.turn>0 and v>lim):
            n+=1; print('turn',c.turn,'phi %.2f'%c.phi,'val %.0f'%v,'star x %.2f ang %.2f M %.1f tape %.2f'%(c.q('sx'),degrees(c.q('sr')),degrees(c.q('M')),c.q('tape')),{k:list(map(float,v)) for k,v in contacts(c).items() if 'star' in k or 'K' in k or 'S' in k or 'M' in k})
        if not sw and c.phi>=cams.T['belt']: sw=True; print('  turn',c.turn,'rule',r,'matched',L_.step(r)); r=nxt(); c.rule(r)
