"""Shafts, bushings, gears, Geneva, equaliser, crank, ratchet. Sketches (y,z) seen from +x, rest pose, local origin on the shaft."""
from params import *; from reg import *; import belt, cams
JR=10.0                                              # journal radius of the bushings
CORE=ROD_M/2+.12
LIP_T=1.2                                            # wall that closes the outer end of a tube (6 mm hole left to push the rod out again)
def tube(length,core=True,lip=False,grip=0.):
    """hex tube printed lying on the flat opposite the key groove. print x = along the shaft, print y = -machine y.. see F_TUBE"""
    g=hextube(); g=g.difference(tearhole(CORE)) if core else g
    m=ext(g,length)                                   # sketch x,y ; z along the shaft
    if lip: m=add(m,ext(hextube().difference(tearhole(3.0)),LIP_T if lip is True else lip))                                          # the rod stops here
    if grip: m=add(m,*[ext(rot(poly((ROD_M/2-.07,0),(CORE+.5,-.8),(CORE+.5,.8)),a),grip) for a in(0,180,270)])   # three ridges hold the rod
    c=.6                                              # chamfered ends help the bushings on
    big_=ext(circ(20),length); 
    end=lambda z0,s: sub(ext(circ(20),c,0),hull(ext(hexa(14.0-2*c),.01,0 if s>0 else c-.01),ext(hexa(14.0),.01,c-.01 if s>0 else 0))).translate((0,0,z0))
    m=sub(m,end(-.001,1),end(length-c+.001,-1))
    return m.transform(frame((0,1,0),(0,0,1),(1,0,0),(0,0,HEX/2)))      # lie down: sketch y (key) up, shaft along print x
def F_tube(x0,y,z):
    """print pose -> machine: shaft along +x starting at x0, key up"""
    return frame((1,0,0),(0,1,0),(0,0,1),(x0,y,z-HEX/2))
def tag(t,h=4.4,r=11.3): return ext(below(t,h,0,-r),.8,-.3)           # letter in the face that lies on the bed, .5 deep, below the bore
def bushing(length,flange=1.6,fr=14.0,name=None):
    """round journal on the hex. flange at the bottom keeps the shaft in place"""
    m=add(cyl(fr,flange),cyl(JR-FIT_RUN/2,flange+length)) if flange else cyl(JR-FIT_RUN/2,length)
    m=sub(m,ext(hexbore(),flange+length+2,-1))
    if name: m=sub(m,tag(name,3.6,11.2))
    top=flange+length; return sub(m,sub(cyl(JR+1,.6,z=top-.6),cone(JR-FIT_RUN/2,JR-FIT_RUN/2-.6,.6,z=top-.6)))
def sleeve(length,r=10.0,grip=False): return sub(cyl(r,length),ext(hexbore(gap=.25,ribs=grip),length+2,-1))      # spacer on a hex tube
def ring_spacer(length,r,bore): return sub(cyl(r,length),hcyl(bore/2,length+2,z=-1))
def cap8(): return sub(cyl(9,6),ext(ribhole(ROD_M,.12),8,-1))                      # push-on collar for an 8 mm rod
def hexbar(length): return tube(length,False)
def spokes(r_out,r_in,n=5,web=7.,rnd_=3.):
    g=ring(r_out,r_in); 
    for k in range(n): g=g.difference(rot(rect(0,-web/2,r_out+5,web/2),360/n*k+90))
    return rnd_out(g,rnd_)
def mark(r,a,d=2.2): return circ(d/2,r*cos(radians(a)),r*sin(radians(a)),24)
# --- the four 38T gears. phase = direction (deg) of a tooth at rest; marks = list of (angle) where a dot sits near the rim
_g38=None
def gear38():
    global _g38
    if _g38 is None: _g38=gear(MG,Z1,backlash=.24)
    return _g38
AX=dict(C=(0.,ZC),D1=(YD1,ZS),D2=(YD2,ZS),G=(YG,ZG),DR=(YD,ZD),ID=(-YD,ZD),EQ=(YEQ,ZEQ),ST=(YS,ZS))
def direction(a,b): return degrees(atan2(AX[b][1]-AX[a][1],AX[b][0]-AX[a][0]))
PT=360/Z1
def phases():
    """tooth direction of each gear so that all three meshes are right at rest"""
    ph={'C':90.}                                      # crank gear: a tooth points up
    for a,b in(('C','D1'),('D1','D2'),('C','G')):
        t=direction(a,b); off=((t-ph[a])/PT)%1.       # position of the contact line inside the pitch of gear a (0 = tooth)
        ph[b]=t+180+(off+.5)*PT                       # other gear turns the opposite way: its gap must face a's tooth
        ph[b]=ph[b]%PT
    return ph
