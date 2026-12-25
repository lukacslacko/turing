"""How far may a test key stand from its lever along the belt? The bar is stopped too early or too late, the tape adds its own play, and the distance is measured in every stroke just
before the teeth reach the levers. Geometry says: too early by 2.5 mm the frame of the key touches the nose of the lever (TEST_Y, NOSE_Y), too late by 2.9 mm the tooth no longer reaches it (TOOTH_Y).
Wrong = a rule that does not fit is carried out, skipped = a rule that fits is not, stop = the crank stops in the same run. About 5 minutes on ten cores.
keydist.py usual: the same measurement in the first 72 runs of final.py 1000 250, where all errors are drawn at random"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from multiprocessing import Pool
def one(a):
    import campaign as C; return a,C.run(a)
def main():
    J=[dict(prog='rand',turns=8,mu=mu,rps=1.,seed=3000+10*q+k,dy=s*dy,ltilt=.5*s,dist=True) for s in(-1,1) for dy in(1.3,1.5,1.7,2.1) for q in range(8) for k,mu in enumerate((.35,.6))]; Q=[]
    with Pool(10) as p:
        for a,r in p.imap_unordered(one,J,chunksize=1): e=r[-1]; Q+=[(a['dy'],a['mu'],a['seed'])+tuple(x)+(i==len(e)-1 and any(b[0]=='blocked' for b in r[3]),) for i,x in enumerate(e)]
    miss=[(min(e[4][x] for x in e[5]),e[6]>8,e[7]) for e in Q if not e[3]]; fit=[(-min(e[4].values()),e[6]<30,e[7]) for e in Q if e[3]]          # a miss needs one tooth that holds, a fit needs all keys to pass
    for n,T in(('rule does not fit, best tooth too late by','wrong'),miss),(('rule fits, worst key too early by','skipped'),fit):
        print('%s'%n[0]); bad=sorted(d for d,b,_ in T if b); good=max(d for d,b,_ in T if not b)
        for lo,hi in((-9,1.5),(1.5,2.),(2.,2.25),(2.25,2.5),(2.5,2.75),(2.75,3.),(3.,9)): v=[(b,c) for d,b,c in T if lo<=d<hi]; print('   %s mm: %4d strokes, %s %d, crank stopped %d'%('below 1.50   ' if lo<0 else '%.2f and more'%lo if hi==9 else '%.2f to %.2f '%(lo,hi),len(v),n[1],sum(b for b,_ in v),sum(c for _,c in v)))
        print('   first %s at %s mm, largest distance that still worked %.2f mm'%(n[1],'%.2f'%bad[0] if bad else '-',good))
    json.dump(Q,open(ROOT+'/sim/results/keydist.json','w'),default=lambda o:o.item() if hasattr(o,'item') else str(o)); return miss,fit
def usual():
    import final; import numpy as np
    J=[dict(j,dist=True) for j in final.jobs(1000,72)]; Q=[]
    with Pool(10) as p:
        for a,r in p.imap_unordered(one,J,chunksize=1): Q+=[e[1] for e in r[-1]]
    for ln in('S1','S2','T'): v=np.array([q[ln] for q in Q]); print('lane %-2s %d strokes: from %.2f to %+.2f, 99 of 100 within %.2f mm'%(ln,len(v),v.min(),v.max(),np.quantile(abs(v),.99)))
if __name__=='__main__': usual() if 'usual' in sys.argv else main()
