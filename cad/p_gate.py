"""Gate plates, slider, hook, groove cam, rollers. Sketches are (y,z) seen from +x, at rest (gate depth 0)."""
from params import *; from reg import *; import cams
GR=7.0; GRC=.3                                         # guide roller radius, clearance per side in its slot
KP=(23.5,64.0); KOUT=7.2                              # hook pivot, angle when out
KG=(31.0,42.0)                                         # guide pin on the hook (hook in)
HRR=4.5; HRL=15.6                                      # roller on the guide pin: halves the friction in the slot. Without it the swinging hook brakes the falling gate (sim/fast.py)
LUG=(26.0,35.0,27.0)                                   # lug z range and outer end
TOE=23.0                                               # inner end of the toe (4 mm under the lug)
SEDGE=14.3                                             # half width of the slider
LP=(0.,ZH); LPD=ROD_M                                  # lift pin (steel) behind the channel
def slot(w,z0,z1): return U(rect(-w,z0,w,z1))
def rslot(w,z0,z1): return U(rect(-w,z0+w,w,z1-w),circ(w,0,z0+w),circ(w,0,z1-w))
def gate_profile(hook=True):
    w=GR+GRC; top=GUZ[0]+DIP+w+1.2; bot=GUZ[1]-5
    body=U(rect(-w-6.3,bot,w+6.3,top+6.3),rect(-25.6,ZEQ-8,0,ZEQ+DIP+9),poly((-25.6,ZEQ+DIP+8.9),(-w-6.3,ZEQ+DIP+27),(0,ZEQ+DIP+27),(0,ZEQ+DIP+8.9)),
           *((circ(8.5,*KP),poly((0,30),(w+6.3,34),(KP[0]+3,KP[1]-7.8),(KP[0]+3,KP[1]+7.8),(w+6.3,KP[1]+24),(0,KP[1]+24))) if hook else ()))
    holes=[rslot(w,GUZ[0]-w,top)]+([rslot(7.,ZC-7.,ZC+DIP+7.8)] if hook else [])+[slot(w,bot-1,GUZ[1]+DIP+.8),circ(w,0,GUZ[1]+DIP+.8)]
    t=mov(rot(rack(MG,8),90),0,0)                       # rack now runs along z, teeth pointing to -y
    r=mov(t,YEQ+MG*ZPEQ/2,ZEQ-pi*MG/2-pi*MG)            # a gap faces the pinion axis at rest
    g=U(rnd_in(rnd_out(body,2),3),r.intersection(rect(-40,ZEQ-9,-20,ZEQ+DIP+10)))
    return g.difference(U(*holes))
def channel(side):
    """block that reaches through the window. local x: 0 = plate face towards the belt, up = towards the belt"""
    h=GATE_GAP+SP_T; y=CHAN; z=7.2
    m=ext(rnd_out(rect(-y,ZH-z,y,ZH+z),.8),h+.01,-.01,head=.4)
    g=GROOVE/2; fl=poly((-y-.1,-g-1),(-y+CHF,-g),(y-CHF,-g),(y+.1,-g-1),(y+.1,g+1),(y-CHF,g),(-y+CHF,g),(-y-.1,g+1))
    cut=ext(mov(fl,0,ZH),GR_D+.1,h-GR_D)
    lead=hull(ext(mov(rect(-y-1,-g,y+1,g),0,ZH),.01,h-.7),ext(mov(rect(-y-1,-g-.6,y+1,g+.6),0,ZH),.01,h+.01))
    return sub(m,cut,lead)
WL_=95.0; WZ0=-9.0; WEIGHTS=((-9.5,5.),(-3.3,4.),(3.3,4.),(9.5,5.))      # left-over rod pieces pressed into the outer face of the far gate: more weight = the gate follows the slider more surely
def weight_grooves():
    """grooves for the rod pieces, open on the outer face (print z=0), with two pairs of crush ribs each"""
    out=[]
    for y,d in WEIGHTS:
        w=d/2+.18; g=box3(y-w,WZ0,-1,y+w,WZ0+WL_+1.,d+.2); lead=hull(box3(y-w-.35,WZ0-.35,-.01,y+w+.35,WZ0+WL_+1.35,0.),box3(y-w,WZ0,.35,y+w,WZ0+WL_+1.,.36))
        rib=[box3(y+s*w-.36,z-1.5,.6,y+s*w+.36,z+1.5,d+.3) for s in(-1,1) for z in(WZ0+22.,WZ0+WL_-21.)]; out.append(add(sub(g,*rib),lead))
    return out
