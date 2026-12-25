"""How short may the writing stroke be, together with a sideways error, before a lever does not click into its new notch?
short.py [turns] [errors, comma separated] : grid of stroke error (+ = too short, - = too deep) x sideways error x friction, random rules"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def g1(a):
    import campaign as C; return C.run(a)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 5; SO=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [.3,.8,1.2,1.6]
    J=[dict(prog='rand',turns=n,mu=mu,rps=1.,seed=70+k,dx=dx,s_off=s,tplay=.5) for s in SO for dx in(-1.2,-.6,.6,1.2) for k,mu in enumerate((.35,.6))]; T={}
    with Pool(10) as p:
        for r in p.imap_unordered(g1,J,chunksize=1): T[(r[0]['s_off'],r[0]['dx'],r[0]['mu'])]=(r[3],r[2],r[4]['resid'],r[4]['Fpush'],r[4]['Flift'])
    for s in SO: print('stroke short by %.1f:'%s,'  '.join('dx %+.1f mu %.2f %s'%(dx,mu,'ok' if not T[s,dx,mu][0] else 'ERR '+str(T[s,dx,mu][0][-1])[:90]) for dx in(-1.2,-.6,.6,1.2) for mu in(.35,.6)),' push',max(T[s,dx,mu][3] for dx in(-1.2,-.6,.6,1.2) for mu in(.35,.6)),'lift',min(T[s,dx,mu][4] for dx in(-1.2,-.6,.6,1.2) for mu in(.35,.6)),flush=True)
