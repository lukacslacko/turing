"""Tape mover profiles in the (y,z) plane, star axis at the origin, D1 at (-CT,0), D2 at (+CT,0). 4-slot star."""
from params import *; from shapes import *
import numpy as np
RPIN=CT*sin(radians(45)); PD=ROD_S; PCL=.25            # pin circle, pin diameter, clearance per side in the slot
RL=RPIN-PD/2-2.2                                     # lock drum radius
RSTAR=CT*cos(radians(45)); DISC=RPIN+PD/2+1.3
SQ=9.0                                               # square sleeve of the star
def star(lockclear=.25):
    g=circ(RSTAR,n=192)
    for k in range(4):
        g=g.difference(circ(RL+lockclear,CT*cos(k*pi/2),CT*sin(k*pi/2),160))
    s=U(rect(CT-RPIN,-PD/2-PCL,CT+5,PD/2+PCL),circ(PD/2+PCL,CT-RPIN,0),poly((RSTAR-2.2,-PD/2-PCL),(RSTAR+2,-PD/2-PCL-1.5),(RSTAR+2,PD/2+PCL+1.5),(RSTAR-2.2,PD/2+PCL)))
    for k in range(4): g=g.difference(rot(s,45+90*k))
    return rnd_out(big(g),.5)
def star_angle(delta):
    """star rotation (deg) for the driver pin at delta deg from the line of centres (-45..45 engaged)"""
    d=np.clip(delta,-45,45); return np.degrees(np.arctan2(RPIN*np.sin(np.radians(d)),CT-RPIN*np.cos(np.radians(d))))
RPLAY=.42                                            # play of the pin in its slot plus play of the star on its rod
def slack(d):
    """angle (deg) by which the star may be off while the pin is at d: most in the middle, where the pin is nearest to the star's axis"""
    r=np.hypot(CT-RPIN*np.cos(np.radians(d)),RPIN*np.sin(np.radians(d))); return np.degrees(RPLAY/r)*np.clip((48-abs(d))/10,0,1)          # none at the ends, there the lock has to hold
def drum(relief=True,clear=.35,play=1.):
    """lock drum in its own frame, pin direction = +y axis. relief = swept star while the pin is engaged. It must also clear a star that lags or leads by
    its play, otherwise pin and drum wedge it in the middle of the move (found with sim/starjam.py, checked with sim/starplay.py and sim/starphys.py)"""
    g=circ(RL,n=192)
    if relief:
        st=star(); cut=[]
        for d in np.arange(-47,47.1,1.):                # driver frame: star centre at (CT,0) seen from the drum, turned back by d
            for e in((-1,0,1) if play else(0,)): cut.append(rot(mov(rot(st,45-star_angle(d)+e*play*slack(d)),CT,0),-d).buffer(clear+.2*float(np.clip((40-abs(d))/14,0,1))))       # star turns opposite to the drum
        g=g.difference(U(*cut)); g=rnd_out(big(g),.5)
    return g
if __name__=='__main__':
    import sys
    st=star(); dr=drum(); print('RPIN %.2f RL %.2f star R %.2f disc R %.2f slot bottom r %.2f'%(RPIN,RL,RSTAR,DISC,CT-RPIN-PD/2-PCL),'drum area',round(dr.area),'of',round(circ(RL).area))
    # collision check through the engagement, and lock play outside it
    def pose_star(d): return mov(rot(st,45-(star_angle(d))),CT,0)
    w=0
    for d in np.arange(-60,60.1,1.5):
        D=rot(dr,d); pin=circ(PD/2,RPIN*cos(radians(d)),RPIN*sin(radians(d))); S=pose_star(d)
        w=max(w,D.intersection(S).area,pin.intersection(S).area)
    print('max overlap during index',round(w,4))
    for d in (-52,-47,47,52,70,120,180):
        D=rot(dr,d); pl=[]
        for s in(1,-1):
            a=0
            while a<12:
                S=mov(rot(st,45-(star_angle(d))+s*a),CT,0)
                if S.intersection(U(D,circ(PD/2,RPIN*cos(radians(d)),RPIN*sin(radians(d))))).area>.01: break
                a+=.1
            pl.append(round(a,1))
        print('pin at',d,'star play deg',pl)
    if len(sys.argv)>1:
        import plot2d as p2
        F,ax=p2.fig(18,6,1,3)
        for a_,d in zip(ax,(-60,-20,90)):
            p2.add(a_,rot(dr,d),'#e65'); p2.add(a_,circ(PD/2,RPIN*cos(radians(d)),RPIN*sin(radians(d))),'#a00'); p2.add(a_,pose_star(d),'#59f'); p2.add(a_,circ(RL,2*CT,0),'#eee'); p2.add(a_,rot(rect(CT-SQ/2,-SQ/2,CT+SQ/2,SQ/2),0),'#fff')
        p2.done(F,ax,sys.argv[1])
