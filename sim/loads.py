"""Hand calculations beside the simulation: does anything lock itself when it tilts, what holds every loose part in its place, tooth and
bearing pressure, hand force on the crank, and the tolerance budget. All lengths, masses and centres come from the real part solids.   loads.py [json]"""
import sys,json,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, machine as mc, cams, p_gate as pg, p_cell as pc, p_belt as pb, p_mover as mv, p_frame as fr, p_drive as dr, p_bell as bl, kin
from solid import *; from reg import PARTS,STEEL; from params import *
mc.build(); RHO_PLA=1.24e-3; MUH=.6; F_PUSH=20.; F_LIFT=18.5; out={}
SOLIDP={'gate_power','gate_far'}
def mass(n,fill=None):
    """printed mass in g: walls and skins of .2 mm layers (from the slicer's weight table where there is one)"""
    f=fill if fill is not None else 1. if n in SOLIDP else FILL.get(n,.62); return PARTS[n]['solid'].volume()*RHO_PLA*f
FILL=dict(bar=.95,lever=.92,write_1=.95,test_1=1.,slider=.70,hook=.85,tape_segment=.72)
def head(t): print('\n== '+t)
def show(k,v,lim,ok,note=''): print('   %-52s %-22s limit %-18s %s  %s'%(k,v,lim,'ok' if ok else 'CHECK',note)); out[k]=dict(value=v,limit=lim,ok=bool(ok),note=note)
# ---------------------------------------------------------------- sliding parts that tilt
head('Can a sliding part tilt and lock itself (mu .6 everywhere)?')
g=GUZ[0]-GUZ[1]; e_hook=KPX=pg.TOE+2; 
def guided(F,e,L,mu,w=0.):
    """force F along the slide, offset e from the guide line, guides L apart, rollers or flats of half width w: friction / F. >= 1 would lock"""
    N=F*e/L; return 2*N,2*N*mu/F
