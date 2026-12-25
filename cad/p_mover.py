"""Tape mover: star on a square sleeve, tape gear, two pin drums, recentre disc, move rocker (3 flat parts on two rods)."""
from params import *; from reg import *; from cell import *; import mover, cams
from mover import RPIN,RL,RSTAR,DISC,SQ,PCL
XM=LANE['M']; XT=LANE['T']
FK=29.5; DX=FK*sin(radians(TH))                       # contact height of the fork below the pivot, star shift
STAR_T=4.0; SLV=46.5                                  # star thickness, sleeve length measured from the star's middle
MIDT=2.6; REL=(2.6,8.7); CAR=(8.8,14.8); PEND=3.1     # x planes measured from the lane
TGZ=16; TGW=10.0
def star_part():
    """printed star face down, sleeve up (= +x)"""
    m=add(ext(mover.star(),STAR_T,foot=.8,head=.8),ext(rot(rnd_out(rect(-SQ/2,-SQ/2,SQ/2,SQ/2),.5),TG_PHASE),SLV+STAR_T/2,head=.6))        # the square stands TG_PHASE askew, so that the tape gear itself has no wrong way round
    b=ROD_S+FIT_RUN; return sub(m,cyl(b/2,80,z=-1),cone(b/2+.5,b/2,.5,z=-.01),cone(b/2,b/2+.5,.5,z=SLV+STAR_T/2-.49))
def tape_gear():
    """16T, 5 mm pitch. symmetric about its square hole: it fits both ways round and in all four positions"""
    g=gear(5/pi,TGZ,backlash=.24); g=rot(g,90); sq=rnd_out(rect(-SQ/2-.18,-SQ/2-.18,SQ/2+.18,SQ/2+.18),.3)
    return ext(g.difference(sq),TGW,foot=.6,head=.6)
TG_PHASE=0.                                            # set below from the rack
def rack_phase():
    """rack gaps sit at y = 5 i from the cell boundary (tape_segment). cell centres are at y=0 at rest -> boundary at +-10"""
    c=((YS-10)%5)/5                                    # position of the axis inside the rack pitch, 0 = gap above the axis -> tooth points up
    a=(c*360/TGZ)%(360/TGZ); return a if a<=180/TGZ else a-360/TGZ
TG_PHASE=rack_phase()
def pin_hole(a): return mov(ribhole(ROD_S),RPIN*cos(radians(a)),RPIN*sin(radians(a)))
def carrier(which):
    """pin arm + relieved lock, one print, carrier side down. D1: carrier on +x side (print up = -x). D2: on -x side (print up = +x)"""
    s=-1 if which=='D1' else 1
    a=PIN_REST[which]; q=lambda g: g if s>0 else mir(g,'x')
    arm=U(circ(15.),rot(poly((0,-9),(RPIN,-4.6),(RPIN,4.6),(0,9)),a),circ(3.9,RPIN*cos(radians(a)),RPIN*sin(radians(a))),rot(sector(0,20,120,240),a))
    arm=rnd_in(arm,3).intersection(circ(DISC))
    lk=rot(mover.drum(),a); t=CAR[1]-CAR[0]
    m=add(ext(q(arm),t,foot=.4),ext(q(lk.intersection(circ(RL-.01))),t+REL[1]-REL[0]+(CAR[0]-REL[1]),head=.6))
    a2=radians(a+180); lx,ly=11.4*cos(a2)*s,11.4*sin(a2)
    return sub(m,ext(q(hexbore()),40,-1),ext(below(which[-1],4.4,lx,ly),.8,-.3),ext(q(pin_hole(a)),t+2,.6))      # closed at the back, the pin cannot creep out there
def mid_lock():
    m=ext(circ(RL,n=192),2*MIDT,foot=1.0,head=1.0)      # big lead-ins: the star slides into this lock sideways
    return sub(m,ext(hexbore(),20,-2))
# pin directions at rest: D1 turns by -phi, D2 by +phi; the pin must look at the star at phi = T_star
TST=cams.T['star']
PIN_REST=dict(D1=0.+TST,D2=180.-TST)
# ---- recentre disc on D1 (print up = +x, groove face up)
RC_X=(-84.9,-72.9); RN=(-26.8,-17.5); R0C=-ZS+RN[1]; NOSE=(5.0,6.0); NTIP=-29.3   # nose centre from the pivot, groove radius, nose height/thickness
RCDEPTH=10.4
def rc_half(phi):
    """half width of the groove at crank angle phi (the finger stands straight above the D1 axis)"""
    a=(phi-cams.T['re0'])%360; full=abs(RN[0])*sin(radians(TH))+NOSE[0]/2+.9; nar=NOSE[0]/2+.35
    c0=cams.T['re1']-cams.T['re0']
    if a<c0: u=a/c0; return full+(nar-full)*(u*u*(3-2*u))
    if a<c0+4: return nar
    if a<c0+12: return nar+(full-nar)*(a-c0-4)/8
    return full
def rc_groove(grow=0.):
    n=720; out=[];inn=[]
    for i in range(n):
        phi=360*i/n; t=radians(90+phi); w=rc_half(phi)+grow; out.append(((R0C+w)*cos(t),(R0C+w)*sin(t))); inn.append(((R0C-w)*cos(t),(R0C-w)*sin(t)))
    return Polygon(out).difference(Polygon(inn))
