"""Thin layer over manifold3d. Lengths mm."""
import numpy as np, manifold3d as m3
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
from shapes import *
M=m3.Manifold
def cs(g):
    c=[]
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon' or q.area<1e-6: continue
        q=orient(q); c.append(np.array(q.exterior.coords)[:-1]); c+=[np.array(i.coords)[:-1] for i in q.interiors]
    return m3.CrossSection(c)
def ext(g,h,z=0.,foot=0.,head=0.):
    """extrude shapely polygon; foot/head = small 45 deg chamfer at bottom/top edge made of 0.2 mm steps"""
    parts=[]; z0=0.; z1=h
    n=int(round(foot/.2)); k=int(round(head/.2))
    for i in range(n): parts.append(M.extrude(cs(g.buffer(-(foot-.2*i),join_style=2)),.2001).translate((0,0,.2*i))); z0=.2*(i+1)
    for i in range(k): parts.append(M.extrude(cs(g.buffer(-.2*(i+1),join_style=2)),.2001).translate((0,0,h-head+.2*i-.0001))); z1=h-head
    parts.append(M.extrude(cs(g),z1-z0).translate((0,0,z0)))
    return add(*parts).translate((0,0,z))
def add(*a): return M.batch_boolean([x for x in a if x is not None],m3.OpType.Add)
def sub(a,*b): return M.batch_boolean([a]+[x for x in b if x is not None],m3.OpType.Subtract)
def cap(a,b): return a^b
def cyl(r,h,x=0,y=0,z=0,n=96): return M.cylinder(h,r,r,n).translate((x,y,z))
def cone(r0,r1,h,x=0,y=0,z=0,n=96): return M.cylinder(h,r0,r1,n).translate((x,y,z))
def hcyl(r,h,x=0,y=0,z=0):
    """hole in a round part. 83 corners and a slight twist: circles inside each other with corners in the same directions can hang the slicer (its Voronoi step)"""
    return M.cylinder(h,r,r,83).rotate((0,0,1.7)).translate((x,y,z))
def hcone(r0,r1,h,x=0,y=0,z=0): return M.cylinder(h,r0,r1,83).rotate((0,0,1.7)).translate((x,y,z))
def box3(x0,y0,z0,x1,y1,z1): return M.cube((abs(x1-x0),abs(y1-y0),abs(z1-z0))).translate((min(x0,x1),min(y0,y1),min(z0,z1)))
def hull(*a): return M.batch_hull(list(a))
def T(rows): return np.array(rows,float)
# rigid transforms, 3x4: columns = images of print axes, last = translation
def frame(ex,ey,ez,o=(0,0,0)): return np.c_[np.array(ex,float),np.array(ey,float),np.array(ez,float),np.array(o,float)]
def comp(A,B): R=A[:,:3]@B[:,:3]; return np.c_[R,A[:,:3]@B[:,3]+A[:,3]]
def inv(A): R=A[:,:3].T; return np.c_[R,-R@A[:,3]]
def rotx(deg,o=(0,0,0)): c,s=cos(radians(deg)),sin(radians(deg)); R=np.array([[1,0,0],[0,c,-s],[0,s,c]]); o=np.array(o,float); return np.c_[R,o-R@o]
def roty(deg,o=(0,0,0)): c,s=cos(radians(deg)),sin(radians(deg)); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); o=np.array(o,float); return np.c_[R,o-R@o]
def rotz(deg,o=(0,0,0)): c,s=cos(radians(deg)),sin(radians(deg)); R=np.array([[c,-s,0],[s,c,0],[0,0,1]]); o=np.array(o,float); return np.c_[R,o-R@o]
def tr(x=0,y=0,z=0): return np.c_[np.eye(3),[x,y,z]]
ID=tr()
# standard print->machine frames.  YZ parts: print (x,y,z) = machine (y,z,+-x);  XZ parts: print (x,y,z)=machine (x,z,-y)
def YZ(x0,up=1): return frame((0,1,0),(0,0,1),(1,0,0),(x0,0,0)) if up>0 else None   # print up = +x (right handed: y x z = x)
def XZ(y0): return frame((1,0,0),(0,0,1),(0,-1,0),(0,y0,0))                          # print up = -y
def mesh(m): q=m.to_mesh(); return np.asarray(q.vert_properties)[:,:3].astype(float),np.asarray(q.tri_verts)
def vol(m): return m.volume()
def hexhole(af_=14.0,fit='fix'):
    """hex bore polygon. fix: loose hole with crush ribs near the flat ends; slide: plain clearance; run: n/a"""
    if fit=='slide': return hexa(af_+2*.22)
    h=hexa(af_+2*.17); flat=af_/2/cos(pi/6)
    rib=[]
    for k in range(6):
        for s in(-1,1): rib.append(rot(poly((af_/2-.13,s*flat*.38),(af_/2+.6,s*flat*.38-.75),(af_/2+.6,s*flat*.38+.75)),30+60*k))
    return h.difference(U(*rib))
def preview_dir():
    """out/tmp/: here a part file writes its pieces when it is started on its own"""
    import os; d=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/out/tmp/'; os.makedirs(d,exist_ok=True); return d
def save_stl(m,name):
    v,f=mesh(m); a=v[f]; n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    d=np.zeros(len(f),dtype=[('n','<3f4'),('v','<9f4'),('a','<u2')]); d['n']=n; d['v']=a.reshape(-1,9)
    open(name,'wb').write(b'\0'*80+np.uint32(len(f)).tobytes()+d.tobytes())
def exy(g,y0,y1,**k): return ext(g,y1-y0,**k).transform(frame((1,0,0),(0,0,1),(0,-1,0),(0,y1,0)))   # XZ polygon swept along y (machine frame)
def exx(g,x0,x1,**k): return ext(g,x1-x0,**k).transform(frame((0,1,0),(0,0,1),(1,0,0),(x0,0,0)))    # YZ polygon swept along x
def tear(r,x=0,y=0): return U(circ(r,x,y,48),mov(poly((-r*sin(pi/4),r*cos(pi/4)),(0,r*1.4142),(r*sin(pi/4),r*cos(pi/4)),(0,0)),x,y))  # hole whose roof prints without sagging
# ---- keyed hex: one flat (facing +y of the sketch, = up in the machine at rest) has a groove in the tube and a rib in every bore
KEYW=2.6; KEYD=1.3
def hextube(af_=14.0): return hexa(af_).difference(rect(-KEYW/2,af_/2-KEYD,KEYW/2,af_))
def hexbore(af_=14.0,gap=.17,ribs=True):
    h=hexa(af_+2*gap); flat=af_/2/cos(pi/6); r=[rect(-KEYW/2+.2,af_/2-KEYD+.3,KEYW/2-.2,af_)]
    if ribs:
        for k in range(6):
            for s in(-1,1):
                if k==1: q=.62                                        # keep clear of the groove
                else: q=.40
                r.append(rot(poly((af_/2-.10,s*flat*q),(af_/2+.6,s*flat*q-.7),(af_/2+.6,s*flat*q+.7)),30+60*k))
    return h.difference(U(*r))
def ribhole(d,grip=.10,n=4,gap=.15):
    """round hole that grips a steel rod with small crush ribs"""
    g=circ(d/2+gap,n=48); return g.difference(U(*[rot(poly((d/2-grip,0),(d/2+.6,-.75),(d/2+.6,.75)),45+360/n*k) for k in range(n)]))
def tearhole(r):
    """horizontal round hole with a flat-topped roof that prints clean (up = +y of the sketch)"""
    return tear(r).intersection(rect(-2*r,-2*r,2*r,r*1.12))
