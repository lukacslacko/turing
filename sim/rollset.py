"""The 32 worst corners for a bar that tilts about its long axis. Prints how far it tilts and how hard a test tooth touches a lever's arm. Without arguments: the published
test (192 runs, 8 minutes on ten processor cores): six sets of random rules, and in every stroke the bar is thrown into full tilt twice (rollkick).
rollset.py '<json of Core arguments>' ... runs other variants, for example '{"rollkick":0.02,"set":3,"stiff":true}' (stiff: test teeth that cannot give way sideways)."""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def g1(a):
    import campaign as C; ex=a.pop('_v'); return ex,C.run(a)
def jobs(V):
    J=[]
    for i,v in enumerate(V):
        k=0; v=dict(v); n=v.pop('set',0)
        for dy in(-1.4,1.4):
            for dx in(-.9,.9):
                for lt in(-.5,.5):
                    for mu,rps in((.3,.6),(.55,.6),(.3,1.3),(.55,1.3)): k+=1; J.append(dict(dict(prog='rand',turns=8,seed=(20000+1000*n if n else 1200)+k,mu=mu,rps=rps,dy=dy,dx=dx,ltilt=lt,kstrip=.9,gate_fric=.2,tplay=.8,_v=i),**v))
    return J
if __name__=='__main__':
    V=[json.loads(x) for x in sys.argv[1:]] or [dict(rollkick=.02,**({'set':n} if n else {})) for n in range(6)]; J=jobs(V); T={}
    with Pool(10) as p:
        for i,r in p.imap_unordered(g1,J,chunksize=1): T.setdefault(i,[]).append(r)
    for i,v in enumerate(V):
        q=T[i]; g=lambda n: sorted((round(r[4][n],1) for r in q),reverse=True); print(json.dumps(v),'turns',sum(r[2] for r in q),'errors',[(r[0]['seed'],[b[0:2] for b in r[3]][:2]) for r in q if r[3]],'roll deg',g('roll')[:6],'median',g('roll')[16],'tooth on arm N',g('ta')[:6],'push',g('Fpush')[:4],flush=True)
