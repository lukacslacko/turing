"""Putting the belt on: the front end of the unfinished chain is pushed by hand along the lower run into the standing drive drum, then the crank turns.
Does the drum pick the chain up by itself, whichever way its teeth happen to stand and however hard it is pushed?
chain = one number s (path length of the first pin), links as rigid pieces, contact = overlap of the real outlines (links 3 mm plates, two planes, bar studs reach both)."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from multiprocessing import Pool
import numpy as np, belt
from belt import *
from shapely.prepared import prep
SPK={k:belt.sprocket_sym(k) for k in 'IO'}; LK={k:belt.link(k) for k in 'IO'}
def chain(s,n,play=0.):
    """first pin at s, link 0 = first link (outer), going backwards"""
    out=[]
    for i in range(n):
        s2=step(s,-1,P+play); a,b=path(s2),path(s); c=(a+b)/2; out.append((c[0],c[1],degrees(atan2(b[1]-a[1],b[0]-a[0])))); s=s2
    return out
def overlap(s,th,n=9,first=0,play=0.,bars=True):
    """total overlap area. th = drum angle (deg, 0 = rest). first = 0: chain starts with an outer link"""
    A=0.
    for i,ps in enumerate(chain(s,n,play)):
        if ps[0]<YD-48: continue
        k='OI'[(i+first)%2]; q=mov(place(LK[k],ps),-YD,0); g=rot(SPK[k],-DRUM0+th); A+=q.intersection(g).area
        if bars and i>0:
            st=mov(place(stud(),ps),-YD,0); A+=sum(st.intersection(rot(SPK[m],-DRUM0+th)).area for m in 'IO')
    return A
def run(a):
    th0,first,push,play=a; s=2*YD-40.; tol=.15; log=[]; th=th0; ds=.25
    def go(s,lim=400):                                                     # hand pushes forwards as far as it goes
        for _ in range(lim):
            if overlap(s+ds,th,first=first,play=play)>tol: return s
            s+=ds
            if s>2*YD+pi*RP+30: return s
        return s
    s=go(s); s1=s; back=0.; worst=0.; caught=None
    for k in range(int(45*5/1.5)):                                         # five turns of the crank
        th+=1.5
        if overlap(s,th,first=first,play=play)>tol:                       # a tooth touches: the chain gives way, forwards or backwards, whichever is nearer
            for d in np.arange(ds,14,ds):
                f=overlap(s+d,th,first=first,play=play)<=tol; b=overlap(s-d,th,first=first,play=play)<=tol
                if f: s+=d; break
                if b: s-=d; back=max(back,d); break
            else: return dict(th0=th0,first=first,push=push,play=play,jam=round(th-th0,1),s=round(s-2*YD,1))
            worst=max(worst,d)
        if push: s=go(s,8)
        if caught is None and s>s1+45: caught=round(th-th0,1)
        log.append(s)
    return dict(th0=th0,first=first,push=push,play=play,start=round(s1-2*YD,1),end=round(s-2*YD,1),moved=round(s-s1,1),wanted=round(5*P,1),back=round(back,2),step=round(worst,2))
if __name__=='__main__':
    J=[(t,f,p,q) for t in(0.,45.) for f in(0,1) for p in(0,1) for q in(0.,.2)]+[(t,0,1,.1) for t in(10.,20.,30.)]
    with Pool(8) as p:
        for r in p.imap(run,J): print(r,flush=True)
