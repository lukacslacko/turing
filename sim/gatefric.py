"""How much friction may the gates have? Two safe outcomes: the rule fires, or it does not and nothing is written. The bad outcome is 'blocked': the gate
lags so far that the slider's lug lands on the half swung hook. Falling weight about 1.2 N, expected friction .1 to .15 N per plate.   gatefric.py [norods]"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def g1(a):
    import campaign as C; b=a.pop('extra',0); return C.run(a)
if __name__=='__main__':
    ro=len(sys.argv)<2; GF=(.3,.4,.5,.6,.7,.8); J=[dict(prog='rand',turns=5,mu=mu,rps=rps,seed=90+k,gate_fric=gf,dy=.4,dx=.3,rods=ro) for gf in GF for rps in(.6,1.,1.5) for k,mu in enumerate((.35,.6))]; T={}
    with Pool(10) as p:
        for r in p.imap_unordered(g1,J,chunksize=1): T[(r[0]['gate_fric'],r[0]['rps'],r[0]['mu'])]=r[3]
    for gf in GF: print('friction %.2f N per plate:'%gf,'  '.join('%.1f turns/s mu %.2f %-8s'%(rps,mu,'ok' if not T[gf,rps,mu] else 'BLOCKED' if any(b[0]=='blocked' for b in T[gf,rps,mu]) else 'no fire') for rps in(.6,1.,1.5) for mu in(.35,.6)),flush=True)