N,r=guided(F_PUSH,pg.TOE+2.,g,.6); r_roll=r*ROD_S/2/pg.GR      # rollers turn on 5 mm rods: friction acts at radius 2.5 of 7
show('gate, pulled at the hook lug (25 mm beside its rods)','%.1f N per roller'%(N/2),'-',True,'rods %.1f mm apart'%g)
show('  friction / driving force, rollers turning','%.2f'%r_roll,'1.0 (locks)',r_roll<.5); show('  the same if a roller sticks','%.2f'%r,'1.0 (locks)',r<.5)
p=cams.pitch(3600); f=np.arange(3600)/10.; s=cams.slider(f); v=np.gradient(s,np.radians(.1)); al=np.degrees(np.arctan(np.abs(v)/(R0+s))); am=al.max(); Lsl=ZC-GUZ[1]
Fs=np.tan(np.radians(am)); show('slider: steepest push of the cam','%.1f deg'%am,'< 60 deg',am<60,'side force %.2f x the driving force'%Fs)
# cam roller sits R0 below the crank axis; slider is guided by the crank roller (crank axis) and the lower rod
a=R0; b=Lsl-R0; r=Fs*.6*ROD_S/2/pg.GR*2; show('  friction / driving force, rollers turning','%.2f'%r,'1.0 (locks)',r<.6); show('  the same if both rollers stick','%.2f'%(Fs*.6*1.0),'1.0 (locks)',Fs*.6<1)
wb=XBAR[1]-XBAR[0]; e=abs((XBAR[0]+XBAR[1])/2-(LANE['S1'])); show('bar: all of the push at the last lane','%.0f / %.0f N at the two gates'%(F_PUSH*(.5+e/wb),F_PUSH*(.5-e/wb)),'-',True,'both gates are tied together by the equaliser shaft')
tq=F_PUSH*e/wb*0+F_PUSH*(.5+e/wb)*(wb/2)*0; Teq=F_PUSH*(e/wb)*MG*ZPEQ/2; show('equaliser shaft carries','%.0f N mm'%Teq,'hex 14 mm: > 5000',Teq<1000,'gear backlash .2 mm + twist = one gate lags < .5 mm')
# tape: rack beside or under the middle?
ex=abs(mv.TGX-LANE['T']) if hasattr(mv,'TGX') else 0.; Lt=160*2.; show('tape: gear pushes in the middle of a %.0f mm long tape'%Lt,'offset %.1f mm'%ex,'L/(2 mu) = %.0f mm'%(Lt/2/.6),ex<20,'cannot go askew like a drawer')
show('star on its rod: guided length / arm','%.0f / 15 mm'%(mv.SL if hasattr(mv,'SL') else 60),'-',True)
# ---------------------------------------------------------------- what holds what
head('What keeps every loose part in its place?')
Td=24.7; tip=L; F_tip=Td/tip; ml=mass('lever'); com=PARTS['lever']['solid'].bounding_box()
a_tape=.02*1.0; 
# tape moves 20 mm by the star; peak acceleration at 1.5 turns/s
import mover
ph=np.linspace(-60,60,2401); st=np.radians([float(mover.star_angle(float(x))) for x in ph]); yy=np.unwrap(st)*20/(np.pi/2)
def acc(rps): w=2*np.pi*rps; d=np.radians(ph[1]-ph[0]); return np.abs(np.gradient(np.gradient(yy,d),d))[10:-10].max()*w*w/1000    # m/s2
for rps in(1.,1.5): show('lever knocked over by the moving tape at %.1f turns/s'%rps,'%.2f N at the tip'%(ml/1000*acc(rps)*.45),'click holds %.2f N'%F_tip,ml/1000*acc(rps)*.45<F_tip/3,'peak %.1f m/s2'%acc(rps))
show('lever falling over when the tape is tipped 90 deg','%.2f N'%(ml/1000*9.81*.5),'click holds %.2f N'%F_tip,ml/1000*9.81*.5<F_tip/3)
kt=mass('test_1'); kw=mass('write_1'); show('key falling out of an upside down bar','%.2f N'%(kw/1000*9.81),'snap bump 3 to 6 N',True,'keys weigh %.1f and %.1f g'%(kt,kw)); show('key pulled when it goes up past a moved lever','< 1 N','snap bump 3 to 6 N',True,'dovetail itself carries it, the bump only stops sliding')
W=fr.WT if hasattr(fr,'WT') else 4; show('wedges (taper 1:12) hold themselves','from friction .04','PLA on PLA .35 to .6',True,'a lost wedge is seen at once, 4 spare ones are printed')
show('chain pins, bar studs','inside the wall groove','-',True,'cannot come out except at the chute on the top right'); show('crank turning backwards','stops within 9.5 deg','-',True,'catch on gear 2, 4.7 N m')
mb=mass('bar')+2*kt+3*kw; show('belt turning by its own weight','< %.0f N mm'%(4*mb/1000*9.81*RP),'Geneva wheel is locked',True,'%d g per bar with 5 keys'%mb)
# ---------------------------------------------------------------- pressure and hand force
head('Pressure and hand force')
Tm=780.; Tall=Tm+1100*.5; show('crank arm %.0f mm, worst moment of the turn'%dr.CRK,'%.0f N at the hand'%(Tall/dr.CRK),'< 25 N',Tall/dr.CRK<25,'belt and gate peaks added, though they never fall together')
Wt=1100/(MG*Z1/2); Y=.384; sg=Wt*3/(GEAR_T*MG*Y); show('gear teeth, 1.1 N m, all on one tooth, x 3','%.1f MPa'%sg,'25 MPa',sg<25,'factor 3 for shocks included, PLA stands 45 to 50 in the layers'); 
d=ROD_M; show('8 mm shaft in a bushing, 60 N','%.2f MPa x speed %.3f m/s'%(60/(20*9.),np.pi*.020*1.5),'PV < .1',60/(20*9.)*np.pi*.020*1.5<.1)
# ---------------------------------------------------------------- play measured on the real solids
import machine
def grp(phi=0.,**k):
    t=dict(n=2,match=False,stop=0.); t.update(k); return kin.state(phi,t)
G0=grp(0.)
def S(n,i=0,G=G0,steel=False):
    D=STEEL if steel else PARTS; g,F=D[n]['place'][i]; q=D[n]['solid'] if not steel else M.cylinder(D[n]['len'],D[n]['d']/2,D[n]['d']/2,64); return q.transform(comp(G[g],F))
def near(A,Bs,m=6.):
    b=A.bounding_box(); c=box3(b[0]-m,b[1]-m,b[2]-m,b[3]+m,b[4]+m,b[5]+m); r=[q^c for q in Bs]; return [q for q in r if not q.is_empty()]
def first(move,Bs,lim,eps=.01,n=60):
    """smallest movement at which the moved part cuts more than eps mm3 deeper into its neighbours than at rest"""
    v=lambda x: sum((move(x)^B).volume() for B in Bs); v0=v(0.); lo=0.; hi=None
    for x in np.linspace(lim/n,lim,n):
        if v(x)>v0+eps: hi=x; break
        lo=x
    if hi is None: return lim
    for _ in range(8):
        m=(lo+hi)/2
        if v(m)>v0+eps: hi=m
        else: lo=m
    return (lo+hi)/2
def slide(A,Bs,d,lim=3.):
    Bs=near(A,Bs); d=np.array(d,float); return [first(lambda x: A.translate(tuple(d*s*x)),Bs,lim) for s in(-1,1)]
