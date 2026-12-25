"""rollset.py '<json of Core arguments>' ... : the 32 worst corners for a bar that rolls about its long axis, once per variant. Prints how far it rolls and whether a test tooth touches a lever's arm"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def g1(a):
    import campaign as C; ex=a.pop('_v'); return ex,C.run(a)
if __name__=='__main__':
    V=[json.loads(x) for x in sys.argv[1:]] or [{}]; J=[]
    for i,v in enumerate(V):
        k=0
        for dy in(-1.4,1.4):
            for dx in(-.9,.9):
                for lt in(-.5,.5):
                    for mu,rps in((.3,.6),(.55,.6),(.3,1.3),(.55,1.3)): k+=1; J.append(dict(dict(prog='rand',turns=8,seed=1200+k,mu=mu,rps=rps,dy=dy,dx=dx,ltilt=lt,kstrip=.9,gate_fric=.2,tplay=.8,_v=i),**v))
    T={}
    with Pool(10) as p:
        for i,r in p.imap_unordered(g1,J,chunksize=1): T.setdefault(i,[]).append(r)
    for i,v in enumerate(V):
        q=T[i]; g=lambda n: sorted((round(r[4][n],1) for r in q),reverse=True); print(json.dumps(v),'turns',sum(r[2] for r in q),'errors',[(r[0]['seed'],[b[0:2] for b in r[3]][:2]) for r in q if r[3]],'roll deg',g('roll')[:6],'median',g('roll')[16],'tooth on arm N',g('ta')[:6],'push',g('Fpush')[:4],flush=True)
