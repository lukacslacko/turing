"""lists downward faces above the bed that are flatter than 45 deg, with the longest free span (bridge) of each patch"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, trimesh, machine as mc
from solid import *; from reg import PARTS
mc.build()
for k,p in PARTS.items():
    v,f=mesh(p['solid']); t=trimesh.Trimesh(v,f,process=True); n=t.face_normals; zc=t.triangles_center[:,2]
    bad=(n[:,2]<-.75)&(t.triangles[:,:,2].min(1)>.15)
    if t.area_faces[bad].sum()<2: continue
    idx=np.where(bad)[0]; adj=t.face_adjacency; m=bad[adj].all(1); comps=trimesh.graph.connected_components(adj[m],nodes=idx); rows=[]
    for c in comps:
        A=t.area_faces[c].sum()
        if A<2: continue
        q=t.triangles[c].reshape(-1,3); pts=q[:,:2]; h=trimesh.convex.ConvexHull(pts) if False else None
        from shapely.geometry import MultiPoint; from shapely.ops import unary_union; from shapely.geometry import Polygon
        g=unary_union([Polygon(x[:,:2]).buffer(.001) for x in t.triangles[c]]); r=0; 
        w=g; 
        while not w.is_empty and r<30: r+=.25; w=g.buffer(-r)
        rows.append((round(float(q[:,2].min()),1),round(float(A)),round(2*r,1),[round(float(x),1) for x in g.centroid.coords[0]]))
    if rows: print('%-18s'%k,'; '.join('z %.1f area %d width %.1f at %s'%r for r in sorted(rows,key=lambda r:-r[1])[:6]),'' if len(rows)<=6 else '(+%d)'%(len(rows)-6))