def gate_plate(side='P'):
    """printed outer face down; power side: print x,y = machine y,z and print up = +x. The far one is mirrored and has no hook"""
    m=add(ext(gate_profile(side=='P'),GATE_T,foot=.4),channel(1).translate((0,0,GATE_T)))
    if side!='P': return sub(m,*weight_grooves()).mirror((1,0,0))
    d=GATE_T+GATE_GAP+SP_T-GR_D-1.2
    m=sub(m,ext(mov(ribhole(LPD),*LP),d+1,-1),ext(mov(ribhole(ROD_M),*KP),GATE_T+2,-1))
    return m
def slider_profile():
    w=GR+GRC; cw=8.0+GRC; bot=GUZ[1]-5; top=ZH-LPD/2
    b=rect(-SEDGE,bot,SEDGE,top); lug=poly((0,LUG[0]),(LUG[2],LUG[0]),(LUG[2],LUG[1]-3),(LUG[2]-3,LUG[1]),(SEDGE,LUG[1]+9),(0,LUG[1]+9))
    g=rnd_in(rnd_out(U(b,lug),1.2),1.0)
    g=U(g,rect(LUG[2]-6,LUG[0],LUG[2]-.6,LUG[0]+3))      # keep the working face straight to the end
    return g.difference(U(rslot(cw,ZC-cw,ZC+SDIP+cw+.8),slot(w,bot-1,GUZ[1]+SDIP+.8),circ(w,0,GUZ[1]+SDIP+.8)))
def slider(): return sub(ext(slider_profile(),SL_T,foot=.4,head=.4),ext(mov(ribhole(ROD_S),0,ZC-R0),SL_T+2,-1))
def hook_profile():
    zt=LUG[0]-LOST; x0=LUG[2]+1.2
    g=U(circ(8.2,*KP),poly((KP[0]-6,KP[1]-5),(KP[0]+8.2,KP[1]),(x0+8.3,KP[1]-14),(x0+8.3,zt-6),(x0+5.3,zt-9),(TOE+1.5,zt-9),(TOE,zt-7.5),(TOE,zt),(x0,zt),(x0,LUG[1]+3),(KP[0]-1,KP[1]-12)))
    g=rnd_in(g,.9); return U(g,rect(TOE,zt-3,TOE+3,zt))
def hook(): return sub(ext(hook_profile(),SL_T,foot=.4,head=.4),ext(circ(ROD_M/2+FIT_RUN/2,*KP),SL_T+2,-1),ext(mov(ribhole(ROD_S),*KG),SL_T+2,-1))
def hook_angle(d,r=.3):
    """soft start and stop (share r each) so that the falling gate is not braked by the swing"""
    u=min(1.,max(0.,(d-D_OUT)/(D_IN-D_OUT))); v=1/(1-r); s=v*u*u/2/r if u<r else (v*(u-r/2) if u<1-r else 1-v*(1-u)**2/2/r); return KOUT*(1-s)
def guide_pin(d):
    """machine position of the guide pin when the gate is at depth d"""
    a=radians(hook_angle(d)); u,v=KG[0]-KP[0],KG[1]-KP[1]; return KP[0]+u*cos(a)-v*sin(a),KP[1]+u*sin(a)+v*cos(a)-d
def zslot(clear=.25):
    p=[guide_pin(d) for d in np.r_[np.linspace(-1.5,D_OUT,8),np.linspace(D_OUT,D_IN,30),np.linspace(D_IN,DIP+1.5,12)]]
    return LineString(p).buffer(HRR+clear,quad_segs=16)
