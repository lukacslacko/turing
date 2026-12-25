"""Whole-machine collision and clearance sweep with the real part solids. sweep.py static  |  sweep.py move <crank step in degrees> <kinds of turns> <gap in mm>
Published: sweep.py move 8 right,left,stay,right2,miss,miss2 .3"""
import sys,time,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np
from multiprocessing import Pool
import machine as mc, kin
from solid import *
from params import *
from reg import PARTS,STEEL
from cell import BLOCK_H,bad_of
import p_belt as pb, cams
# a torture program: every rule moves levers into positions that its own test forbids
TORTURE=dict(name='torture',tape='',state=('0','0'),rules=[('0','_','1','1','1','0','R',1),('1','1','0','0','_','1','L',0),('_','0_','01','1','1','_','.',1),('01','_1','0_','_','0','1','R',0),('.','.','.','0','1','.','L',0)])
V={'0':-1,'_':0,'1':1,'.':None}
def turns(which):
    tp=lambda t,w,h=mc.HEAD0: [((t if i==h else (i*7%3)-1),(w if i==h else None)) for i in range(8*mc.NSEG)]
    mt=lambda r,s1,s2,t,pr: dict(match=True,S1=(s1,V[TORTURE['rules'][r][3]]),S2=(s2,V[TORTURE['rules'][r][4]]),tape=tp(t,V[TORTURE['rules'][r][5]]),M={'R':1,'L':-1,'.':0}[TORTURE['rules'][r][6]],Mprev=pr,n=r,bell=bool(TORTURE['rules'][r][7]))
    return dict(right=mt(0,-1,0,1,-1),left=mt(1,1,1,-1,1),stay=mt(2,0,-1,1,0),right2=mt(3,1,0,-1,0),
      miss=dict(match=False,stop=3.15,S1=(1,None),S2=(0,None),tape=tp(1,None),M=0,Mprev=1,n=1+5),
      miss2=dict(match=False,stop=3.8,S1=(0,None),S2=(1,None),tape=tp(1,None),M=0,Mprev=-1,n=2+5))[which]
_BK={}
def bend(name,solid,delta):
    """test key with its toothed block pushed aside by delta (print frame: machine +y is print -z)"""
    k=(name,round(delta,1))
    if k not in _BK:
        z0,z1=-3.,-KEY_T+1.5; b=STRIP[0]-.3; zt=-KEY_T+BLOCK_H+.1; th=1.5*k[1]/(z0-z1)
        def f(v):
            v=np.array(v); s_=np.clip((z0-v[:,1])/(z0-z1),0,1); st=(np.abs(v[:,0])>b)&(v[:,1]<z0); bl=(v[:,1]<zt)&~st
            y=v[:,1].copy(); z=v[:,2].copy()
            v[:,2]=np.where(st,z-k[1]*(3*s_**2-s_**3)/2,np.where(bl,z-k[1]+(y-z1)*th,z)); v[:,1]=np.where(bl,y-(z-.5)*th,y); return v
        _BK[k]=solid.refine_to_length(2.).warp_batch(f)
    return _BK[k]
_P=None; _F=[]
def pieces():
    global _P
    if _P is None:
        mc.PROGRAM=TORTURE; mc.build(); _P=[]
        for n,p in PARTS.items():
            for g,F in p['place']: _P.append((n,g,p['solid'].transform(F))); _F.append(F)
        for n,s in STEEL.items():
            for g,F in s['place']:
                b=M.sphere(s['d']/2,24) if s['len']==0 else M.cylinder(s['len'],s['d']/2,s['d']/2,32)
                _P.append(('#'+n,g,b.transform(F)))
    return _P
_V={}
def vb(i):
    if i not in _V: _V[i]=mesh(pieces()[i][2])[0]
    return _V[i]
def boxes(G,P):
    B=np.empty((len(P),6))
    for i,(n,g,s) in enumerate(P):
        F=G[g]; v=vb(i)@F[:,:3].T+F[:,3]; B[i,:3]=v.min(0); B[i,3:]=v.max(0)
    return B
def near(B,e):
    lo,hi=B[:,:3]-e/2,B[:,3:]+e/2; ok=np.ones((len(B),len(B)),bool)
    for k in range(3): ok&=(lo[:,None,k]<=hi[None,:,k])&(hi[:,None,k]>=lo[None,:,k])
    return np.argwhere(np.triu(ok,1))