RC_R=R0C+abs(RN[0])*sin(radians(TH))+NOSE[0]/2+.9+2.6
def recentre_disc():
    t=RC_X[1]-RC_X[0]; m=sub(ext(circ(RC_R,n=192),t,foot=.4,head=.4),ext(rc_groove(),RCDEPTH+1,t-RCDEPTH))
    for i in range(3): m=sub(m,ext(rc_groove(.2*(i+1)),.21,t-.2*(3-i)))
    return sub(m,ext(hexbore(),40,-1))
# ---- rocker parts, flat in (x,z), pivot at the origin
TIE=9.0
def tie_hole(): return mov(ribhole(ROD_L),0,TIE)
def m_lever():
    """standard lever plus a grip for the tie rod"""
    prof=U(lever_arm(),circ(4.8,0,TIE)); prof=rnd_in(prof,1.)
    return lever_solid(prof,tie=True)
def lever_solid(arm=None,tie=False):
    """back face down: arm slab 5 thick, hub and tail 12, wedge shaped nose to NOSE_Y"""
    arm=lever_arm() if arm is None else arm; h=LEVER_W/2; ha=h+ARM_F
    m=add(ext(arm,ha,foot=.4),ext(lever_tail(),LEVER_W,foot=.4,head=.4))
    if not tie:
        t=tan(radians(BEV)); zt=L+RHO-NOSE_T; y1=h+NOSE_Y; w=exx(poly((zt,y1),(L+9,y1),(L+9,ha-.5),(zt-(y1-ha+.5)*t,ha-.5)),-9,9); m=add(m,cap(ext(nose(9.),y1),w))
    if tie: m=add(m,ext(circ(4.8,0,TIE),LEVER_W-1))
    m=sub(m,ext(circ((ROD_L+FIT_RUN)/2),40,-1))
    return sub(m,ext(tie_hole(),40,-1)) if tie else m
RA_T=9.0; FO_T=12.0
def recentre_arm():
    x,z=RN; g=U(circ(5.4),circ(4.8,0,TIE),poly((-4.8,TIE),(4.8,TIE),(5,0),(3,-5),(-5,0)),poly((4,-3.5),(-2,-5.4),(-14,z-4.5),(-18.5,z-NOSE[0]/2),(-18.5,z+NOSE[0]/2),(-13,z+7),(-4,3)))
    n=rnd_out(rect(NTIP,z-NOSE[0]/2,-10,z+NOSE[0]/2),.8); g=rnd_in(U(g,n),1.5)
    m=ext(g,RA_T,foot=.4,head=.4)
    m=sub(m,box3(NTIP-1,z-9,NOSE[1],-18.6,z+2.6,RA_T+1))     # nose thinner than the arm so that it fits the round groove, flush with the print bed
    return sub(m,ext(circ((ROD_L+FIT_RUN)/2),40,-1),ext(tie_hole(),40,-1))
def fork():
    """two fingers with rounded bumps that touch the star plate only at depth FK"""
    zb=-FK; half=STAR_T/2+.3; r=2.2; o=10.2; s1=6.4                      # the star's tips swing up to z=-13.3 while the fork leans: the slot widens upwards
    g=U(circ(5.6),circ(4.8,0,TIE),rect(-4.8,0,4.8,TIE),poly((-5.6,1),(5.6,1),(o,-9),(o,-14),(half+r+3.0,zb-1.8),(-half-r-3.0,zb-1.8),(-o,-14),(-o,-9)))
    slot=rnd_out(poly((-3.6,-60),(3.6,-60),(3.6,zb),(s1,-14.5),(s1,-10.8),(-s1,-10.8),(-s1,-14.5),(-3.6,zb)),1.5); g=g.difference(slot)
    for s in(-1,1): g=U(g,circ(r,s*(half+r),zb),poly((s*(half+r),zb-1.8),(s*(half+r+3.0),zb-1.8),(s*(half+r+3.0),zb+1.5),(s*(half+r+.3),zb+2.0)))
    g=rnd_in(g,.5); m=ext(g,FO_T,foot=.4,head=.4)
    return sub(m,ext(circ((ROD_L+FIT_RUN)/2),40,-1),ext(tie_hole(),40,-1))
if __name__=='__main__':
    D=preview_dir()
    print('star shift',round(DX,2),'recentre groove r0',R0C,'disc r',round(RC_R,2),'top at z',round(ZS+RC_R,2),'gear phase',TG_PHASE,'half width wide/narrow',round(rc_half(200),2),rc_half(400))
    # nose stays inside the groove for all lever angles while the groove is wide, and is centred at the end
    n=rnd_out(rect(NTIP,RN[1]-2.5,-10,RN[1]+2.5),1.2)
    for th in(-TH,0,TH):
        c=rot(n,-th).bounds; print('lever %.1f: nose tip x %.2f (disc face %.2f, floor %.2f)'%(th,XM+c[0],RC_X[1],RC_X[1]-RCDEPTH), 'height at the face', [round(v,2) for v in rot(n,-th).intersection(rect(-60,-60,RC_X[1]-XM,60)).bounds[1::2]])
    for n,s in dict(star=star_part(),tgear=tape_gear(),D1=carrier('D1'),D2=carrier('D2'),mid=mid_lock(),rcd=recentre_disc(),mlev=m_lever(),lev=lever_solid(),rarm=recentre_arm(),fork=fork()).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'g',round(s.volume()*1.24e-3,1),[round(x,1) for x in b]); save_stl(s,D+n+'.stl')