PH=phases()
def gear_prof(name,web=True):
    g=rot(gear38(),PH[name]); g=g.difference(spokes(30.5,14.5)) if web else g
    return g
MESH=(('C','D1'),('D1','D2'),('C','G'))
def gear_marks(name):
    out=[]
    for k,(a,b) in enumerate(MESH):
        if name in(a,b):
            t=direction(a,b) if name==a else direction(b,a)
            for i in range(k+1): out.append(mark(34.2,t+(i-k/2)*4.6,1.9))     # one, two or three dots per mesh
    return U(*out)
def crank_gear(name,sides=1):
    """hex bored 38T gear, dots on both faces"""
    m=ext(gear_prof(name),GEAR_T,foot=.4,head=.4); mk=gear_marks(name)
    m=sub(m,ext(hexbore(),GEAR_T+2,-1),tag(name[-1])); return sub(m,ext(mk,1.0,GEAR_T-.8),ext(mk,1.0,-.2))      # the letter (C, 1, 2) faces outwards
# --- Geneva, external, NDRUM slots
GP=5.0                                               # steel pin
def geneva_geom():
    a=pi/NDRUM; rp=CGEN*sin(a); rw=CGEN*cos(a); lock=rp-GP/2-2.6; depth=CGEN-rp-GP/2-.35; return rp,rw,lock,depth
MOUTH=(1.3,3.0,1.3,3.0)                              # slot mouth: width and depth of the slope on the trailing side, the same on the leading side. (a wider one is worse: the wheel then runs further ahead)
def geneva_wheel():
    """slots at 22.5 + 45k to the line of centres when locked. drawn so that at rest a lock arc faces the driver"""
    wt,dt,wl,dl=MOUTH
    rp,rw,lock,depth=geneva_geom(); g=circ(rw+GP*.1,n=256)
    sl=U(rect(depth,-GP/2-.2,rw+9,GP/2+.2),circ(GP/2+.2,depth,0),poly((rw-dt,-GP/2-.2),(rw+3,-GP/2-.2-wt*(dt+3)/dt),(rw+3,GP/2+.2+wl*(dl+3)/dl),(rw-dl,GP/2+.2)))
    for k in range(NDRUM):
        g=g.difference(rot(sl,22.5+45*k)).difference(circ(lock+.3,CGEN*cos(radians(45*k)),CGEN*sin(radians(45*k)),160))
    g=rnd_out(big(g),.5); return rot(g,direction('DR','G'))
GPLAY=.7                                             # play of the pin in the slot + of the wheel's bearing: in the middle the relief must also clear a wheel that lags or leads by this much
GREL=(28.,48.,.65,(.05,.10),(.30,.25))               # relief: full width .65 up to 28 deg from the middle, narrow from 48 deg on: (width, lead/lag in deg that is still cleared) while the pin comes in, and while it leaves
def geneva_lock(rel=None):
    """lock disc with the relief for the turning wheel. pin direction = +x of this sketch. sim/genevaphys.py:
    - in the middle a wide relief, otherwise pin and disc wedge a wheel that lags by its play
    - near the ends the wheel hardly moves, so the relief stays narrow there: the disc then still holds the wheel while the pin is already coming into the slot"""
    d0,d1,cm,ein,eout=rel or GREL; rp,rw,lock,depth=geneva_geom(); g=circ(lock,n=256); w0=rot(geneva_wheel(),-direction('DR','G')); cut=[]; lim=90-180/NDRUM
    for d in np.arange(-70,70.1,1.):
        b=degrees(atan2(rp*sin(radians(d)),CGEN-rp*cos(radians(d)))) if abs(d)<=lim else copysign(180/NDRUM,d)
        ce,le=ein if d<0 else eout; q=min(1.,max(0.,(d1-abs(d))/(d1-d0))); s=le+(degrees(GPLAY/hypot(CGEN-rp*cos(radians(d)),rp*sin(radians(d))))-le)*q
        for e in(-1,0,1): cut.append(rot(mov(rot(w0,180+22.5-b+e*s),CGEN,0),-d).buffer(ce+(cm-ce)*q))          # wheel frame seen from the driver, driver turned back
    g=g.difference(U(*cut)); return rnd_out(big(g),.4)
