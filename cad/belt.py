"""Belt profiles in the (y,z) plane. Link frame: u along travel, v OUTWARD from the loop, hinge line v=0, pins at u=+-10."""
from params import *; from shapes import *
import numpy as np
EYE=4.2; VIN=-8.6; SLOT_U=BAR_W/2+.3; HOLE=PIN+.3
def stud(): return rect(-BAR_W/2,-STUD_T/2,BAR_W/2,STUD_T/2)
SCL=.30                   # clearance of the drum teeth around the links
RAISE=0.                  # the drum flats carry the links this much further out: tooth pitch > chain pitch, so a new tooth always drops in with room
LAG=1.3                   # a link coming onto the drum may lag this much (hinge play of the pulled chain)
FLOAT=.5                  # extra room around pins and studs on the drums (the drum carries the links there, not the groove)
import os; globals().update(eval('dict('+os.environ.get('BELT','')+')'))        # design variants for the simulations: BELT='RAISE=0.,LAG=1.3'
def link(kind):
    """inner (I, carries the pins) and outer (O) links. The leaning lower ends are the flanks the drum teeth push on"""
    body=U(circ(EYE,-P/2),circ(EYE,P/2),rect(-P/2,-EYE,P/2,EYE),poly((-8.5,VIN),(8.5,VIN),(P/2+1.9,0),(P/2+1.9,LEG-2),(P/2-.6,LEG),(-P/2+.6,LEG),(-P/2-1.9,LEG-2),(-P/2-1.9,0)))
    slot=U(rnd_out(rect(-SLOT_U,-STUD_T/2-.15,SLOT_U,LEG+5),1.05),poly((-SLOT_U,LEG-3),(-SLOT_U-2,LEG+1),(SLOT_U+2,LEG+1),(SLOT_U,LEG-3)))
    b=rnd(big(body.difference(slot)),.6)
    if kind=='O': b=b.difference(U(circ(HOLE/2,-P/2),circ(HOLE/2,P/2)))
    return b
# --- chain kinematics; drum frames: axis at (+-YD, 0) here, z up. path runs +y on the lower run
LTOT=4*YD+2*pi*RP
def path(s):
    s%=LTOT
    if s<2*YD: return np.array([-YD+s,-RP])
    s-=2*YD
    if s<pi*RP: a=s/RP; return np.array([YD+RP*sin(a),-RP*cos(a)])
    s-=pi*RP
    if s<2*YD: return np.array([YD-s,RP])
    s-=2*YD; a=s/RP; return np.array([-YD-RP*sin(a),RP*cos(a)])
def step(s,sgn=1,chord=P):
    lo,hi=chord*.9,chord*1.2; p=path(s)
    for _ in range(45):
        m=(lo+hi)/2
        if np.hypot(*(path(s+sgn*m)-p))<chord: lo=m
        else: hi=m
    return s+sgn*lo
def _s0():  # arc angle of the first pin on the drive drum when a bar is centred at y=0
    s=YD+P/2
    while s<2*YD: s=step(s)
    return (s-2*YD)/RP