def disc():
    b=ext(cams.disc_profile(),DISC_T,foot=.4,head=.4); g=cams.groove_ring()
    m=sub(b,ext(g,GRV+1,DISC_T-GRV)); n=3
    for i in range(n): m=sub(m,ext(cams.groove_ring(.2+.2*(i+1)),.21,DISC_T-.2*(n-i)))      # small chamfer at the mouth
    return sub(m,ext(hexbore(),DISC_T+2,-1))
def roller(od,bore,body,flange,fl_d,extra=0.,lip=0.):
    m=add(cyl(fl_d/2,flange),cyl(od/2,flange+body)) if flange else cyl(od/2,body)
    if lip: m=add(m,cyl(bore/2+2.2,(flange+body)+lip))
    h=(flange+body+lip); m=sub(m,hcyl(bore/2,h+2,z=-1),hcone(bore/2+.4,bore/2-.01,.4,z=-.01))
    return m
def guide_roller(): return roller(2*GR,ROD_S+FIT_RUN,6.4,.8,19)
def slider_roller(): return roller(2*GR,ROD_S+FIT_RUN,8.2,.8,19)
def crank_roller(): return roller(16,ROD_M+FIT_RUN,8.2,.8,22)
def crank_washer(): return sub(cyl(11,.8),hcyl(ROD_M/2+.3,3,z=-1))
def cam_roller(): return roller(2*CR,ROD_S+FIT_RUN,5.2,0,0,lip=.8)
def hook_roller(): return roller(2*HRR,ROD_S+FIT_RUN,HRL,0,0)
def cap(): return sub(add(cyl(9.5,2.2),cyl(6,6)),ext(ribhole(ROD_S,.12),8,-1))
if __name__=='__main__':
    import sys
    import plot2d as p2
    # clearance of the hook against slider and pin slot through match and miss
    H=hook_profile(); S2=slider_profile(); G2=gate_profile(); zs=zslot(); worst=9; bad=[]
    def hk(d): return mov(rot(H,hook_angle(d),KP),0,-d)
    for s,ds in((1,lambda a:cams.gate_match(a)),(0,lambda a:cams.gate_miss(a,4.9)),(0,lambda a:cams.gate_miss(a,3.3))):
        for a in range(0,360,2):
            d=float(ds(a)); q=hk(d); sl=mov(S2,0,-float(cams.slider(a))); ov=q.intersection(sl).area
            if ov>.02: bad.append((s,a,round(d,2),round(ov,2)))
            if not s and 40<a<180: worst=min(worst,q.distance(sl))
            y,z=guide_pin(d); assert zs.buffer(-.2).covers(circ(ROD_S/2,y,z)),(a,d)
            pin=mov(circ(ROD_S/2,*KG),0,0); assert circ(ROD_S/2,y,z).distance(mov(G2,0,-d))>.8,('pin hits gate plate',a,d)
    print('hook/slider overlaps',bad[:6],'smallest gap while the slider leaves without the gate %.2f'%worst)
    if len(sys.argv)>1:
        F,ax=p2.fig(20,9,1,4)
        for a_,(t,d,s) in zip(ax,(('rest',0,0),('match, crank 55',12.8,13.6),('match, down',DIP,SDIP),('miss, slider away',3.9,SDIP))):
            p2.add(a_,mov(G2,0,-d),'#9bd'); p2.add(a_,mov(S2,0,-s),'#fc5',a=.7); p2.add(a_,hk(d),'#e65',a=.85); p2.add(a_,mov(circ(4,*LP),0,-d),'#333'); p2.add(a_,zs,'none'); p2.add(a_,circ(ROD_S/2,*guide_pin(d)),'#000')
            for z in GUZ: p2.add(a_,circ(GR,0,z),'#aaa')
            p2.add(a_,circ(8,0,ZC),'#aaa'); p2.add(a_,mov(circ(CR,0,ZC-R0),0,-s),'#777',a=.4); a_.set_title(t)
        p2.done(F,ax,sys.argv[1])
    D=preview_dir()
    for n,s in dict(gate=gate_plate(),slider=slider(),hook=hook(),disc=disc(),groller=guide_roller(),croller=crank_roller(),camroller=cam_roller(),cap=cap()).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'g',round(s.volume()*1.24e-3,1),[round(x,1) for x in b]); save_stl(s,D+n+'.stl')
