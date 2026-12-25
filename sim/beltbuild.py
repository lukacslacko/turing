"""Building the belt by hand, checked on the solids. One cycle: link A (outer, no bar yet) stands at the chute. A pair (inner link I + the next outer link O on its rear pins) is pushed in
from the inside, right behind A. Then a bar with keys drops into A; one step on; a bar drops into I. All other links behind are still missing."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from params import *; from solid import *; from reg import PARTS,STEEL
import machine as mc, kin, steps as st
def solids(G,skip=lambda g: False):
    W=[(n,g,p['solid'].transform(comp(G[g],F))) for n,p in PARTS.items() for g,F in p['place'] if not skip(g)]
    for n,p in STEEL.items():
        for g,F in p['place']:
            if not skip(g): W.append(('#'+n,g,(M.sphere(p['d']/2,24) if p['len']==0 else M.cylinder(p['len'],p['d']/2,p['d']/2,24)).transform(comp(G[g],F))))
    return W
def move(mv,rest,path):
    hits={}
    for t in path:
        for a in mv:
            d=t(a) if callable(t) else t; s=a[2].translate(tuple(map(float,d))); b=s.bounding_box()
            for q in rest:
                c=q[2].bounding_box()
                if b[0]>c[3] or c[0]>b[3] or b[1]>c[4] or c[1]>b[4] or b[2]>c[5] or c[2]>b[5]: continue
                v=(s^q[2]).volume()
                if v>.3: k=(a[0]+' '+a[1],q[0]+' '+q[1]); hits[k]=max(hits.get(k,0),round(v,1))
    return hits
if __name__=='__main__':
    mc.build(keys=True); G=kin.state(0.,dict(n=0,match=False,stop=0.)); y={i:(G['L%d'%i][1,3],G['L%d'%i][2,3]) for i in range(NBAR)}; up=sorted((i for i in range(NBAR) if y[i][1]>ZD+10),key=lambda i:y[i][0])
    odd=[i for i in up if i%2==1]; A=min(odd,key=lambda i:abs(y[i][0]+20)); nxt=[i for i in up if y[i][0]>y[A][0]+5][:3]; I,O=nxt[0],nxt[1]; print('A',A,y[A],'I',I,y[I],'O',O,y[O])
    behind=[i for i in range(NBAR) if (y[i][1]>ZD+10 and y[i][0]>y[A][0]-1) or (y[i][0]>60)]                    # links that are not there yet, or have no bar
    rest=solids(G,lambda g: (g[0]=='B' and g[1:].isdigit() and int(g[1:]) in behind) or (g[0]=='L' and g[1:].isdigit() and int(g[1:]) in behind and int(g[1:])!=A))
    pair=[w for w in solids(G) if w[1] in('L%d'%I,'L%d'%O)]; mid=(XBAR[0]+XBAR[1])/2
    print('pair pushed in from the inside:',move(pair,rest,[(lambda a,t=t: (t*(1 if a[2].bounding_box()[0]<mid else -1),0,0)) for t in np.arange(0,30,1.)]))
    rest2=rest+pair; bar=[w for w in solids(G) if w[1]=='B%d'%A]; print('bar with keys into A:',move(bar,rest2,[(0,0,t) for t in np.arange(0,78,2.)]))
    # how much room is there between the two sides for a hand?
    print('room between the left and the right inner links:',round(min(w[2].bounding_box()[0] for w in pair if w[2].bounding_box()[0]>mid)-max(w[2].bounding_box()[3] for w in pair if w[2].bounding_box()[0]<mid),1),'mm')
