"""Final test of the core: random rules with every tolerance drawn at random, plus whole programs. Results go to sim/results/<out name>.json.
Published: final.py 900 72 core8 and final.py 1000 250 core9, together 25 minutes on ten processor cores. The numbers are the same every time.
final.py <first seed> <runs> <out name>  |  final.py prog"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from campaign import *
def jobs(s0,n):
    J=[]
    for s in range(s0,s0+n):
        g=np.random.default_rng(777+s); u=lambda a,b: round(float(g.uniform(a,b)),2)
        J.append(dict(prog='rand',turns=8,seed=s,mu=u(.2,.65),rps=u(.3,1.5),dy=u(-1.4,1.4),dx=u(-1,1),kdet=u(.7,1.4),kstrip=u(.7,1.4),s_off=u(-.3,.3),gate_fric=u(.1,.4),ltilt=u(-.5,.5),tplay=u(.3,1.)))
    return J
if __name__=='__main__':
    if sys.argv[1]=='prog': J=[dict(prog='inc',turns=22,mu=.45,rps=1.,seed=1),dict(prog='inc',turns=22,mu=.6,rps=1.2,seed=2,dy=.6,dx=.5),dict(prog='bb',turns=36,mu=.45,rps=1.2,seed=3,init=('0_','________'),head0=8),dict(prog='bb',turns=36,mu=.6,rps=1.2,seed=4,init=('0_','________'),head0=8,dy=-.5,dx=-.5)]; out='programs'
    else: J=jobs(int(sys.argv[1]),int(sys.argv[2])); out=sys.argv[3]
    with Pool(9) as p: R=p.map(run,J,chunksize=1)
    show(R); json.dump([dict(cfg=r[0],prog=r[1],turns=r[2],bad=[str(b) for b in r[3]],stat=r[4],miss=r[5],move=r[6]) for r in R],open(ROOT+'/sim/results/%s.json'%out,'w'),indent=1)
