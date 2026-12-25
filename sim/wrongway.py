"""What if a tie or post is pushed in turned by 90, 180 or 270 degrees? Lists what it would hit over a full turn, and how low it hangs."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from params import *; from solid import *; from reg import PARTS,STEEL
import machine as mc, kin, p_frame as fr
mc.build(keys=True)
def allsolids(G): 
    return [(n,i,p['solid'].transform(comp(G[g],F))) for n,p in PARTS.items() for i,(g,F) in enumerate(p['place'])]+[('#'+n,i,(M.sphere(p['d']/2,24) if p['len']==0 else M.cylinder(p['len'],p['d']/2,p['d']/2,24)).transform(comp(G[g],F))) for n,p in STEEL.items() for i,(g,F) in enumerate(p['place'])]
poses=[kin.state(float(phi),dict(n=2,match=True,stop=0.,S1=(1,None),S2=(0,None),M=-1,Mprev=1)) for phi in(0,60,118,170,225,260,300,340)]; W=[allsolids(G) for G in poses]
low=min(PARTS[n]['solid'].transform(PARTS[n]['place'][0][1]).bounding_box()[2] for n in('side_plate_power','side_plate_far')); print('feet of the side plates at z %.1f'%low)
for n in('tie_long','tie_short'):
    for i,(g,F) in enumerate(PARTS[n]['place']):
        s=PARTS[n]['solid'].transform(F); nm=('%s %d'%(n,i)) if n=='tie_long' else 'post '+'ABCDE'[i]; c=((fr.TIES+fr.FEET)[i] if n=='tie_long' else list(fr.POSTS.values())[i])
        for a in(90,180,270):
            q=s.translate((0,-c[0],-c[1])).rotate((a,0,0)).translate((0,c[0],c[1])); b=q.bounding_box(); hits={}
            for X in W:
                for m,j,o in X:
                    if (m,j)==(n,i) or m=='wedge': continue
                    d=o.bounding_box()
                    if b[0]>d[3] or d[0]>b[3] or b[1]>d[4] or d[1]>b[4] or b[2]>d[5] or d[2]>b[5]: continue
                    v=(q^o).volume()
                    if v>5: hits[m]=max(hits.get(m,0),round(v))
            print(nm,'turned',a,'lowest z %.1f'%b[2],hits or 'hits nothing')
