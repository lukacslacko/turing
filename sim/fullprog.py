"""Runs the complete example programs of cad/programs.py in the physics model, bar by bar, until they halt; compares with pure logic every turn."""
import json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); from campaign import *; import programs as pr
def full(a):
    k,kw=a; p=pr.P[k]; t0=time.time(); o=pr.order(p['rules']); tp=['_']*16                       # cells 0..11 of a program are the 12 cells the head can reach, 4 more carry the rack on the left
    for i,v in p['tape'].items(): tp[i+4]=v
    c=Core(head0=11-p['start_head'],seed=5,**kw); c.set_symbols(''.join(p['state']),''.join(tp),15); L_=Logic(p['state'],c.tape(),c.pos()); want=pr.run(p)
    bar=lambda t: (lambda q: None if q is None else tuple(p['rules'][q][:7]))(o[t%24]); r=bar(0); c.rule(r); bad=[]; steps=0
    for t in range(want['turns']+3):
        sw=False
        while c.turn==t:
            c.step()
            if not sw and c.phi>=cams.T['belt']: sw=True; steps+=bool(r and L_.step(r)); r=bar(t+1); c.rule(r)
        got=(c.read('S1')+c.read('S2'),c.tape(),c.pos()); w=(''.join(L_.st),''.join(L_.tape),L_.pos)
        if got!=w: bad.append((t,got,w)); break
    return k,kw,t+1,steps,bad,c.tape(),want['tape'],round(time.time()-t0)
if __name__=='__main__':
    J=[('beaver',dict(mu=.5,rps=1.2,dy=.3,dx=.4)),('sort',dict(mu=.6,rps=1.,dy=-.6,dx=-.5)),('add',dict(mu=.6,rps=1.4,dy=.5,dx=.5)),('parity',dict(mu=.4,rps=1.5,dy=-.4,dx=.3))]; out=[]
    with Pool(4) as p:
        for r in p.imap_unordered(full,J): print(*r,flush=True); out.append(r)
    json.dump(out,open(ROOT+'/sim/results/fullprog.json','w'),indent=1,default=str)