A0=_s0()
_CH={}                    # link length of the rest of the chain that makes the loop close exactly
LEAD=globals().get('LEAD',3.2)       # the drum teeth stand this far (mm along the belt) ahead, to make up for hinge play in the pulled lower run
BACK=globals().get('BACK',2.2)                  # a pushed link really stands this much behind its middle position between the teeth (from sim/beltstop.py)
STRETCH=.2                # play per hinge in the pulled part (hole play .15 + print)
def pins(adv,real=False):
    """adv = belt advance in bars (drive drum turned adv*45 deg). Returns pin positions s for links; link j joins pin j and j+1.
    Link 0 is centred on the reading line at adv=0; belt moves +y.  real=True: the 8 links before the drum are pulled apart by the hinge play"""
    a=A0+radians(45)*adv+((LEAD-BACK)/RP if real else 0.); base=2*YD+a*RP; S={}
    n0=int((YD-P/2)/P)+2; pull=8 if real else 0                                   # n0: index of the reference pin on the drum at adv=0
    key=(round(adv%1.,4),real)
    if key not in _CH:
        lo,hi=P*.98,P*1.02
        for _ in range(34):
            c=(lo+hi)/2; s=base
            for j in range(pull): s=step(s,-1,P+STRETCH)
            for _j in range(NBAR-pull): s=step(s,-1,c)
            if s>base-LTOT: lo=c
            else: hi=c
        _CH[key]=(lo+hi)/2
    c=_CH[key]; S[n0]=s=base
    for m in range(n0+1,n0+NBAR//2+3): s=step(s,1,c); S[m]=s
    s=base
    for m in range(n0-1,n0-NBAR//2+1,-1): s=step(s,-1,P+STRETCH if n0-1-m<pull else c); S[m]=s
    return S
def poses(adv,real=False):
    """pose of every link: (y,z,angle deg of travel direction) by link number (mod NBAR)"""
    S=pins(adv,real); ks=sorted(S); out={}
    for i in ks[:-1]:
        a,b=path(S[i]),path(S[i+1]); c=(a+b)/2; out.setdefault(i%NBAR,(c[0],c[1],degrees(atan2(b[1]-a[1],b[0]-a[0]))))
    return out
def place(g,pose):   # link frame (u,v outward) -> (y,z). outward is to the right of travel direction
    y,z,t=pose; return mov(rot(mir(g,'y'),t),y,z)
def sprocket(kind,clear=None,r_out=21.4):
    """drum plate that runs in the plane of the inner (I) or outer (O) links: four wide teeth, each one between two links of its own plane.
    generated as the envelope of the moving links and studs, drawn in the drum frame at rest (adv=0)"""
    clear=SCL if clear is None else clear; L=link(kind); cut=[]; par='IO'.index(kind)
    for k in range(121):
        adv=k/60
        for i,ps in poses(adv).items():
            if ps[0]>YD-45:
                q=[stud()]
                if i%2==par:
                    q.append(L)
                    if ps[1]<0 and ps[0]<YD+P/2*.95: q+=[mov(L,-x) for x in(.4,.8,LAG)]        # a link that is just coming in may lag: the tooth must drop in behind it, not on it
                for a in q: cut.append(rot(mov(place(a,ps),-YD,0),-45*adv).buffer(clear))
    c=U(*cut); c=U(*[rot(c,90*i) for i in range(4)])
    g=big(circ(r_out,n=256).difference(c)); f=AP+VIN+RAISE
    if RAISE>0: g=U(g,rot(rect(-f,-f,f,f),degrees(A0)-22.5+45*par).intersection(circ(r_out-1.,n=128)))      # flats for the links of this plane
    return rnd_out(big(g),.8)
DRUM0=22.5-degrees(A0)           # the teeth stand at exact multiples of 45 deg to the key when the drum is turned on by this much
def sprocket_sym(kind):
    """drum plate with the key pointing up (+y). left-right symmetric: the same plate fits both sides of the machine"""
    g=rot(sprocket(kind),DRUM0); return big(g.intersection(mir(g,'x')).intersection(mir(g,'y')).intersection(rot(g,90)))
def groove(clear=.3):
    """swept area of pins and studs. the clearance grows slowly from the straight runs towards the drums, so nothing meets a step"""
    g=[]
    def room(y): t=max(0.,min(1.,(abs(y)-(YD-24))/20)); return clear+FLOAT*t*t*(3-2*t)
    for k in range(60):
        for ps in poses(k/60).values():
            for e in(circ(PIN/2,-P/2),circ(PIN/2,P/2),stud()): e=place(e,ps); g.append(e.buffer(room(e.centroid.x)))
    return rnd_in(rnd_out(U(*g),.3),4.0)
if __name__=='__main__':
    p=poses(0); print('links',len(p),'link0',[round(x,3) for x in p[0]],'A0',round(degrees(A0),3))
    for a in (0,.25,.5,.75,1): q=poses(a); print(a,[round(q[0][i],3) for i in range(3)],'link23',round(q[23][0],3))
    from plot2d import *
    import sys
    F,ax=fig(20,10,1,2)
    for j,k in enumerate('IO'):
        sp=sprocket(k); r=[hypot(*c) for c in sp.exterior.coords]; print(k,'sprocket area',round(sp.area,1),'outer r',round(max(r),2),'min r',round(min(r),2),'parts',sp.geom_type)
        add(ax[j],sp,'#e63b16')
        for i,ps in poses(0).items():
            if ps[0]>YD-45:
                for n,c in(('I','#2456e6'),('O','#888')):
                    if 'IO'[i%2]==n: add(ax[j],mov(place(link(n),ps),-YD,0),c if n==k else '#ddd',a=.6 if n==k else .3)
                add(ax[j],mov(place(stud(),ps),-YD,0),'#fc5')
        ax[j].set_xlim(-45,45); ax[j].set_ylim(-45,45); ax[j].set_aspect('equal')
    F.savefig(sys.argv[1] if len(sys.argv)>1 else '/tmp/x.png',dpi=70)
    gr=groove(); print('groove bounds',[round(b,2) for b in gr.bounds],'holes',len(getattr(gr,'interiors',[])))