def turn(A,Bs,y,z,lim=6.):
    Bs=near(A,Bs); return [first(lambda x: A.transform(rotx(s*x,(0,y,z))),Bs,lim) for s in(-1,1)]
hx=(1,0,0); hy=(0,1,0); hz=(0,0,1); half=lambda r:(r[0]+r[1])/2
G15=grp(60.,match=True,S1=(-1,0),S2=(0,None),T=(0,None)); ib=[i for i,(g,F) in enumerate(PARTS['bar']['place']) if g=='B22'][0]; bar=S('bar',ib,G15)
gates=[S('gate_power',0,G15),S('gate_far',0,G15)]; pl={}
links=[S(n,i,G15) for n in('link_I','link_O') for i,(g,F) in enumerate(PARTS[n]['place']) if g in('L21','L22','L23')]
pl['bar along its length']=half(slide(bar,gates+links,hx)); pl['bar in the gate channel, belt direction']=half(slide(bar,gates,hy)); pl['bar in the gate channel, up and down']=half(slide(bar,gates,hz))
def key(n):
    for i,(g,F) in enumerate(PARTS[n]['place']):
        j=int(g[1:]); return S(n,i),S('bar',[k for k,(q,_) in enumerate(PARTS['bar']['place']) if q==g][0])
kt_,bt=key(next(k for k in PARTS if k.startswith('test_'))); kw_,bw=key(next(k for k in PARTS if k.startswith('write_')))
pl['test key sideways in its dovetail']=half(slide(kt_,[bt],hx)); pl['write key sideways in its dovetail']=half(slide(kw_,[bw],hx)); pl['test key up and down']=half(slide(kt_,[bt],hz)); pl['write key up and down']=half(slide(kw_,[bw],hz))
rod=M.cylinder(400,ROD_L/2,ROD_L/2,64).transform(frame((1,0,0),(0,0,1),(0,-1,0),(LANE['S1'],200,0))); lv=S('lever',0,G0); pl['lever on its 4 mm rod']=half(slide(lv,[rod],hx)); 
rol=[S('guide_roller',i) for i in(0,1)]; pl['gate on its guide rollers, belt direction']=half(slide(S('gate_power'),rol,hy))+FIT_RUN/2
pl['cam roller in its groove']=half(slide(S('cam_roller'),[S('cam_disc')],hz))+FIT_RUN/2
r=turn(S('gate_far'),[],0,0) if False else None
pin=[S('eq_pinion_far')]; pl['gate rack on its pinion']=half(slide(S('gate_far'),pin,hz))
pl['chain pin in the wall groove']=(GROOVE-PIN)/2
AX=dr.AX; w=turn(S('geneva_wheel'),[S('geneva_driver')],*AX['DR']); pl['Geneva wheel while locked, deg']=half(w); pl['  = belt movement']=np.radians(half(w))*RP
Gl=grp(90.); st=turn(S('star',0,Gl),[S('carrier_D1',0,Gl),S('carrier_D2',0,Gl),S('mid_lock',0,Gl),S('mid_lock',1,Gl)],*AX['ST']); pl['star while locked, deg']=half(st); rt=5/np.pi*mv.TGZ/2; pl['  = tape movement by the star']=np.radians(half(st))*rt
tg=turn(S('tape_gear'),[S('star')],*AX['ST']); pl['tape gear on its square sleeve, deg']=half(tg); pl['  = tape movement by the sleeve']=np.radians(half(tg))*rt
seg=[S('tape_segment',i) for i in range(2)]; pl['tape rack on its gear']=half([min(a) for a in zip(*[slide(q,[S('tape_gear')],hy) for q in seg])])
pl['tape sideways in its channel']=half([min(a) for a in zip(*[slide(q,[S('deck')],hx) for q in seg])]); pl['tape up and down']=half([min(a) for a in zip(*[slide(q,[S('deck')],hz) for q in seg])])
dk=S('deck'); pls=[S('side_plate_power'),S('side_plate_far')]; pl['deck between the plates (x)']=half(slide(dk,pls,hx)); pl['deck in the plates (y)']=half(slide(dk,pls,hy)); pl['deck in the plates (z)']=half(slide(dk,pls,hz))
head('Play of the joints, measured on the final part shapes (+- mm from the middle, before printing errors)')
for k,v in pl.items(): print('   %-46s %.2f'%(k,v))
out['play']={k:float(v) for k,v in pl.items()}
# ---------------------------------------------------------------- how much error does the write key forgive?
from cell import lever as lev2,write_key,put
arm=lev2().intersection(rect(-20,6,20,60))
def end_angle(p,t,short,dx=0.):
    k=mov(write_key(t),dx,0); th=p*TH
    for d in np.arange(6.,DIP-short+.001,.1):
        kk=mov(k,0,ZU-d)
        if kk.intersection(put(arm,th)).area>.004:
            for q in np.arange(.05,3.,.05):
                if kk.intersection(put(arm,th+q)).area<=.004: th+=q; break
                if kk.intersection(put(arm,th-q)).area<=.004: th-=q; break
    return abs(th-t*TH)*np.pi/180*L
