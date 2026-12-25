"""Lever, keys, bar in the (x,z) plane. Lever pivot at the origin; keys: origin = bar underside on the lane axis, key hangs down (-z)."""
from params import *; from shapes import *
import numpy as np
BR=BALL/2; STOP=TH+1.5; CAP=1.5; KW=E+CAP+RHO+1.8   # capture margin, half width of a write key
def ball_path(n=241,lim=16.5):
    """centre of the detent ball in the lever frame (polar, angle from straight down)"""
    out=[]
    for i in range(n):
        psi=-lim+2*lim*i/(n-1); s=min(abs(psi-k*TH) for k in(-1,0,1))*pi/180*R2
        if abs(psi)>TH: f=s*tan(radians(NOTCH_A))                       # outer flank keeps rising
        else:
            f=s*tan(radians(NOTCH_A)); f=f if f<NOTCH*.75 else NOTCH-(NOTCH*.25)*exp(-(f-NOTCH*.75)/(NOTCH*.25))
        r=R2+f; out.append((r*sin(radians(psi)),-r*cos(radians(psi))))
    return out
ARM_PTS=[(1.7,L),(1.7,31.0),(3.9,13.0),(4.6,4.0)]                      # half width of the arm (back slab) against height
def lever_tail():
    """hub and tail, full 12 mm wide in y"""
    xc=(CELL_X-16.2*sin(radians(STOP)))/cos(radians(STOP))             # tail corner meets the cell wall at STOP
    tail=poly((-4.6,0),(4.6,0),(5.2,-8),(xc,-13.2),(xc,-16.2),(5.4,-19.8),(-5.4,-19.8),(-xc,-16.2),(-xc,-13.2),(-5.2,-8))
    bp=ball_path(); below=Polygon(bp+[(40,-19),(40,-40),(-40,-40),(-40,-19)]).buffer(BR,quad_segs=24)
    g=rnd_in(U(circ(5.2),tail),2.0); g=big(g.difference(below))
    return rnd_in(g,.8).difference(below)
def lever_arm():                                                       # back slab only (y -6..ARM_F)
    return rnd_in(U(circ(RHO,0,L),Polygon([(x,z) for x,z in ARM_PTS]+[(4.6,0)]+[(-4.6,0)]+[(-x,z) for x,z in reversed(ARM_PTS)])),.8)
def nose(low=0.): return U(circ(RHO,0,L),rect(-2.0,L-8,2.0,L)).intersection(rect(-9,L+RHO-NOSE_T-low,9,L+9))   # nose outline; it reaches 'low' further down nearer the arm
def lever(hole=ROD_L+FIT_RUN): return U(lever_arm(),lever_tail()).difference(circ(hole/2))
# ---- keys
DT_MOUTH=9.0; DT_ROOT=13.0; DT_DEPTH=4.2
BUMP=.35; BUMP_Y=4.5                                                   # locking bump on the leaf, distance of its dimple from the bar's middle
def tongue(play=.12,push=.25):
    """dovetail tongue above z=0. A leaf across its top presses on the groove ceiling, so the key stays where it is slid"""
    a=DT_MOUTH/2-play; b=DT_ROOT/2-play; k=(b-a)/(DT_DEPTH-.3)
    g=poly((-a,-.01),(a,-.01),(a+k*2.4,2.4),(-a-k*2.4,2.4))                                   # load bearing part
    leaf=poly((-a-k*2.4,2.3),(-4.6,2.3),(-4.3,3.05),(b-1.1,3.05),(b-1.1,3.9),(b-1.9,DT_DEPTH+push),(b-2.9,DT_DEPTH+push),(b-4.2,3.85),(-a-k*2.4+.1,3.85))
    return U(g,leaf)
def groove_dt(): a=DT_MOUTH/2; b=DT_ROOT/2; return poly((-a,-.01),(a,-.01),(b,DT_DEPTH-.3),(b-.3,DT_DEPTH),(-b+.3,DT_DEPTH),(-b,DT_DEPTH-.3))
def path_write(t):
    """tip centre relative to the seated position while the key comes down: list of (x, z below seat)"""
    tx=t*E; out=[]
    def slope(x):                                                     # lever leans away from target while |x| shrinks
        toward=np.sign(tx-x); return FUN1 if x*toward<-.3 else FUN2
    for sgn in(-1,1):
        x=tx; z=0; pts=[]
        lim=-E-CAP if sgn<0 else E+CAP
        while (x-lim)*sgn<0:
            xn=x+sgn*.1; z+=.1*tan(radians(slope((x+xn)/2))); x=xn; pts.append((x,-z))
        out.append(pts)
    return out[0][::-1]+[(tx,0)]+out[1]
TX=(L+RHO/2)*sin(radians(TH))                                          # where the nose is when the lever leans
BLOCK_H=TOOTH_T+(NOSE_Y+1.3-TOOTH_Y)*tan(radians(BEV))+.6              # height of the toothed block
def bad_of(allow): return [p for p in(-1,0,1) if p not in allow]
def test_teeth(allow,grow=0.):
    """outline of the teeth in (x,z): what a nose sees. grow = extra height of the bevelled top (depends on the overlap in y)"""
    h=TOOTH_T+(NOSE_Y-TOOTH_Y)*tan(radians(BEV))+grow
    return U(*[rect(p*TX-TOOTH_W/2,-KEY_T,p*TX+TOOTH_W/2,-KEY_T+h) for p in bad_of(allow)])
def write_key(t):
    pts=path_write(t); depth=-min(z for _,z in pts); s=SLOT/2-RHO
    seat=-SEAT
    P=[(x,z+seat) for x,z in pts]
    free=Polygon(P+[(P[-1][0],-60),(P[0][0],-60)]).buffer(RHO,quad_segs=24)
    slot=rect(t*E-SLOT/2,seat-1.,t*E+SLOT/2,seat+RHO+(SPARE+.5 if t else SPARE+1.4))   # .5 mm of air for a stroke that comes out too deep (sim/short.py); an upright lever stands 0.7 taller
    g=rect(-KW,-KEY_W,KW,0).difference(U(free,slot))
    g=U(*[q for q in getattr(g,'geoms',[g]) if q.area>2])
    return U(big(g),tongue())
def bell_key(h=KEY_W): return U(rnd_out(rect(-4,-h,4,0),.8),rect(-6.5,-3,6.5,0),tongue())
def put(g,theta): return rot(g,-theta)           # lever at +theta leans to +x
def posz(k): return radians(k*TH)