def geneva_wheel_angle(phi):
    """rotation of the drive drum (deg, + = same sense as the crank) from rest, for crank angle phi"""
    rp,_,_,_=geneva_geom(); n=floor((phi-T_BELT+180)/360); d=phi-T_BELT-360*n; lim=90-180/NDRUM; x=max(-lim,min(lim,d))
    b=degrees(atan2(rp*sin(radians(x)),CGEN-rp*cos(radians(x)))); return (b+180/NDRUM)+45*n
T_BELT=cams.T['belt']
G_PIN0=direction('G','DR')+T_BELT                    # driver turns by -phi (meshes with the crank gear): pin points at the drum axis at phi = T_BELT
def geneva_driver():
    """38T gear + lock disc + steel pin, turns freely on a fixed 5 mm rod (the wheel tips pass 3.5 mm from its axis). printed gear face down, lock disc up; the pin goes through the gear"""
    rp,_,lock,_=geneva_geom(); web=gear_prof('G')
    pin_boss=circ(5.6,rp*cos(radians(G_PIN0)),rp*sin(radians(G_PIN0)))
    h=XGN[1]-XGN[0]; up=XG[0]-XGN[1]                  # gear plane is towards +x, Geneva plane towards -x: print up = -x
    prof=mir(U(web,pin_boss,circ(16)),'x'); lk=mir(rot(geneva_lock(),G_PIN0),'x'); mk=mir(gear_marks('G'),'x')
    m=add(ext(prof,GEAR_T,foot=.4),ext(lk,GEAR_T+up+h))
    p=mir(mov(ribhole(GP),rp*cos(radians(G_PIN0)),rp*sin(radians(G_PIN0))),'x')
    return sub(m,cyl(ROD_S/2+FIT_RUN/2,GEAR_T+up+h+2,z=-1),ext(p,GEAR_T+2,.8),ext(mk,1.,-.2),ext(mk,1.,GEAR_T-.8))
DR_REST=-belt.DRUM0+degrees(belt.LEAD/RP)             # drum angle at rest: turned ahead to make up for the hinge play that the pulled belt lags behind
def geneva_part():
    m=ext(rot(geneva_wheel(),-DR_REST).difference(spokes(26.,13.5,4,7.,2.5)),XGN[1]-XGN[0],foot=.4,head=.4); return sub(m,ext(hexbore(),20,-5),tag('G',4.,11.))
# --- drum plates: teeth of the inner plate (I) push the inner links, teeth of the outer plate (O) the outer links. both fit both sides
SPT=2.2; SPH=1.6; SPI=12.0; PEG=(0.,-10.7)          # tooth plate thickness, spacer between the plates, long hub of the inner plate, peg position
def sprocket_O():
    """plate + spacer hub + peg. the peg only fits when the plate sits the right way round. print: plate down"""
    m=add(ext(belt.sprocket_sym('O'),SPT,foot=.4),cyl(13.6,SPT+SPH)); m=sub(m,ext(hexbore(),9,-1)); return add(m,cyl(1.3,SPT+SPH+1.0,*PEG),cone(1.3,1.0,.3,*PEG,z=SPT+SPH+.99))
def sprocket_I():
    m=add(ext(belt.sprocket_sym('I'),SPT,foot=.4),cyl(13.6,SPT+SPI)); return sub(m,ext(hexbore(),20,-1),cyl(1.6,1.7,*PEG,z=-.1))
def spring_washer():
    """belt brake: two of these, bumps facing each other, push the drum stack against both side plates (about 4.5 N). three curved arms 5 x 2 mm.
    symmetric about the key, so the flipped one meets the other bump on bump"""
    t=2.0; r0,r1=13.4,18.4; g=[circ(11.6)]; pads=[]
    for k in range(3):
        a=49+120*k; g+=[sector(r0,r1,a-46,a+48,40),sector(9.5,r1,a-56,a-40,12)]; pads.append(sector(r0+.3,r1-.3,a+34,a+48,10))
    m=add(ext(rnd_in(rnd_out(U(*g),.8),.7),t,foot=.4),*[ext(p,t+1.2,head=.4) for p in pads]); return sub(m,ext(hexbore(gap=.25,ribs=False),9,-1))
def drum_washer(): return sub(cyl(15.,.8),ext(hexbore(gap=.25,ribs=False),4,-1))
# --- equaliser pinions: a tooth points at the rack (+y) at rest
def eq_pinion(side):
    g=gear(MG,ZPEQ,backlash=.2); b=hexbore(); s=g if side<0 else mir(g,'x'); b=b if side<0 else mir(b,'x')
    return sub(ext(s,6.4,foot=.4,head=.4),ext(b,9,-1),cyl(1.3,.9,-side*11.2,0,-.3))      # dot: faces outwards and points to the rack at rest
