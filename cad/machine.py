"""Registers every printed part and every steel piece with its place in the machine at rest (crank 0, gate up)."""
from params import *; from reg import *; import belt, cams
import p_cell as pc, p_belt as pb, p_gate as pg, p_drive as dr, p_mover as mv, p_frame as fr, p_deck as dk, p_bell as bl
from p_drive import AX
XT,XM=LANE['T'],LANE['M']
def yz(x,a=(0,0)): return frame((0,1,0),(0,0,1),(1,0,0),(x,a[0],a[1]))             # print up = +x
def yzm(x,a=(0,0)): return frame((0,-1,0),(0,0,1),(-1,0,0),(x,a[0],a[1]))          # print up = -x (sketch mirrored)
def xz(y,x=0,z=0): return frame((1,0,0),(0,0,1),(0,-1,0),(x,y,z))                   # print up = -y
def xzu(y,x=0,z=0): return frame((-1,0,0),(0,0,1),(0,1,0),(x,y,z))                  # print up = +y (sketch mirrored)
def rx(x0,y,z): return frame((0,1,0),(0,0,1),(1,0,0),(x0,y,z))                      # steel along +x
def ry(y0,x,z): return frame((0,0,1),(1,0,0),(0,1,0),(x,y0,z))                      # steel along +y
NSEG=2
HEAD0=6                                                                             # cell under the reading line at rest
def tape_y0(): return -(10.+20*HEAD0)                                               # machine y of the start of segment 0
def build(keys=True):
    PARTS.clear(); STEEL.clear(); C,D1,D2,G,DR,ID,EQ,ST=(AX[k] for k in('C','D1','D2','G','DR','ID','EQ','ST'))
    # ---------------- frame
    part('side_plate_power',fr.side_plate('P'),[('fix',yz(XPO))],'frame')
    part('side_plate_far',fr.side_plate('F').mirror((1,0,0)),[('fix',yzm(XFO))],'frame')
    part('outer_plate',fr.outer_plate(),[('fix',yz(XO[0]))],'frame')
    V=lambda x,y,z: frame((1,0,0),(0,1,0),(0,0,1),(x,y,z-5)); Hh=lambda x,y,z: frame((1,0,0),(0,0,-1),(0,1,0),(x,y-5,z))
    part('tie_long',fr.tie(XFI-XPI),[('fix',V(XPI,*p)) for p in fr.TIES]+[('fix',Hh(XPI,*p)) for p in fr.FEET],'yellow')
    part('tie_short',fr.tie(XPO-XO[1],XO[1]-XO[0],SP_T),[('fix',(Hh if p[1]<-50 else V)(XO[1],*p)) for p in fr.POSTS.values()],'yellow')
    wd=[]; wv=lambda x,s,y,z,h: wd.append(('fix',frame((0,0,1),(s,0,0),(0,s,0),(x,y-s*fr.WT/2,z+h-17.8))))       # upright wedge, tip down
    wh=lambda x,s,y,z: wd.append(('fix',frame((0,-1,0),(s,0,0),(0,0,s),(x,y-5+17.8,z-s*fr.WT/2))))                 # lying wedge, tip towards +y
    for p in fr.TIES: wv(XFO,1,*p,5); wv(XPO,-1,*p,5)
    wh2=lambda x,s,y,z: wd.append(('fix',frame((0,1,0),(s,0,0),(0,0,-s),(x,y+5-17.8,z+s*fr.WT/2))))                # same, tip towards -y (goes in from the outside)
    for p in fr.FEET: f=wh if p[0]<0 else wh2; f(XFO,1,*p); f(XPO,-1,*p)
    for p in fr.POSTS.values():
        f=(wh if p[1]<-50 else (lambda x,s,y,z: wv(x,s,y,z,5))); f(XPI,1,*p); f(XO[0],-1,*p)
    for y in fr.DT_Y['F']: wv(XFO,1,y,fr.DT_Z[1],0)
    for y in fr.DT_Y['P']: wv(XPO,-1,y,fr.DT_Z[1],0)
    part('wedge',fr.wedge(),wd,'red',extra=4)
    part('prop',fr.prop(),[],'dark',extra=2)
    part('deck',dk.deck(),[('fix',ID)] if False else [('fix',tr())],'frame')
    part('bridge',dk.bridge(),[('fix',xz(fr.BRIDGE[0]+4))],'yellow')
    # ---------------- gate
    x=XPO-.1
    part('gate_power',pg.gate_plate('P'),[('gate',yz(XGP[0]))],'blue'); part('gate_far',pg.gate_plate('F'),[('gate',yzm(XGF[1]))],'blue')
    for d in(4,5): steel('gate_weight_%d'%d,d,pg.WL_,[('gate',tr(XGF[1]-.2-d/2,y,pg.WZ0+.5)) for y,q in pg.WEIGHTS if q==d])          # left-over rods, only there for their weight
    part('slider',pg.slider(),[('slider',yz(XS[0]))],'yellow'); part('hook',pg.hook(),[('hook',yz(XS[0]))],'red')
    part('cam_disc',pg.disc(),[('crank',yz(XD[0],C))],'red')
    part('guide_roller',pg.guide_roller(),[('fix',yzm(x,(0,z))) for z in GUZ]+[('fix',yz(XFO+.1,(0,z))) for z in GUZ],'dark')
    part('slider_roller',pg.slider_roller(),[('fix',yzm(XPO-7.35,(0,GUZ[1])))],'dark')
    part('rod_cap',pg.cap(),[('fix',yzm(XPO-7.4,(0,GUZ[0]))),('fix',yzm(XPO-16.55,(0,GUZ[1])))]+[('fix',yz(XFO+7.4,(0,z))) for z in GUZ],'dark')
    part('crank_spacer',dr.ring_spacer(7.2,6.2,ROD_M+.4),[('fix',yzm(XPO-.05,C))],'dark'); part('crank_roller',pg.crank_roller(),[('fix',yzm(XPO-7.35,C))],'dark')
    part('crank_washer',pg.crank_washer(),[('fix',yzm(XPO-16.4,C))],'dark')      # ends 0.1 before the hex tube
    part('hook_roller',pg.hook_roller(),[('hook',yz(XS[1]+.1,pg.KG))],'dark')
    part('cam_roller',pg.cam_roller(),[('slider',yz(XD[1]-5.15,(0,ZC-R0)))],'dark')
    steel('guide_rod_upper',ROD_S,198,[('fix',rx(-108.7,0,GUZ[0]))]); steel('guide_rod_lower',ROD_S,207,[('fix',rx(-117.8,0,GUZ[1]))])
    steel('lift_pin',ROD_M,19,[('gate',rx(-111.3,0,ZH))]); steel('hook_pivot',ROD_M,14.5,[('gate',rx(-111.3,*pg.KP))])
    steel('hook_guide_pin',ROD_S,23,[('hook',rx(-111.5,*pg.KG))]); steel('cam_roller_axle',ROD_S,14,[('slider',rx(-118.2,0,ZC-R0))])
    # equaliser
    part('equaliser_bar',dr.hexbar(186.5),[('EQ',dr.F_tube(-103.0,*EQ))],'grey')
    part('eq_pinion_power',dr.eq_pinion(-1),[('EQ',yz(-102.8,EQ))],'red'); part('eq_pinion_far',dr.eq_pinion(1),[('EQ',yzm(83.3,EQ))],'red')
    part('bushing_plate',dr.bushing(9.2,1.4,name='A'),[(g,yzm(XPI+1.45,a)) for g,a in(('D1',D1),('D2',D2),('EQ',EQ))]+[('EQ',yz(XFI-1.45,EQ))],'dark')
    # ---------------- crank shaft and gears
    xo=-162.2; t=dr.tube(-112.9-xo,lip=True); t=sub(t,dr.crank_notch(0)); part('crank_tube',t,[('crank',dr.F_tube(xo,*C))],'grey')
    part('hex_washer',dr.sleeve(.8,12.),[('crank',yz(XG[1]+.1,C))],'dark')
    part('gear_crank',dr.crank_gear('C'),[('crank',yz(XG[0],C))],'yellow'); part('gear_D1',dr.crank_gear('D1'),[('D1',yz(XG[0],D1))],'yellow'); part('gear_D2',dr.crank_gear('D2'),[('D2',yz(XG[0],D2))],'yellow')
    part('sleeve_6.8',dr.sleeve(6.8),[(g,yzm(XG[0]-.05,a)) for g,a in(('crank',C),('D1',D1),('D2',D2))],'dark')
    part('bushing_outer',dr.bushing(8.4,1.4,name='B'),[(g,yzm(XG[0]-6.9,a)) for g,a in(('crank',C),('D1',D1),('D2',D2))],'dark')
    part('crank_arm',dr.crank_arm(),[('crank',yzm(-148.3,C))],'red'); part('grip',dr.grip(),[('crank',yzm(-159.,(C[0],C[1]+dr.CRK)))],'yellow'); part('grip_cap',dr.grip_cap(),[('crank',yzm(-197.6,(C[0],C[1]+dr.CRK)))],'red')
    steel('crank_core',ROD_M,72.5,[('crank',rx(-161.,*C))]); steel('grip_rod',ROD_M,55,[('crank',rx(-203.6,C[0],C[1]+dr.CRK))]); steel('crank_pin',ROD_L,30,[('crank',frame((0,0,1),(1,0,0),(0,1,0),(-155.25,C[0]-15,C[1]+HEX/2+.7)))])
    # D1, D2
    part('drum_tube',dr.tube(112.0,lip=8.2),[('D1',dr.F_tube(-147.3,*D1)),('D2',dr.F_tube(-147.3,*D2))],'grey')
    part('sleeve_27.2',dr.sleeve(27.2),[('D1',yzm(-95.7,D1)),('D2',yzm(-95.7,D2))],'dark')
    part('recentre_disc',mv.recentre_disc(),[('D1',yz(mv.RC_X[0],D1))],'red')
    part('sleeve_20.2',dr.sleeve(20.2),[('D1',yz(-72.85,D1)),('D2',yz(-85.03,D2))],'dark')
    part('mid_lock',mv.mid_lock(),[('D1',yz(XM-mv.MIDT,D1)),('D2',yz(XM-mv.MIDT,D2))],'blue')
    part('carrier_D1',mv.carrier('D1'),[('D1',yzm(XM+mv.CAR[1],D1))],'blue'); part('carrier_D2',mv.carrier('D2'),[('D2',yz(XM-mv.CAR[1],D2))],'blue')
    part('sleeve_12.2',dr.sleeve(12.2),[('D2',yz(XM+mv.MIDT+.03,D2))],'dark')
    part('collar_8',dr.cap8(),[('D1',yz(XM+mv.CAR[1]+.1,D1)),('D2',yz(XM+mv.CAR[1]+.1,D2)),('DR',yzm(XGN[0]-.3,DR))],'dark')
    steel('drum_core',ROD_M,212,[('D1',rx(-139.0,*D1)),('D2',rx(-139.0,*D2))])
    for n,s in(('D1',1),('D2',-1)):
        a=radians(mv.PIN_REST[n]); y,z=AX[n][0]+mv.RPIN*cos(a),AX[n][1]+mv.RPIN*sin(a); x0=XM+mv.PEND if s>0 else XM-mv.PEND-11.
        STEEL.setdefault('star_drive_pin',dict(d=ROD_S,len=11.,place=[]))['place'].append((n,rx(x0,y,z)))
    # geneva
    part('geneva_driver',dr.geneva_driver(),[('G',yzm(XG[1],G))],'yellow'); part('geneva_wheel',dr.geneva_part(),[('DR',yz(XGN[0],DR))],'blue')
    part('spacer_27.6',dr.ring_spacer(27.6,7.,ROD_S+.4),[('fix',yzm(XPO-.1,G))],'dark'); part('spacer_1.2',dr.ring_spacer(1.2,8.,ROD_S+.4),[('fix',yzm(XGN[0]-.1,G))],'dark')
    a=radians(dr.G_PIN0); rp=dr.geneva_geom()[0]; steel('geneva_pin',ROD_S,13.5,[('G',rx(XGN[0]+.5,G[0]+rp*cos(a),G[1]+rp*sin(a)))]); steel('geneva_axle',ROD_S,56.5,[('fix',rx(-145.3,*G))])
    # belt drums
    part('belt_tube',dr.tube(204.4,grip=14.),[('DR',dr.F_tube(-138.2,*DR))],'grey'); part('idler_tube',dr.tube(151.9),[('ID',dr.F_tube(-85.7,*ID))],'grey')
    part('sleeve_36.0',dr.sleeve(36.0),[('DR',yzm(-95.75,DR))],'dark'); part('bushing_thin',dr.bushing(9.0,.8,name='C'),[('DR',yzm(XPI+.8,DR))],'dark')
    P_,F_=XPI+.8,XFI-.8                                                              # stack on both drums: washer, outer plate, inner plate, two sleeves, inner plate, outer plate, washer
    part('sprocket_O',dr.sprocket_O(),[(g,yz(P_,a)) for g,a in(('DR',DR),('ID',ID))]+[(g,yzm(F_,a)) for g,a in(('DR',DR),('ID',ID))],'red')
    part('sprocket_I',dr.sprocket_I(),[(g,yz(P_+3.8,a)) for g,a in(('DR',DR),('ID',ID))]+[(g,yzm(F_-3.8,a)) for g,a in(('DR',DR),('ID',ID))],'red')
    part('sleeve_55.6',dr.sleeve(55.6),[(g,yz(P_+18.0,a)) for g,a in(('DR',DR),('ID',ID))]+[(g,yzm(F_-18.0,a)) for g,a in(('DR',DR),('ID',ID))],'dark')
    part('spring_washer',dr.spring_washer(),[(g,yz(P_+73.6,a)) for g,a in(('DR',DR),('ID',ID))]+[(g,yzm(F_-73.6,a)) for g,a in(('DR',DR),('ID',ID))],'green')
    part('drum_washer',dr.drum_washer(),[('DR',yz(F_,DR)),('ID',yz(F_,ID)),('ID',yz(P_-.8,ID))],'dark')
    steel('belt_core',ROD_M,216,[('DR',rx(-142.8,*DR))]); steel('idler_core',ROD_M,166,[('ID',rx(-92.8,*ID))])
    # ---------------- tape mover
    part('star',mv.star_part(),[('star',yz(XM-mv.STAR_T/2,ST))],'yellow'); part('tape_gear',mv.tape_gear(),[('tgear',comp(rotx(mv.TG_PHASE,(0,*ST)),yz(XT-mv.TGW/2,ST)))],'red')
    steel('star_rod',ROD_S,166,[('fix',rx(-92.8,*ST))])
    part('move_lever',mv.m_lever(),[('M',xzu(-LEVER_W/2,XM))],'red'); part('recentre_arm',mv.recentre_arm(),[('M',xz(YD1+mv.NOSE[1]/2,XM))],'yellow'); part('fork',mv.fork(),[('M',xzu(YS-mv.FO_T/2,XM))],'yellow')
    steel('move_pivot',ROD_L,100.5,[('fix',ry(-8.7,XM,0))]); steel('move_tie',ROD_L,86,[('M',ry(-6,XM,mv.TIE))])
    # ---------------- cells and tape
    Fs=lambda x,y: frame((-1,0,0),(0,1,0),(0,0,-1),(x,y,pc.ZS_TOP))
    part('strip_1',pc.strip(1),[('fix',Fs(LANE[k],0)) for k in('S1','S2','M')],'dark')
    lv=[('S1',xzu(-LEVER_W/2,LANE['S1'])),('S2',xzu(-LEVER_W/2,LANE['S2']))]; y0=tape_y0()
    lv+=[('T%d'%i,xzu(y0+10+20*i-LEVER_W/2,XT)) for i in range(8*NSEG)]; part('lever',mv.lever_solid(),lv,'white')
    part('tape_segment',pc.tape_segment(),[('tape',tr(XT,y0+160*k,0)) for k in range(NSEG)],'blue')
    part('tape_cap_start',pc.tape_cap(-1),[('tape',tr(XT,y0,0))],'red'); part('tape_cap_end',pc.tape_cap(1),[('tape',tr(XT,y0+160*NSEG,0))],'red')
    part('bowtie',pc.bowtie(),[('tape',tr(XT+s*pc.BOWX,y0+160*k,ZRT+.1)) for s in(-1,1) for k in range(NSEG+1)],'yellow',extra=2)
    part('strip_8',pc.strip(8,True),[('tape',Fs(XT,y0+10+160*k)) for k in range(NSEG)],'dark')
    steel('state_pivot',ROD_L,18.5,[('fix',ry(-10,LANE[k],0)) for k in('S1','S2')]); steel('tape_pivot',ROD_L,160*NSEG+13,[('tape',ry(y0-6.5,XT,0))])
    balls=[('b'+k,tr(LANE[k],0,-R2)) for k in('S1','S2','M')]+[('bT%d'%i,tr(XT,y0+10+20*i,-R2)) for i in range(8*NSEG)]
    STEEL['ball_3']=dict(d=BALL,len=0,place=balls)
    # ---------------- bell and catch
    part('bell_stand',bl.stand(),[('fix',tr())],'blue'); part('bell_hammer',bl.hammer(),[('HM',yz(bl.XB-bl.HW/2,bl.PV))],'red')
    part('catch',bl.catch(),[('fix',yz(bl.SLX[0]))],'green')
    steel('chime',ROD_S,90,[('fix',ry(bl.CHY[0],bl.XB,bl.CH[1]))]); steel('bell_pivot',ROD_L,13.5,[('fix',rx(bl.XB-6.6,*bl.PV))]); q=bl._r((-bl.LH,0)); steel('bell_weight',ROD_M,14.5,[('HM',rx(bl.XB-7.25,bl.PV[0]+q[0],bl.PV[1]+q[1]))])
    q=bl._r((-bl.LH,bl.STRZ)); STEEL['ball_5']=dict(d=bl.BALLS,len=0,place=[('HM',tr(bl.XB,bl.PV[0]+q[0],bl.PV[1]+q[1]))])
    # ---------------- belt
    FL={('I','P'):frame((0,1,0),(0,0,-1),(-1,0,0),(XBAR[0]-IPL[0],0,0)),('O','P'):frame((0,1,0),(0,0,-1),(-1,0,0),(XBAR[0]-OPL[0],0,0)),
        ('I','F'):frame((0,-1,0),(0,0,-1),(1,0,0),(XBAR[1]+IPL[0],0,0)),('O','F'):frame((0,-1,0),(0,0,-1),(1,0,0),(XBAR[1]+OPL[0],0,0))}
    for k,fn in(('I',pb.link_I),('O',pb.link_O)):
        part('link_'+k,fn(),[('L%d'%i,FL[(k,s)]) for i in range(NBAR) if 'IO'[i%2]==k for s in 'PF'],'grey' if k=='I' else 'white')
    part('bar',pb.bar(),[('B%d'%i,pb.F_BAR) for i in range(NBAR)],'yellow')
    if keys: program_keys()
