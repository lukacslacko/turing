"""axial stacks: what sits next to what along every shaft, with gaps (material within r < 13 mm of the axis)"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, machine as mc, p_drive as dr
from solid import *; from reg import PARTS,STEEL; from params import *
mc.build(keys=False)
AXS=dict(dr.AX); AXS['GU']=(0.,GUZ[0]); AXS['GL']=(0.,GUZ[1])
for n,(y,z) in AXS.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    core=M.cylinder(400,12.5,12.5,64).transform(frame((0,1,0),(0,0,1),(1,0,0),(-250,y,z))); rows=[]
    for k,p in PARTS.items():
        if k in('bar','link_I','link_O','wedge'): continue
        for g,F in p['place']:
            s=p['solid'].transform(F); b=s.bounding_box()
            if b[1]>y+13 or b[4]<y-13 or b[2]>z+13 or b[5]<z-13: continue
            q=s^core
            if q.volume()<5: continue
            b=q.bounding_box(); rows.append((round(b[0],2),round(b[3],2),k,g))
    print('==',n)
    for r in sorted(rows): print('   %8.2f %8.2f  %-18s %s'%r)
