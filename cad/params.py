"""Single source of truth for all dimensions (mm, degrees). z=0 lever pivot axis, y=0 reading line. REV E (single stroke)."""
from math import *
# --- rods and balls
ROD_L=4.0      # lever pivots
ROD_S=5.0      # tape gear axle, guide rods, rollers, pins
ROD_M=8.0      # crank, D1, D2, drums, geneva driver, equaliser
BALL=3.0
# --- fits (added to diameter, or gap per side for flats)
FIT_RUN=0.35   # part turning on a rod
FIT_PUSH=0.12  # rod pushed into a part and staying there
GAP=0.25       # sliding flats, per side
HEXGAP=0.17    # hex bore on hex tube, per side (crush ribs take the play)
# --- lever / symbol cell
L=36.0; E=7.0; RHO=2.5; TH=degrees(asin(E/L))
R2=20.0; NOTCH=1.0; NOTCH_A=39.0; LEVER_W=12.0; CELL=20.0; CELL_IN=12.5
CELL_X=12.0    # half inner width
BODY_X=14.0    # half outer width
TONGUE_T=0.8; TONGUE_W=10.0; TONGUE_L=13.6; PRELOAD=0.25
ARM_F=-1.4               # front face of the arm slab (arm is y -6..-1.4)
NOSE_Y=4.0; NOSE_T=1.5; BEV=50.0        # REV I: a bar may stand -2.5..+2.5 off its lever along the belt (belt stop, link play, star, sleeve and rack all on one side). nose reaches y=+4, is 1.5 high there and gets thicker towards the arm (bevel, deg from horizontal)
# --- keys. write key: slab y -7.5..-1.5. test key (REV F): rigid plate y 6.5..9.3 in front of the noses, teeth reach back to y=1.1 and
# sit on two thin strips: solid when pushed up by a nose, but they give way in +y when the key comes back up past a nose that was moved
KEY_Y=6.0; KEY_GAP=1.5
TEST_Y=(6.5,9.3); TOOTH_Y=1.1; TOOTH_T=1.5; TOOTH_W=4.4; STRIP=(10.2,13.4); STRIP_T=1.0; BLOCK_X=9.6; COLGAP=0.35; LIP=1.0
TIP=(1.4,1.1)  # the tooth ends in a point (seen from above): over the last 1.4 mm it gets 1.1 mm narrower on each side. If a rolled bar brings it next to a lever's arm it is pushed aside instead of wedging the lever (sim/rollset.py)
SEAT=8.3       # tip centre below the bar underside when written
KEY_W=27.6     # write key height (mouth below the bar underside)
KEY_T=35.4     # test key height
FLANGE=5.0
FUN1=57.0; FUN2=47.0; SLOT=5.6; REST=3.2
# --- bar: printed flat on its top face. stud flush with the top
BAR_T=10.0; BAR_Y=15.0; STUD_T=4.2; BAR_W=10.0   # BAR_W = stud width in y
UNDER=BAR_T-STUD_T/2                             # hinge line to bar underside
# --- belt
P=20.0; NBAR=24; NDRUM=8
RP=P/(2*sin(pi/NDRUM)); AP=P/(2*tan(pi/NDRUM))
PIN=4.0; GROOVE=4.8; LEG=35.4
ZU=L+RHO+REST+KEY_T             # bar underside at rest
ZH=ZU+UNDER                     # hinge line, lower run
ZD=ZH+RP                        # drum axes
YD=(NBAR-NDRUM)/2*P/2           # drums at +-YD
CHAN=6.0; CHF=1.3; WINDOW=7.2          # half width of the gate channel, length of its flares, half width of the window. A bar may stop 2 mm off centre
# --- stroke
SPARE=1.0                       # the stroke is this much longer than needed: roller, rack, channel and dovetail play all make it shorter (sim/loads.py, sim/short.py)
DIP=ZU-(L+SEAT)+SPARE           # full gate stroke
LOST=1.6                        # free play between hook and lug (the gate may lag that much without the lug touching the hook)
SDIP=DIP+LOST                   # slider stroke
D_OUT=5.3; D_IN=11.8            # hook is fully out above / fully in below these gate depths
# --- LAYOUT IN X.  Power (crank) side is -x.
LANE=dict(S1=45.0,S2=15.0,T=-15.0,M=-50.0,B=-71.0)
XBAR=(-79.0,59.5)                      # bar shoulders
IPL=(0.5,3.5); OPL=(3.9,6.9)           # link plates, measured outward from the bar shoulder
SP_IN=7.5; SP_T=9.0; GR_D=4.6          # side plate inner face, thickness, groove depth
XPI=XBAR[0]-SP_IN; XPO=XPI-SP_T        # power plate inner/outer face  (-86.5, -95.5)
XFI=XBAR[1]+SP_IN; XFO=XFI+SP_T        # far plate inner/outer face    ( 67.0,  76.0)
GATE_T=6.0; GATE_GAP=1.1               # gate plate and its distance to the side plate (roller flange in between)
XGP=(XPO-GATE_GAP-GATE_T,XPO-GATE_GAP) # power gate plate  (-102.6, -96.6)
XGF=(XFO+GATE_GAP,XFO+GATE_GAP+GATE_T) # far gate plate
SL_T=8.0; XS=(XGP[0]-GATE_GAP-SL_T,XGP[0]-GATE_GAP)     # slider and hook layer (-111.7, -103.7)
DISC_T=9.4; GRV=6.0; XD=(XS[0]-1.1-DISC_T,XS[0]-1.1)    # groove cam disc (-122.2, -112.8)
GEAR_T=8.0; XG=(XD[0]-1.0-GEAR_T,XD[0]-1.0)             # gear plane (-131.2, -123.2)
XGN=(XG[0]-0.8-6.0,XG[0]-0.8)                           # geneva plane (-138, -132)
XO=(XGN[0]-1.5-8.0,XGN[0]-1.5)                          # outer plate (-147.5, -139.5)
# --- LAYOUT IN Y,Z
ZS=-40.2; YS=74.0; CT=38.0             # star axis, centre distance to the pin drums
YD1=YS-CT; YD2=YS+CT
MG=2.0; Z1=38
ZC=ZS+sqrt((MG*Z1)**2-YD1**2)          # crank axis height (y=0)
CGEN=52.0
_d=hypot(YD,ZD-ZC); _r=MG*Z1; _a=(_r*_r-CGEN**2+_d*_d)/2/_d; _h=sqrt(_r*_r-_a*_a); _u=(YD/_d,(ZD-ZC)/_d)
YG=_a*_u[0]+_h*_u[1]; ZG=ZC+_a*_u[1]-_h*_u[0]     # geneva driver axis
YEQ=-43.0; ZEQ=-45.0; ZPEQ=15          # equaliser pinion axis, teeth
GUZ=(104.0,-52.5)                      # guide rods (y=0): upper, lower
ZBASE=-95.0
HEX=14.0
# --- slider cam: roller below the crank axis
CR=7.0; R0=19.4                        # cam roller radius, pitch radius at rest