ZRT=pc.ZRTIP
# ---- programs. a rule: tests for (S1,S2,T), writes for (S1,S2,T,M), bell.  '.' = no key
PROGRAM=dict(name='Add one to a binary number',rules=[('0','.','01','.','.','.','R',0),('0','.','_','1','.','.','L',0),('1','.','1','.','.','0','L',0),('1','.','0_','_','.','1','.',1)],
             tape='1011',state=('0','_'))
def F_key(kind,x): return frame((1,0,0),(0,0,1),(0,-1,0),(x,TEST_Y[1],-UNDER)) if kind=='t' else frame((-1,0,0),(0,0,1),(0,1,0),(x,-BAR_Y/2-LIP,-UNDER))
def bar_rules(P=None):
    """rule number carried by every bar (None = blank)"""
    P=P or PROGRAM; n=len(P['rules']); reps=NBAR//n; return [i%n if i<reps*n else None for i in range(NBAR)]
def program_keys(P=None):
    P=P or PROGRAM
    K=pb.all_keys()
    T_={};W_={}; bells=[]; order=bar_rules(P)
    for i in range(NBAR):
        b=(-i)%NBAR                                                        # rule i is read i turns from now: it hangs on link -i
        if order[i] is None: continue
        r=P['rules'][order[i]]
        for lane,v in zip(('S1','S2','T'),r[:3]):
            if v!='.': T_.setdefault(v,[]).append(('B%d'%b,F_key('t',LANE[lane])))
        for lane,v in zip(('S1','S2','T','M'),r[3:7]):
            if v!='.': W_.setdefault({'L':'0','R':'1'}.get(v,v),[]).append(('B%d'%b,F_key('w',LANE[lane])))
        if r[7]: bells.append(('B%d'%b,F_key('w',LANE['B'])))
    for v,pl in T_.items(): part('test_'+v,K['test_'+v],pl,'blue')
    for v,pl in W_.items(): part('write_'+v,K['write_'+v],pl,'red')
    if bells: part('bell_key',K['bell_key'],bells,'yellow')
if __name__=='__main__':
    import time; t=time.time(); build(); print('%.1f s'%(time.time()-t))
    v=0; n=0
    for k,p in PARTS.items(): g=p['solid'].volume()*1.24e-3; v+=g*len(p['place']); n+=len(p['place']); print('%-18s x%-3d %6.1f g  %s'%(k,len(p['place']),g,[round(x) for x in p['solid'].bounding_box()]))
    print('printed pieces',n,'solid mass g',round(v))
    for k,s in STEEL.items(): print('%-18s d%g x %g  x%d'%(k,s['d'],s['len'],len(s['place'])))
