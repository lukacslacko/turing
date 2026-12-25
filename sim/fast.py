"""How fast may one crank with bad friction? fast.py [seeds] : blocked / not fired turns against speed, with and without a roller on the hook's guide pin"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def g1(a):
    import campaign as C; return C.run(a)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 6; V=[(.56,mu,r) for mu in(.35,.62) for r in(1.,1.5,1.8,2.1)]
    J=[dict(prog='rand',turns=6,mu=mu,rps=r,seed=700+k,gate_fric=.3,dy=(-.6,.6)[k%2],dx=(.4,-.4)[k%2],pinmu=p) for p,mu,r in V for k in range(n)]; T={}
    with Pool(10) as p:
        for r in p.imap_unordered(g1,J,chunksize=1): T.setdefault((r[0]['pinmu'],r[0]['mu'],r[0]['rps']),[]).append(r)
    for v in V: q=T[v]; print('pin friction x %.2f  mu %.2f  %.2f turns/s: turns %d  blocked runs %d  not fired %d  other %d   push max %.0f'%(*v,sum(r[2] for r in q),sum(any(b[0]=='blocked' for b in r[3]) for r in q),sum(any(len(b)>2 and b[2]=='match' for b in r[3]) for r in q),sum(any(len(b)>2 and b[2]=='miss' for b in r[3]) for r in q),max(r[4]['Fpush'] for r in q)),flush=True)