# --- crank arm and grip
CRK=62.0; HUBL=14.0; XPIN=7.0
def crank_arm():
    """printed inner face down. arm points up at rest. a 4 mm steel pin across the hub locks into a notch of the tube"""
    g=U(circ(15.5),circ(9,0,CRK),poly((-13,0),(13,0),(8,CRK),(-8,CRK))); m=ext(rnd_in(g,6),10.,foot=.4,head=.8)
    m=add(m,cyl(15.5,HUBL)); b=mir(hexbore(),'x')            # print up = -x
    m=sub(m,ext(b,HUBL+2,-1),ext(ribhole(ROD_M,.1),20,-1).translate((0,CRK,0)))
    pin=exx(mov(tearhole(ROD_L/2+.06),HEX/2+.7,XPIN),-20,20)   # along the sketch x axis at height HEX/2+.7
    arrow=poly((-7.5,-1.6),(1.,-1.6),(1.,-5.),(8.,0),(1.,5.),(1.,1.6),(-7.5,1.6)); m=sub(m,ext(mov(arrow,0,34.),2.,9.4))      # turn this way: clockwise for the person at the crank
    return sub(m,pin)
def crank_notch(length):
    """box to cut from the tube (print pose of tube), centred XPIN from its outer end (print x = 0 side)"""
    return cyl(ROD_L/2+.15,40,z=-20).transform(frame((1,0,0),(0,0,1),(0,-1,0),(XPIN,0,HEX/2+HEX/2+.7)))
def grip_cap():
    """push-on end of the handle: keeps the grip on its rod"""
    m=add(cyl(9.,6.6),cone(9.,7.,1.6,z=6.59)); return sub(m,ext(ribhole(ROD_M,.12),7.2,-1.),cone(ROD_M/2+.6,ROD_M/2+.1,.5,z=-.01))
def grip():
    """handle, turns on an 8 mm steel rod"""
    m=add(cone(9.5,11.5,12),cone(11.5,9.4,26,z=12)); return sub(m,hcyl(ROD_M/2+FIT_RUN/2,41,z=-1),hcone(ROD_M/2+.8,ROD_M/2,.8,z=-.01),hcone(ROD_M/2,ROD_M/2+.8,.8,z=37.21))
if __name__=='__main__':
    import sys
    rp,rw,lock,depth=geneva_geom(); print('geneva pin circle %.2f wheel R %.2f lock r %.2f slot bottom r %.2f'%(rp,rw,lock,depth)); print('gear phases',PH)
    W=geneva_wheel(); LK=geneva_lock(); m=0; wm=None
    def scene(phi):
        w=mov(rot(W,geneva_wheel_angle(phi)),YD,ZD); l=mov(rot(LK,G_PIN0-phi),YG,ZG); a=radians(G_PIN0-phi); return w,l,circ(GP/2,YG+rp*cos(a),ZG+rp*sin(a))
    for phi in np.arange(0,360,1.5):
        w,l,p=scene(phi); o=max(w.intersection(l).area,w.intersection(p).area)
        if o>m: m,wm=o,phi
    print('geneva overlap max %.4f at crank %s'%(m,wm))
    for phi in(100,200,210,215,345,350,355):
        w,l,p=scene(phi); pl=[]
        for s in(1,-1):
            a=0
            while a<8 and rot(w,s*a,(YD,ZD)).intersection(U(l,p)).area<.01: a+=.1
            pl.append(round(a,1))
        print('crank',phi,'drum play deg',pl,end='; ')
    G={n:mov(gear_prof(n),*AX[n]) for n in('C','D1','D2','G')}; sg=dict(C=1,D1=-1,D2=1,G=-1)
    for a,b in MESH:
        o=[rot(G[a],sg[a]*f,AX[a]).intersection(rot(G[b],sg[b]*f,AX[b])).area for f in np.arange(0,19,1.)]; print('\nmesh',a,b,'overlap max %.4f'%max(o),end='')
    if len(sys.argv)>1:
        import plot2d as p2
        F,ax=p2.fig(18,9,1,2)
        for n in G: p2.add(ax[0],G[n],'#fc5'); p2.add(ax[0],mov(gear_marks(n),*AX[n]),'#000')
        for phi,a_ in((0,ax[0]),(280,ax[1])):
            w,l,p=scene(phi); p2.add(a_,w,'#59f'); p2.add(a_,l,'#e65'); p2.add(a_,p,'#000')
        p2.done(F,ax,sys.argv[1])