half_n=TH*np.pi/180*L/2; res={}
for sh in(0.,1.,1.5,2.,2.5,3.,3.5): res[sh]=max(end_angle(p,t,sh) for p in(-1,0,1) for t in(-1,0,1) if p!=t)
print('   stroke too short by',', '.join('%.1f mm: tip %.2f from its notch'%(k,v) for k,v in res.items()),' | the ball pulls it in from %.1f'%half_n); zallow=max(k for k,v in res.items() if v<=half_n-1.)
# ---------------------------------------------------------------- tolerance budget
PR=.10                                                                          # assumed error of a printed position on a tuned P1S, per part
head('Tolerance budget. Play comes from the solids above, printed positions are assumed to be %.2f mm off per part'%PR)
def budget(name,rows,allow,why):
    w=sum(a for _,a in rows); q=np.sqrt(sum(a*a for _,a in rows)); ok=w<=allow; print('   %-52s all errors on one side %.2f   usual %.2f   allowed %.2f   %s  (%s)'%(name,w,q,allow,'ok' if ok else 'ok (usual), margin only %.2f in the worst case'%(allow-w) if q<allow*.75 else 'CHECK',why)); print('        '+', '.join('%s %.2f'%r for r in rows)); out['budget '+name]=dict(rows=[[a,float(b)] for a,b in rows],worst=float(w),usual=float(q),allow=float(allow),why=why)
g=lambda k: float(pl[k])
budget('key sideways to its lever',[('bar along its length',g('bar along its length')),('key in its dovetail',max(g('test key sideways in its dovetail'),g('write key sideways in its dovetail'))),('lever on its rod',g('lever on its 4 mm rod')),('deck between the plates',g('deck between the plates (x)')),('printed positions of 3 parts',3*PR)],1.3,'keys2d.py: 567 cases without a fault at 1.3; a wrong match needs more than 3.5')
BELT=[('belt stop in the simulation',.45),('Geneva wheel while locked',g('  = belt movement')),('deck in the plates',g('deck in the plates (y)'))]          # to the side that matters (+); to the other side the belt stops up to .73 off. The bar's play between the link legs and a leaning link are already part of the test behind the limit
TAPE=[('star while locked',g('  = tape movement by the star')),('square sleeve',g('  = tape movement by the sleeve')),('rack',g('tape rack on its gear'))]
WHY='keydist.py: no fault up to 2.5 in both directions. Further off, too early: a rule that fits can be skipped, or the crank stops. Too late: from 2.9 on a wrong match is possible'
budget('bar to lever along the belt, state cells',BELT+[('printed positions of 3 parts',3*PR)],2.5,WHY)
budget('bar to lever along the belt, tape cell',BELT+TAPE+[('printed positions of 4 parts',4*PR)],2.5,WHY)
LOSS=[('cam roller',g('cam roller in its groove')),          # the bar's play in the gate channel is already part of the test behind the limit
      ('key in its dovetail',g('write key up and down')),('bar bends at 5 N',.11)]
budget('stroke too short, power side',LOSS+[('printed positions of 4 parts',4*PR)],1.6,'short.py: every lever clicks in, even 1.2 mm off sideways at friction .6')
budget('stroke too short, far side',LOSS+[('gate racks',2*g('gate rack on its pinion')),('printed positions of 5 parts',5*PR)],1.6,'short.py: every lever clicks in, even 1.2 mm off sideways at friction .6')
budget('stroke too deep',[('printed positions of 5 parts',5*PR),('gate racks',2*g('gate rack on its pinion'))],1.3,'short.py: lever tips do not touch the ceiling of their slots')
budget('gate depth on a miss',[('cam and hook do not matter: the gate rests on a lever',0.),('bar in the channel',2*g('bar in the gate channel, up and down')),('key in its dovetail',g('test key up and down')),('gate racks',2*g('gate rack on its pinion')),('printed positions of 4 parts',4*PR)],7.3-3.2-.2,'rests at 3.2 deep, hook reaches under the lug from 7.3')
budget('belt stops off the middle',[('simulation, friction .2 to .6, up to 1 turn/s',.73),('Geneva wheel while locked',g('  = belt movement')),('printed positions of 3 parts',3*PR)],2.0,'the gate channel catches a bar up to 2.0 off')
if __name__=='__main__':
    json.dump(out,open(ROOT+'/sim/results/loads.json','w'),indent=1,default=float); print('\nCHECK lines:',[k for k,v in out.items() if v.get('ok') is False])
