"""2D helpers (shapely). Coordinates are whatever plane the part is printed flat in."""
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity as af
from math import *
def circ(r,x=0,y=0,n=64): return Point(x,y).buffer(r,quad_segs=n//4)
def rect(x0,y0,x1,y1): return box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))
def poly(*p): return Polygon(p)
def U(*a): return unary_union([x for x in a if x is not None])
def rot(g,deg,o=(0,0)): return af.rotate(g,deg,origin=o)
def mov(g,x=0,y=0): return af.translate(g,x,y)
def mir(g,axis='x',o=(0,0)): return af.scale(g,-1,1,origin=o) if axis=='x' else af.scale(g,1,-1,origin=o)
def rnd(g,r): return g.buffer(-r).buffer(2*r).buffer(-r)        # round convex and concave corners
def rnd_out(g,r): return g.buffer(-r).buffer(r)                 # convex only
def rnd_in(g,r): return g.buffer(r).buffer(-r)                  # concave only
def ring(r1,r0,x=0,y=0): return circ(r1,x,y,128).difference(circ(r0,x,y,96))
def hexa(af_,rot_=0):                                            # hexagon by across-flats
    R=af_/2/cos(pi/6); return Polygon([(R*cos(radians(rot_+60*i)),R*sin(radians(rot_+60*i))) for i in range(6)])
def arc(r,a0,a1,n=48,x=0,y=0): return [(x+r*cos(radians(a0+(a1-a0)*i/n)),y+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def sector(r0,r1,a0,a1,n=64): return Polygon(arc(r1,a0,a1,n)+(arc(r0,a1,a0,n) if r0>0 else [(0,0)]))
def big(g): return max(g.geoms,key=lambda q:q.area) if isinstance(g,MultiPolygon) else g
def gear(m,z,pa=20.,backlash=0.15,clear=0.25,n=10,shift=0.):
    """Involute spur gear, tooth 0 centred on +x. backlash = total thinning at the pitch line."""
    rp=m*z/2; rb=rp*cos(radians(pa)); ra=rp+m*(1+shift); rf=rp-m*(1+clear)+m*shift
    inv=lambda a: tan(a)-a
    s=(pi*m/2-backlash)/rp/2+2*shift*tan(radians(pa))/z+inv(radians(pa))
    half=[]; r0=max(rb,rf)
    for i in range(n+1):
        r=r0+(ra-r0)*i/n; a=acos(min(1,rb/r)); half.append((r,s-inv(a)))
    pts=[]
    for k in range(z):
        c=2*pi*k/z
        L=[(rf*cos(c-half[0][1]),rf*sin(c-half[0][1]))] if rf<rb else []
        L+=[(r*cos(c-t),r*sin(c-t)) for r,t in half]
        R=[(r*cos(c+t),r*sin(c+t)) for r,t in reversed(half)]
        if rf<rb: R+=[(rf*cos(c+half[0][1]),rf*sin(c+half[0][1]))]
        pts+=L+R
    return Polygon(pts).buffer(0).union(circ(rf+.01,n=128)).buffer(0)
def rack(m,n,pa=20.,backlash=0.15,clear=0.25,base=3.):
    """Rack along x, teeth pointing +y, pitch line y=0, tooth 0 centred at x=0."""
    p=pi*m; t=tan(radians(pa)); w=(p-2*backlash)/4; g=[rect(-p/2,-1.25*m-base,(n-.5)*p,-m*(1+clear))]
    for i in range(n):
        x=i*p; g.append(poly((x-w-m*(1+clear)*t,-m*(1+clear)),(x+w+m*(1+clear)*t,-m*(1+clear)),(x+w-m*t,m),(x-w+m*t,m)))
    return U(*g)
def text2d(s,h):
    """letters as one shape, h = height of a capital, centred"""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    import os; f=FontProperties(fname=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'docs/fonts/Rubik-Bold.ttf')); g=None
    for c in TextPath((0,0),s,size=100,prop=f).to_polygons(): q=Polygon(c).buffer(0); g=q if g is None else g.symmetric_difference(q)
    b=g.bounds; g=af.scale(af.translate(g,-(b[0]+b[2])/2,-(b[1]+b[3])/2),h/70.,h/70.,origin=(0,0)); return g.simplify(.02)
def below(s,h,x=0,y=0): return mov(mir(text2d(s,h),"x"),x,y)      # same, readable when you look at the face that was printed on the bed
