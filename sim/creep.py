"""Could a pin, rod, cap or wedge walk out by accident? Slides every one along its own axis (both ways) until another part stops it.
creep.py [crank angle]"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from sweep import *
import sweep
def free(s,ax,others,lim=30.,step=.4,thr=1.2):
    """distance it can slide before it runs into something, and into what"""
    s0=s; b0=s.bounding_box(); base={}
    for t in np.arange(0,lim+.01,step):
        q=s.translate(tuple(float(v) for v in np.array(ax)*t)); b=q.bounding_box()
        for n,g,o,c in others:
            if b[0]>c[3] or c[0]>b[3] or b[1]>c[4] or c[1]>b[4] or b[2]>c[5] or c[2]>b[5]: continue
            v=(q^o).volume(); k=(n,id(o))
            if t==0: base[k]=v
            elif v>base.get(k,0)+thr: return round(float(t),1),n
    return None,'-'
if __name__=='__main__':
    phi=float(sys.argv[1]) if len(sys.argv)>1 else 0.; P=pieces(); G=kin.state(phi,turns('right')); W=[(n,g,s.transform(G[g])) for n,g,s in P]; W=[(n,g,s,s.bounding_box()) for n,g,s in W]
    SF=[f for q in PARTS.values() for g,f in q['place']]+[f for q in STEEL.values() for g,f in q['place']]
    todo=[(i,'steel') for i,w in enumerate(W) if w[0][0]=='#' and not w[0].startswith('#ball')]+[(i,'cap') for i,w in enumerate(W) if w[0] in('rod_cap','collar_8','cam_roller','grip')]
    seen={}
    for i,k in todo:
        n,g,s,b=W[i]; d=[b[j+3]-b[j] for j in range(3)]
        if k=='steel': ax=comp(G[g],SF[i])[:,2]
        else: ax=np.array([1.,0,0])
        oth=[w for m,w in enumerate(W) if m!=i]
        a,na=free(s,ax,oth); c,nc=free(s,-np.array(ax),oth); key=(n,a,na,c,nc); seen[key]=seen.get(key,0)+1
    for (n,a,na,c,nc),m in seen.items():
        worst=[x for x in(a,c) if x is None or x>3.]
        print('%-18s x%d  forwards %-5s (%s)   backwards %-5s (%s) %s'%(n,m,a,na,c,nc,'   <-- FRICTION ONLY' if None in(a,c) else '  <- check' if worst else ''))