_C={}
def job(a):
    which,phi,mode,gap=a; P=pieces(); tn=turns(which); G=kin.state(phi,tn); B=boxes(G,P); out=[]
    act='B%d'%((-tn['n'])%NBAR); d=float(cams.gate_match(phi) if tn['match'] else cams.gate_miss(phi,tn['stop'])); up=phi>114.5
    cache={}
    def T(i):
        if i not in cache:
            n,g,s=P[i]
            if up and g==act and n.startswith('test_') and tn['match']:
                x=_F[i][0,3]; lane=min(('S1','S2','T'),key=lambda k:abs(LANE[k]-x)); p,t=tn[lane] if lane!='T' else tn['tape'][mc.HEAD0]; now=p if t is None else t
                dl=kin.flex(d,now) if now in bad_of(pb.TESTS[n[5:]]) else 0.
                if dl>0: s=bend(n,PARTS[n]['solid'],dl).transform(_F[i])
            cache[i]=s.transform(G[g])
        return cache[i]
    for i,j in near(B,gap):
        gi,gj=P[i][1],P[j][1]
        if {P[i][0],P[j][0]}=={'catch','gear_D2'}: continue                      # the leaf rides on the teeth, checked in p_bell.py
        if mode=='move' and (gi==gj): continue
        if mode=='static' and gi!=gj: continue
        if P[i][0].startswith('#ball') and P[j][0].startswith('strip') or P[j][0].startswith('#ball') and P[i][0].startswith('strip'): continue      # the ball rides in the spring's cup
        rel=np.round(comp(inv(G[gi]),G[gj]),4); key=(rel.tobytes(),gap) if not ((gi==act or gj==act) and up) else None; c=_C.get((i,j))
        if key and c and c[0]==key: v,q=c[1:]
        else:
            a_,b_=T(i),T(j); v=(a_^b_).volume(); q=a_.min_gap(b_,gap) if v<=.02 and gap>.05 and mode=='move' else 9.
            _C[i,j]=(key,v,q)
        if v>.02: out.append((P[i][0],P[j][0],gi,gj,round(v,2),phi,which,-1.))
        elif q<gap: out.append((P[i][0],P[j][0],gi,gj,0.,phi,which,round(q,3)))
    return out
def summary(R,thr=.02):
    hit={};gp={}
    for r in R:
        for a,b,gi,gj,v,phi,w,q in r:
            k=tuple(sorted((a,b)))
            if v>thr: h=hit.setdefault(k,[0,0,None,set()]); h[0]+=1; h[3].add(w); 
            if v>thr and v>hit[k][1]: hit[k][1]=v; hit[k][2]=(w,phi,gi,gj)
            if v<=thr and (k not in gp or q<gp[k][0]): gp[k]=(q,w,phi)
    return hit,gp
if __name__=='__main__':
    mode=sys.argv[1]; step=float(sys.argv[2]) if len(sys.argv)>2 else 10; names=sys.argv[3].split(',') if len(sys.argv)>3 else ['right','left','stay','right2','miss','miss2']; gap=float(sys.argv[4]) if len(sys.argv)>4 else .01
    t=time.time(); jobs=[('right',0.,'static',.01)] if mode=='static' else [(w,p,'move',gap) for w in names for p in np.arange(0,360,step)]
    with Pool(1 if mode=='static' else 10) as p: R=p.map(job,jobs,chunksize=max(1,len(jobs)//40))
    hit,gp=summary(R); print('poses',len(jobs),'time %.0f s'%(time.time()-t)); print('OVERLAPS',len(hit))
    for k,h in sorted(hit.items(),key=lambda x:-x[1][1]): print('  %-18s %-18s max %.2f mm3 at %s, %d poses %s'%(k[0],k[1],h[1],h[2],h[0],sorted(h[3])))
    if gap>.05:
        print('SMALLEST GAPS'); 
        for k,q in sorted(gp.items(),key=lambda x:x[1][0]): 
            if k not in hit: print('  %-18s %-18s %.3f %s'%(k[0],k[1],q[0],q[1:]))
