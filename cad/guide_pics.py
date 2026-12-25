"""Pictures of the assembly steps. guide_pics.py <out dir> [picture names]   (paths = the ones checked in steps.py)
Every picture: base = pieces that are already there (pale), new = [(pieces, offset, options)]. Writes PNG and the label positions (json)."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from params import *; from solid import *; from reg import PARTS,STEEL
import machine as mc, p_frame as fr, steps as st
from render import *
pick=st.pick
LAY=T([[0,1,0,0],[0,0,1,0],[1,0,0,0]])          # lying, inner side up: right=+y away=+z up=+x
FLIP=T([[0,-1,0,0],[0,0,1,0],[-1,0,0,0]])       # lying, outer side up
UP=tr()
HI='#ff7a00'
G_A=['tie_short','wedge:8,10,12,14,16','side_plate_power']
G_D2=['drum_tube:1','bushing_plate:1','sleeve_20.2:1','carrier_D2','#star_drive_pin:1','mid_lock:1','sleeve_12.2','collar_8:1','#drum_core:1']
G_D1=['drum_tube:0','bushing_plate:0','recentre_disc','sleeve_20.2:0','mid_lock:0','carrier_D1','#star_drive_pin:0','collar_8:0','#drum_core:0','star','#star_rod']
G_DR=['belt_tube','#belt_core','bushing_thin','sprocket_O:0,2','sprocket_I:0,2','sleeve_55.6:0,2','spring_washer:0,2','drum_washer:0']
G_ID=['idler_tube','#idler_core','sprocket_O:1,3','sprocket_I:1,3','sleeve_55.6:1,3','spring_washer:1,3','drum_washer:1,2']
G_EQ=['equaliser_bar','bushing_plate:2']; G_TI=['tie_long']
G_DE=['deck','tape_gear','strip_1:0,1','lever:0,1','#state_pivot','#ball_3:0,1']; G_BR=['bridge']
G_RO=['strip_1:2','#ball_3:2','move_lever','fork','recentre_arm','#move_pivot','#move_tie']
G_FA=['bushing_plate:3','side_plate_far','wedge:0,2,4,6,18,19,20,21']; G_FW=['wedge:1,3,5,7,22,23']
G_BE=['bell_stand','bell_hammer','#chime','#bell_pivot','#bell_weight','#ball_5']
G_RD=['#guide_rod_upper','#guide_rod_lower']; G_GR=['guide_roller']
G_GP=['gate_power','#lift_pin','#hook_pivot','eq_pinion_power']; G_GF=['gate_far','#gate_weight_5','#gate_weight_4','eq_pinion_far']; G_CP=['rod_cap:0,2,3']
G_S1=['#crank_core','crank_spacer','crank_roller','slider_roller']; G_S2=['slider','hook','#hook_guide_pin','hook_roller','#cam_roller_axle','cam_roller']; G_S3=['rod_cap:1','crank_washer']
G_G0=['#geneva_axle','spacer_27.6','sleeve_27.2','sleeve_36.0']; G_G1=['cam_disc','crank_tube','hex_washer','gear_crank']; G_G2=['gear_D1','gear_D2']; G_G3=['geneva_driver','#geneva_pin','geneva_wheel']; G_G4=['collar_8:2','spacer_1.2','sleeve_6.8']
G_OU=['catch','bushing_outer','outer_plate','wedge:9,11,13,15,17']; G_CR=['crank_arm','grip','#grip_rod','grip_cap','#crank_pin']
TP=['tape_segment','tape_cap_start','tape_cap_end','bowtie:0,1,2,3,4,5','strip_8','lever:2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17','#tape_pivot','#ball_3:3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18']
FR1=G_A+G_D2+G_D1+G_DR+G_ID+G_EQ+G_TI+G_DE+G_BR+G_RO; FR2=FR1+G_FA+G_FW+G_BE
FR3=FR2+G_RD+G_GR+G_GP+G_GF+G_CP; FR4=FR3+G_S1+G_S2+G_S3; FR5=FR4+G_G0+G_G1+G_G2+G_G3+G_G4; FR6=FR5+G_OU+G_CR
STEELC='#b9c0ca'
def col(n,steel): return STEELC if steel else ('#55534c' if PARTS[n]['color']=='#2b2a27' else PARTS[n]['color'])
def prop_solid(y,z): return fr.prop().transform(frame((0,1,0),(0,0,1),(1,0,0),(XPO-fr.PROP,y,z)))
PROPS=((-62.,118.),(62.,118.))
def asm(base,new,az,el,W=1500,H=1000,D=UP,box=None,extra=(),margin=1.06,ss=2,fitnew=True,arrows=True,hl=True,labels=()):
    """new = [(sel, offset, dict(arrow=(from,to) optional))]"""
    S=Scene(); L=lambda s: s.transform(D); done=set(pick(base)); fit=[]
    for p in sorted(done): S.add(L(st.solid_of(*p)),col(p[0],p[2]),pale=True)
    for s,c in extra: S.add(L(s),c)
    ar=[]
    for it in new:
        sel,off=it[0],np.array(it[1],float); o=it[2] if len(it)>2 else {}; lo=np.full(3,1e9); hi=-lo
        for p in pick(sel):
            s=st.solid_of(*p).translate(tuple(off)); S.add(L(s),col(p[0],p[2]),line=HI if hl and np.abs(off).max()<1 and base else None); b=s.bounding_box(); lo=np.minimum(lo,b[:3]); hi=np.maximum(hi,b[3:])
        c=(lo+hi)/2; a=np.array(o['at'],float)+off if 'at' in o else c
        if np.abs(off).max()>1 and arrows and not o.get('noarrow'): q=o.get('k',(.12,.92)); e=off-np.array(o.get('tgt',Z),float); ar.append((a-e*q[0],a-e*q[1]))
    v=S.view(az,el,W,H,box=None if box is None else np.sort(np.array([D[:,:3]@np.array(q,float) for q in box]),axis=0),margin=margin); im=S.render(v,ss=ss,lw=1.25)
    P=lambda q: S.project(v,D[:,:3]@np.array(q,float))[0]
    for a,b in ar: arrow(im,P(a),P(b),w=max(7,W//170),head=max(20,W//58),rim=3)
    return im,[(t,*map(float,P(q))) for t,q in labels]
def row(items,az=-90,el=24,W=1500,H=420,gap=9.,margin=1.04,names=None,tilt=0):
    """parts lined up along the shaft (x). items = [(sel, label)], from left to right"""
    S=Scene(); x=0.; lab=[]
    for sel,lb in items:
        P=pick(sel); B=np.array([st.solid_of(*p).bounding_box() for p in P]); lo=B[:,:3].min(0); hi=B[:,3:].max(0); ax=(0,0)
        c=AXIS.get(P[0][0]+(':%d'%P[0][1]),AXIS.get(P[0][0])) ; cy,cz=c if c else ((lo[1]+hi[1])/2,(lo[2]+hi[2])/2)
        for p in P: S.add(st.solid_of(*p).translate((x-lo[0],-cy,-cz)),col(p[0],p[2]))
        lab.append((lb,(x+(hi[0]-lo[0])/2,0,lo[2]-cz),(x+(hi[0]-lo[0])/2,0,hi[2]-cz))); x+=hi[0]-lo[0]+gap
    v=S.view(az,el,W,H,margin=margin); im=S.render(v,ss=2,lw=1.25)
    return im,[(t,*map(float,S.project(v,a)[0]),float(S.project(v,b)[0][1])) for t,a,b in lab]
def axes():
    from p_drive import AX
    A={}
    for k,(y,z) in AX.items(): A[k]=(y,z)
    m={'drum_tube:0':'D1','drum_tube:1':'D2','bushing_plate:0':'D1','bushing_plate:1':'D2','bushing_plate:2':'EQ','sleeve_20.2:0':'D1','sleeve_20.2:1':'D2','carrier_D1':'D1','carrier_D2':'D2','mid_lock:0':'D1','mid_lock:1':'D2','sleeve_12.2':'D2','collar_8:0':'D1','collar_8:1':'D2','collar_8:2':'DR','drum_core:0':'D1','drum_core:1':'D2','recentre_disc':'D1','star':'ST','star_rod':'ST',
       'belt_tube':'DR','belt_core':'DR','bushing_thin':'DR','idler_tube':'ID','idler_core':'ID','cam_disc':'C','crank_tube':'C','crank_core':'C','hex_washer':'C','gear_crank':'C','equaliser_bar':'EQ'}
    r={k:A[v] for k,v in m.items()}
    for n in('sprocket_O','sprocket_I','sleeve_55.6','spring_washer','drum_washer'):
        for i,(g,F) in enumerate(PARTS[n]['place']): r['%s:%d'%(n,i)]=A[g]
    return r
AXIS={}
Z=(0,0,0)
def under(sel,off):
    b=np.array([st.solid_of(*p).bounding_box() for p in pick([sel])]); lo=b[:,:3].min(0); hi=b[:,3:].max(0); return ((lo[0]+hi[0])/2+off[0],(lo[1]+hi[1])/2+off[1],lo[2]+off[2])
def meet():
    from p_drive import AX
    return [(t,(-150,*[(AX[a][k]+AX[b][k])/2 for k in(0,1)])) for t,a,b in(('1','C','D1'),('2','D1','D2'),('3','C','G'))]
def wv(ks,off): return [(['wedge:%d'%k],off) for k in ks]
def pictures():
    d={}
    d['posts_a']=lambda: asm(['side_plate_power'],[(['tie_short:%d'%i],(-75,0,0)) for i in range(5)],-90-18,42,D=FLIP,labels=[(n,(XPO-75-50,p[0],p[1])) for n,p in fr.POSTS.items()])
    d['posts_b']=lambda: asm(['side_plate_power','tie_short'],wv((8,12,16),(0,0,45))+wv((10,14),(0,-45,0)),-90+14,46,D=LAY,extra=[(prop_solid(*q),'#55534c') for q in PROPS])
    d['d2_row']=lambda: row([(['drum_tube:1'],'Drum tube'),(['bushing_plate:1'],'Bushing A'),(['sleeve_20.2:1'],'Sleeve 20.2'),(['carrier_D2','#star_drive_pin:1'],'Carrier 2, pin 5 x 11'),(['mid_lock:1'],'Mid lock'),(['sleeve_12.2'],'Sleeve 12.2'),(['#drum_core:1'],'Rod 8 x 212'),(['collar_8:1'],'Collar')],el=20,H=330)
    d['d2']=lambda: asm(G_A,[(G_D2,(120,0,0),dict(at=(-20,YD2,ZS)))],-90+20,40,D=LAY,extra=[(prop_solid(*q),'#cfcdc6') for q in PROPS])
    d['d1_row']=lambda: row([(['drum_tube:0'],'Drum tube'),(['bushing_plate:0'],'Bushing A'),(['recentre_disc'],'Recentring disc'),(['sleeve_20.2:0'],'Sleeve 20.2'),(['mid_lock:0'],'Mid lock'),(['carrier_D1','#star_drive_pin:0'],'Carrier 1, pin 5 x 11'),(['#drum_core:0'],'Rod 8 x 212'),(['collar_8:0'],'Collar')],el=20,H=330)
    d['d1']=lambda: asm(G_A+G_D2,[(G_D1,(120,0,0),dict(at=(-20,YD1,ZS)))],-90+20,40,D=LAY,extra=[(prop_solid(*q),'#cfcdc6') for q in PROPS])
    d['star_close']=lambda: asm(G_D2,[(G_D1,Z)],-90-28,32,W=1000,H=760,D=LAY,box=((-90,-5,-95),(-20,150,10)),hl=False)
    d['dr_row']=lambda: row([(['belt_tube'],'Belt tube'),(['bushing_thin'],'Bushing C'),(['sprocket_O:0'],'Plate O'),(['sprocket_I:0'],'Plate I'),(['sleeve_55.6:0'],'Sleeve 55.6'),(['spring_washer:0'],''),(['spring_washer:2'],'2 spring washers'),(['sleeve_55.6:2'],'Sleeve 55.6'),(['sprocket_I:2'],'Plate I'),(['sprocket_O:2'],'Plate O'),(['drum_washer:0'],'Washer 30')],el=18,H=290,gap=11)
    d['id_row']=lambda: row([(['idler_tube'],'Idler tube'),(['drum_washer:2'],'Washer 30'),(['sprocket_O:1'],'Plate O'),(['sprocket_I:1'],'Plate I'),(['sleeve_55.6:1'],'Sleeve 55.6'),(['spring_washer:1'],''),(['spring_washer:3'],'2 spring washers'),(['sleeve_55.6:3'],'Sleeve 55.6'),(['sprocket_I:3'],'Plate I'),(['sprocket_O:3'],'Plate O'),(['drum_washer:1'],'Washer 30')],el=18,H=290,gap=11)
    d['drums']=lambda: asm(G_A+G_D2+G_D1,[(G_DR,(150,0,0),dict(at=(-60,YD,ZD))),(G_ID,(150,0,0),dict(at=(-30,-YD,ZD)))],-90+16,36,D=LAY,extra=[(prop_solid(*q),'#cfcdc6') for q in PROPS])
    B=G_A+G_D2+G_D1+G_DR+G_ID
    d['ties']=lambda: asm(B,[(G_EQ,(120,0,0),dict(at=(-60,YEQ,ZEQ)))]+[(['tie_long:%d'%i],(120,0,0),dict(at=(-60,*([p for p in fr.TIES+fr.FEET][i])))) for i in range(4)],-90+16,36,D=LAY,extra=[(prop_solid(*q),'#cfcdc6') for q in PROPS])
    cell=lambda k,i: [(['strip_1:%d'%i],(0,-48,0)),(['#ball_3:%d'%i],(0,0,30)),(['lever:%d'%i],(0,0,58)),(['#state_pivot:%d'%i],(0,-62,0))]
    d['cell']=lambda: asm(['deck'],cell('S1',0)+[(['tape_gear'],(0,0,45))],-60,30,W=1100,H=900,box=((-30,-75,-45),(75,90,100)))
    B2=B+G_EQ+G_TI
    d['deck']=lambda: asm(B2,[(G_DE,(130,0,0),dict(at=(-10,20,-25)))],-90+22,38,D=LAY,extra=[(prop_solid(*q),'#cfcdc6') for q in PROPS])
    d['bridge']=lambda: asm(G_A+G_D2+G_D1+G_EQ+['tie_long:2,3']+G_DE,[(G_BR,(80,0,0),dict(at=(-62,88,-4)))],90+38,44,W=1100,H=850,D=LAY,box=((-90,-20,-60),(50,125,60)))
    d['rocker_parts']=lambda: asm([],[(['move_lever'],(0,-46,14)),(['recentre_arm'],(0,-10,30)),(['fork'],(0,30,14)),(['#move_pivot'],(0,150,0)),(['#move_tie'],(0,120,0))],-20,24,W=1300,H=560,arrows=False,labels=[('M lever',under('move_lever',(0,-46,14))),('Centring arm',under('recentre_arm',(0,-10,30))),('Fork',under('fork',(0,30,14))),('Rod 4 × 100.5',under('#move_pivot',(0,150,0))),('Rod 4 × 86',under('#move_tie',(0,120,0)))])
    NB_=G_A+G_D2+G_D1+G_EQ+['tie_long:2,3']                                       # without belt drums and upper ties, they are in front
    d['rocker']=lambda: asm(NB_+G_DE+G_BR,[(['strip_1:2'],(0,-60,0)),(['#ball_3:2'],(0,0,40)),(['move_lever'],(0,0,62)),(['fork'],(0,0,62)),(['recentre_arm'],(0,0,62)),(['#move_pivot'],(0,95,0),dict(at=(LANE['M'],60,0))),(['#move_tie'],(0,95,0),dict(at=(LANE['M'],50,mv_tie())))],90+38,44,W=1400,H=950,D=LAY,box=((-95,-85,-40),(-10,190,95)))
    d['rocker_done']=lambda: asm(NB_+G_DE+G_BR,[(G_RO,Z)],90+38,44,W=1000,H=760,D=LAY,box=((-90,-35,-40),(-15,110,55)))
    d['far']=lambda: asm(FR1,[(['side_plate_far','bushing_plate:3'],(95,0,0),dict(at=(70,-60,-60)))],-90+18,34,D=LAY,extra=[(prop_solid(*q),'#cfcdc6') for q in PROPS])
    d['far_wedges']=lambda: asm(FR1+['side_plate_far','bushing_plate:3'],wv((0,2,18,19,20,21),(0,0,38))+wv((4,),(0,-38,0))+wv((6,),(0,38,0)),-90+18,44,D=LAY)
    d['upright']=lambda: asm(FR1+G_FA,wv((1,3,22,23),(0,0,38))+wv((5,),(0,-38,0))+wv((7,),(0,38,0)),180+28,18)
    d['bell_parts']=lambda: asm([],[(['bell_stand'],Z),(['bell_hammer'],(0,0,42)),(['#bell_weight'],(-38,0,42),dict(tgt=(0,0,42))),(['#ball_5'],(0,0,14),dict(tgt=(0,0,42))),(['#bell_pivot'],(-42,0,0)),(['#chime'],(0,-70,0))],180+40,24,W=1100,H=720)
    d['bell']=lambda: asm(FR1+G_FA+G_FW,[(G_BE,(0,0,55))],-60,26,W=1300,H=950,box=((-90,-130,-60),(60,60,100)))
    d['gates_pins']=lambda: asm([],[(['gate_power'],Z),(['#lift_pin'],(-40,0,0)),(['#hook_pivot'],(-40,0,0))],180+35,20,W=700,H=950)
    d['gates_p']=lambda: asm(FR2+['#guide_rod_lower:0'][:0],[(['#guide_rod_upper'],(-120,0,0),dict(at=(-100,0,GUZ[0]))),(['#guide_rod_lower'],(-120,0,0),dict(at=(-110,0,GUZ[1]))),(['guide_roller:0'],(-75,0,0)),(['guide_roller:1'],(-75,0,0)),(['gate_power','#lift_pin','#hook_pivot'],(-48,0,0)),(['eq_pinion_power'],(-48,0,0)),(['rod_cap:0'],(-70,0,0))],180+42,16,W=1300,H=1150,box=((-235,-110,-95),(-80,110,125)))
    d['gate_rods']=lambda: asm([],[(['gate_far'],Z),(['#gate_weight_5','#gate_weight_4'],(42,0,0))],-35,18,W=700,H=950)
    d['gates_f']=lambda: asm(FR2+G_RD+['guide_roller:0,1']+G_GP+['rod_cap:0'],[(['guide_roller:2'],(60,0,0)),(['guide_roller:3'],(60,0,0)),(['gate_far','#gate_weight_5','#gate_weight_4'],(34,0,0)),(['eq_pinion_far'],(34,0,0)),(['rod_cap:2'],(60,0,0)),(['rod_cap:3'],(60,0,0))],-38,16,W=1300,H=1150,box=((60,-110,-95),(150,110,125)))
    d['slider_parts']=lambda: asm([],[(['slider'],Z),(['cam_roller'],(-46,0,0)),(['#cam_roller_axle'],(-24,0,0)),(['hook'],(0,34,0)),(['#hook_guide_pin'],(-34,34,0),dict(tgt=(0,34,0))),(['hook_roller'],(34,34,0),dict(tgt=(0,34,0)))],180+40,20,W=800,H=900)
    d['slider_a']=lambda: asm(FR3,[(['#crank_core'],(-70,0,0)),(['crank_spacer'],(-52,0,0)),(['crank_roller'],(-34,0,0)),(['slider_roller'],(-44,0,0))],180+42,16,W=1100,H=1000,box=((-220,-80,-95),(-80,90,125)))
    d['slider_b']=lambda: asm(FR3+G_S1,[(G_S2,(-52,0,0),dict(at=(-108,0,20))),(['crank_washer'],(-72,0,0)),(['rod_cap:1'],(-72,0,0))],180+42,16,W=1100,H=1000,box=((-220,-80,-95),(-80,90,125)))
    d['crank_row']=lambda: row([(['#crank_core'],'Rod 8 x 72.5'),(['crank_tube'],'Crank tube'),(['gear_crank'],'Gear C'),(['hex_washer'],'Washer 24'),(['cam_disc'],'Cam disc')],el=20,H=420,gap=14)
    d['gears_a']=lambda: asm(FR4,[(['#geneva_axle'],(-60,0,0)),(['spacer_27.6'],(-34,0,0)),(['sleeve_27.2:0'],(-34,0,0)),(['sleeve_27.2:1'],(-34,0,0)),(['sleeve_36.0'],(-34,0,0))],180+38,14,W=1300,H=1100,box=((-215,-90,-95),(-80,140,130)))
    d['gears_b']=lambda: asm(FR4+G_G0,[(G_G1,(-60,0,0),dict(at=(-130,0,ZC))),(['gear_D1'],(-85,0,0)),(['gear_D2'],(-85,0,0))],180+38,14,W=1300,H=1100,box=((-235,-100,-95),(-80,190,130)))
    d['gears_c']=lambda: asm(FR4+G_G0+G_G1+G_G2,[(['geneva_driver','#geneva_pin'],(-55,0,0)),(['geneva_wheel'],(-85,0,0)),(['collar_8:2'],(-105,0,0)),(['spacer_1.2'],(-80,0,0)),(['sleeve_6.8:0'],(-60,0,0)),(['sleeve_6.8:1'],(-60,0,0)),(['sleeve_6.8:2'],(-60,0,0))],180+38,14,W=1300,H=1100,box=((-255,-100,-95),(-80,190,165)))
    d['marks']=lambda: asm([],[(['gear_crank','gear_D1','gear_D2','geneva_driver','#geneva_pin','geneva_wheel','crank_tube','drum_tube','belt_tube'],Z)],180,0,W=1300,H=1150,hl=False,box=((-160,-78,-120),(-100,190,165)),labels=meet())
    d['outer']=lambda: asm(FR5,[(['catch'],(-45,0,0)),(['bushing_outer:0'],(-50,0,0)),(['bushing_outer:1'],(-50,0,0)),(['bushing_outer:2'],(-50,0,0)),(['outer_plate'],(-105,0,0),dict(at=(-144,-60,-20)))],180+38,14,W=1400,H=1100,box=((-275,-110,-95),(-80,190,165)))
    d['outer_w']=lambda: asm(FR5+['catch','bushing_outer','outer_plate'],wv((9,13,17),(0,0,38))+wv((11,15),(0,-38,0)),180+30,14,W=1200,H=1000)
    d['crank']=lambda: asm(FR5+G_OU,[(['crank_arm'],(-45,0,0),dict(at=(-150,0,ZC))),(['#grip_rod'],(-75,0,0)),(['grip'],(-105,0,0)),(['grip_cap'],(-135,0,0)),(['#crank_pin'],(-45,55,0))],180+42,18,W=1300,H=1100,box=((-350,-110,-60),(-80,140,150)))
    d['tape_parts']=lambda: asm([],[(['tape_segment:0'],Z),(['strip_8:0'],(0,-150,0)),(['#ball_3:3,4,5,6,7,8,9,10'],(0,-150,24),dict(tgt=(0,-150,0))),(['lever:2,3,4,5,6,7,8,9'],(0,0,55)),(['tape_cap_start'],(0,-34,0))],-32,30,W=1500,H=760,arrows=True)
    d['tape']=lambda: asm([],[(['tape_segment','strip_8','lever:2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17','#ball_3:3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18'],Z),(['#tape_pivot'],(0,-250,0),dict(k=(.05,.25))),(['tape_cap_start'],(0,-60,0),dict(noarrow=1)),(['tape_cap_end'],(0,45,0))],-32,28,W=1500,H=640)
    d['tape_under']=lambda: asm([],[(['tape_segment','tape_cap_start','tape_cap_end'],Z),(['bowtie:0'],(0,0,-32)),(['bowtie:1'],(0,0,-32)),(['bowtie:2'],(0,0,-32)),(['bowtie:3'],(0,0,-32)),(['bowtie:4'],(0,0,-32)),(['bowtie:5'],(0,0,-32))],-32,-34,W=1500,H=640)
    d['tape_in']=lambda: asm(FR6,[(TP,(0,-190,0),dict(at=(-15,-60,-12),k=(.0,.45)))],180+52,20,W=1500,H=1000)
    for i,(a,b) in enumerate((('C','D1'),('D1','D2'),('C','G'))):
        d['mark%d'%(i+1)]=lambda a=a,b=b: mark_pic(a,b)
    d['keys']=lambda: keys_pic(); d['chain']=lambda: chain_pic(); d['link_in']=lambda: link_pic(); d['bar_in']=lambda: bar_pic(); d['levers']=lambda: lever_pic()
    for i,(phi,mt) in enumerate(((0,1),(47,1),(47,0),(118,1),(285,1),(0.1,1))): d['turn%d'%(i+1)]=lambda phi=phi,mt=mt,i=i: turn_pic(phi,mt,i)
    d['program']=lambda: whole_pic()
    for i,(ph,w_) in enumerate(((62.,'down'),(172.,'up'),(292.,'belt'))): d['empty%d'%(i+1)]=lambda ph=ph,w_=w_: empty_pic(ph,w_)
    d['empty4']=lambda: star_pic()
    d['belt1']=lambda: load_pic((),(0,-1,-2),n0=2); d['belt2']=lambda: load_pic((1,0,-1),(),newbar=0,n0=1,both=True); d['belt3']=lambda: load_pic((2,1,0),(-1,-2),bars=(1,),n0=2); d['belt5']=lambda: load_pic(tuple(range(0,23)),(-1,),bars=tuple(range(1,22)),n0=2)
    d['belt4']=lambda: path_pic()
    d['whole']=lambda: asm([],[(FR6+TP,Z)],180+38,20,W=1500,H=1150,hl=False,labels=[('Crank',(-178,0,88)),('Belt wheel',(-138,80+26,ZD+26)),('Gate, crank side',(-102,0,150)),('Belt drum',(-20,-82,ZD+4)),('Side plate, far side',(70,-95,40)),('Tape',(-15,-120,8)),('Long tie',(0,-100,-80)),('Deck',(40,-94,-30)),('Outer plate',(-147,-40,-32)),('Cam disc',(-122,-56,45)),('Gear 2',(-131,YD2+30,ZS+12)),('Side plate, crank side',(-95,-70,75))])
    return d
def mv_tie():
    import p_mover as mv; return mv.TIE
NOK='#b9bcc2'
def mark_pic(a,b):
    from p_drive import AX
    c=[(AX[a][k]+AX[b][k])/2 for k in(0,1)]; q={'C':['gear_crank'],'D1':['gear_D1'],'D2':['gear_D2'],'G':['geneva_driver']}
    return asm([],[(q[a]+q[b],Z)],180,0,W=520,H=520,hl=False,box=((-140,c[0]-13,c[1]-13),(-120,c[0]+13,c[1]+13)),margin=1.)
def turning(phi,turn):
    import kin; return kin.state(phi,turn)
def sol(n,i,G,steel=False):
    D=STEEL if steel else PARTS; g,F=D[n]['place'][i]; s=D[n]['solid'] if not steel else(M.sphere(D[n]['d']/2,24) if D[n]['len']==0 else M.cylinder(D[n]['len'],D[n]['d']/2,D[n]['d']/2,32)); return s.transform(comp(G[g],F))
def full():
    if not any(k.startswith('test_') for k in PARTS): mc.program_keys()
    for k in PARTS:
        if k not in ('bar',): st._S.clear(); break
def keys_pic():
    """the bar of rule 4 of the add-one program held with its keys up, keys pulled out"""
    full(); S=Scene(); FL=rotx(180); tag='B21'; lab=[]
    for n,p in PARTS.items():
        for g,F in p['place']:
            if g!=tag: continue
            o=0 if n=='bar' else 24. if n.startswith('test') else -24.; s=p['solid'].transform(F).translate((0,o,0)).transform(FL); S.add(s,col(n,0)); b=s.bounding_box(); lab.append((n,((b[0]+b[3])/2,b[1],(b[2]+b[5])/2)))
    v=S.view(-90-22,34,1500,760,margin=1.08); im=S.render(v,ss=2,lw=1.25)
    for n,q in lab:
        if n!='bar': y=1 if n.startswith('test') else -1; a=np.array([q[0],-24*y*.72,4.]); e=np.array([q[0],-9.5*y,4.]); arrow(im,S.project(v,a)[0],S.project(v,e)[0],w=8,head=22)
    return im,[(t,*map(float,S.project(v,q)[0])) for t,q in lab]
def chain_pic():
    """two outer links, one inner link, one bar"""
    G=turning(0.,dict(n=0,match=False,stop=0.)); S=Scene(); up=[i for i in range(NBAR) if G['B%d'%i][2,3]>ZD+10]; j=min((i for i in up if i%2==0),key=lambda i:abs(G['L%d'%i][1,3]+20)); ar=[]
    def put(n,g,off,c=None):
        for i,(q,F) in enumerate(PARTS[n]['place']):
            if q==g and (n=='bar' or F[0,3]<0): S.add(sol(n,i,G).translate(off),c or col(n,0))
    put('link_O','L%d'%(j-1),(-26,0,0)); put('link_O','L%d'%((j+1)%NBAR),(-26,0,0)); put('link_I','L%d'%j,(0,0,0)); put('bar','B%d'%j,(0,0,46)); y=G['L%d'%j][1,3]; z=ZD+RP
    v=S.view(180+38,24,1300,820,margin=1.05); im=S.render(v,ss=2,lw=1.25)
    for a,b in(((-94,y-10,z),(-106,y-10,z)),((-94,y+10,z),(-106,y+10,z)),((-70,y,z+36),(-70,y,z+14))): arrow(im,S.project(v,a)[0],S.project(v,b)[0],w=8,head=22)
    return im,[]
def belt_scene(S,G,keep,D=UP,skip=(),pale=True,frame_=FR6,belt=True):
    for p in sorted(set(pick(frame_))):
        if p[0] in skip or (p[0],p[1]) in skip: continue
        S.add(sol(p[0],p[1],G,p[2]).transform(D),col(p[0],p[2]),pale=pale)
def link_pic():
    G=turning(0.,dict(n=0,match=False,stop=0.)); S=Scene(); full(); belt_scene(S,G,0,skip=('side_plate_far','gate_far','guide_roller','rod_cap','eq_pinion_far'),frame_=FR4); up=sorted((i for i in range(NBAR) if G['B%d'%i][2,3]>ZD+10),key=lambda i:G['L%d'%i][1,3]); ar=[]
    j=min((i for i in up if i%2==0),key=lambda i:abs(G['L%d'%i][1,3]-20)); yj=G['L%d'%j][1,3]
    for i in range(NBAR):
        yy=G['L%d'%i][1,3]; zz=G['L%d'%i][2,3]
        if zz<ZD-5 and yy>-60: continue
        if zz>ZD+10 and yy>yj+25: continue
        for n in('link_I','link_O'):
            for k,(g,F) in enumerate(PARTS[n]['place']):
                if g!='L%d'%i or F[0,3]>0: continue
                new=abs(yy-yj)<25 and yy>yj-5; off=(0,0,0) if not new else(38,0,0) if n=='link_I' else(24,0,0); S.add(sol(n,k,G).translate(off),col(n,0),pale=not new)
                if new: ar.append((off,yy,zz))
    v=S.view(38,34,1300,900,box=np.array([(-100,-70,95),(10,75,190)]),margin=1.02); im=S.render(v,ss=2,lw=1.25)
    for o,y,z in ar: a=np.array([-85+o[0]*.86,y,z+(1. if o[0]>30 else 24.)]); b=np.array([-85+o[0]*.12,y,z+(1. if o[0]>30 else 24.)]); arrow(im,S.project(v,a)[0],S.project(v,b)[0],w=9,head=24)
    return im,[]
def bar_pic():
    full(); G=turning(0.,dict(n=0,match=False,stop=0.)); S=Scene(); belt_scene(S,G,0,frame_=FR6+TP); up=[i for i in range(NBAR) if G['B%d'%i][2,3]>ZD+10]; j=min(up,key=lambda i:abs(G['B%d'%i][1,3]+21)); y=G['B%d'%j][1,3]
    order=[(j+k)%NBAR for k in range(NBAR)]; s0=1 if G['B%d'%((j+1)%NBAR)][1,3]<y else -1; have=[(j+s0*k)%NBAR for k in range(1,9)]
    for n,p in PARTS.items():
        for k,(g,F) in enumerate(p['place']):
            if g[0]=='L' and g[1:].isdigit(): S.add(sol(n,k,G),col(n,0),pale=True)
            if g[0]=='B' and g[1:].isdigit():
                i=int(g[1:])
                if i==j: S.add(sol(n,k,G).translate((0,0,62)),col(n,0))
                elif i in have: S.add(sol(n,k,G),col(n,0),pale=True)
    v=S.view(180+36,30,1500,1150,box=np.array([(-160,-125,30),(76,130,250)]),margin=1.0); im=S.render(v,ss=2,lw=1.25); a=S.project(v,(-10,y,ZD+RP+52))[0]; b=S.project(v,(-10,y,ZD+RP+16))[0]
    for x in(-79,60): arrow(im,S.project(v,(x,y,ZD+RP+56))[0],S.project(v,(x,y,ZD+RP+14))[0],w=11,head=28)
    return im,[]
def add_clicks(S,G,balls,cut,dx=0.,dy=0.):
    """spring strips (cut open) and click balls"""
    for k in balls: S.add(sol('ball_3',k,G,True).translate((dx,dy,0)),STEELC)
    for n in('strip_1','strip_8'):
        for k in range(len(PARTS[n]['place'])):
            s=sol(n,k,G)^box3(-100,cut-6.4,-80,100,10,80)
            if not s.is_empty(): S.add(s.translate((dx,dy,0)),col(n,0))
def lever_pic():
    import kin; T_=[(v,None) for v in(0,0,0,0,-1,0,1,0,0,0,0,0,0,0,0,0)]; S=Scene(); G=turning(0.,dict(n=0,match=False,stop=0.,tape=T_))
    for i,x in((4,0.),(5,46.),(6,92.)):
        q=lambda s: s.translate((x,-(-10.-120+10+20*i)-0. if False else 0,0))
        y=mc.tape_y0()+10+20*i; seg=(PARTS['tape_segment']['solid'].transform(PARTS['tape_segment']['place'][0][1]))^box3(-60,y-10,-60,60,y+10,60); S.add(seg.translate((x,-y,0)),col('tape_segment',0)); S.add(sol('lever',2+i,G).translate((x,-y,0)),col('lever',0))
    v=S.view(-90,7,1100,560,margin=1.12); im=S.render(v,ss=2,lw=1.4); return im,[(t,*map(float,S.project(v,(LANE['T']+x,0,-34))[0])) for t,x in(('0',0),('_',46),('1',92))]
def turn_pic(phi,mt,i):
    """the reading station seen along the belt, everything in front of it left out"""
    full(); tn=dict(n=3,match=bool(mt),stop=3.9,S1=(0,0 if False else -1 if False else None),S2=(0,None),M=1 if mt else 0,bell=False)
    # rule 1 of the add-one program (B0 at n=0): S1=0, T=0/1 -> move right.   rule 3: S1=1, T=1 -> write 0, move left (bar B22, n=2)
    tn=dict(n=2,match=bool(mt),stop=3.9,S1=(1 if mt else -1,None),S2=(0,None),M=-1 if mt else 0,Mprev=0,bell=False,tape=[((1 if k==mc.HEAD0 else (0,1,-1)[k%3]),(-1 if (k==mc.HEAD0 and mt) else None)) for k in range(16)])
    if i==5: tn=dict(n=3,match=True,S1=(1,None),S2=(0,None),M=0,Mprev=0,tape=[(0,None)]*16)
    G=turning(phi,tn); S=Scene(); act='B22' if i!=5 else None; hd=mc.HEAD0
    if i==5: return turn_side()
    for n in('gate_power','gate_far','hook','slider','side_plate_far','side_plate_power'):
        s=sol(n,0,G); s=s^box3(-300,-2.,-300,300,300,300) if n.startswith('side') else s; S.add(s,col(n,0),pale=n.startswith('side'))
    for n in('lift_pin','hook_pivot','hook_guide_pin'): S.add(sol(n,0,G,True),STEELC)
    for k,(g,F) in enumerate(PARTS['lever']['place']):
        if g in('S1','S2','T%d'%hd): S.add(sol('lever',k,G),col('lever',0))
    S.add(sol('move_lever',0,G),col('move_lever',0))
    y=0.; tp=PARTS['tape_segment']['place'][0]; yy=G['tape'][1,3]; S.add((PARTS['tape_segment']['solid'].transform(comp(G['tape'],tp[1])))^box3(-60,3.2,-60,60,10.,60),col('tape_segment',0)); add_clicks(S,G,(0,1,2,3+hd),3.2)
    S.add(sol('deck',0,G)^box3(-100,3.2,-60,100,10.,60),col('deck',0),pale=True)
    for n,p in PARTS.items():
        for k,(g,F) in enumerate(p['place']):
            if g==act or (g=='L'+act[1:]): S.add(sol(n,k,G),col(n,0))
    v=S.view(-90,6,1200,760,box=np.array([(-116,-8,-36),(86,8,112)]),margin=1.0); im=S.render(v,ss=2,lw=1.25); P=lambda q: list(map(float,S.project(v,q)[0]))
    return im,[]
def turn_side(): 
    full(); G=turning(290.,dict(n=2,match=True,S1=(1,None),S2=(0,None),M=-1,tape=[((-1 if k==mc.HEAD0 else (0,1,-1)[k%3]),None) for k in range(16)])); S=Scene()
    for n,p in PARTS.items():
        for k,(g,F) in enumerate(p['place']):
            if n in('side_plate_power','outer_plate','gate_power','slider','hook','cam_disc','crank_tube','crank_arm','grip','grip_cap','tie_short','wedge','rod_cap','guide_roller','slider_roller','crank_roller','crank_spacer','crank_washer','cam_roller','hex_washer','sleeve_6.8','bushing_outer','catch','spacer_1.2','spacer_27.6','bridge','eq_pinion_power','equaliser_bar','sleeve_27.2','sleeve_36.0','bushing_plate','bushing_thin','gear_crank','prop','deck','bell_stand','bell_hammer'): continue
            S.add(sol(n,k,G),col(n,0),pale=n in('side_plate_far','tie_long'))
    v=S.view(180,4,1200,900,margin=1.04); return S.render(v,ss=2,lw=1.25),[]
def whole_pic():
    full(); G=turning(0.,dict(n=0,match=True,S1=(-1,None),S2=(0,None),tape=[({'0':-1,'_':0,'1':1}[c],None) for c in '________1101____'[:16]])); S=Scene()
    for D in(PARTS,STEEL):
        for n,p in D.items():
            for k in range(len(p['place'])): S.add(sol(n,k,G,D is STEEL),col(n,D is STEEL))
    v=S.view(180+38,24,2000,1750,margin=1.03); return S.render(v,ss=2,lw=1.3,ao=28),[]

# ---------------------------------------------------------------- empty turns and loading of the belt (steps 19, 23, 24)
ARC=lambda S,v,x,y,z,r,a0,a1,n=40: [tuple(S.project(v,(x,y+r*sin(radians(a)),z+r*cos(radians(a))))[0]) for a in np.linspace(a0,a1,n)]     # angle 0 = up, positive = to the left (+y); seen from the crank side clockwise = negative
def empty_pic(phi,what):
    """machine without belt and tape at crank angle phi, seen from the crank side"""
    G=turning(phi,dict(n=0,match=True,stop=0.,S1=(0,None),S2=(0,None),M=0,Mprev=0,bell=False)); S=Scene(); hot={'down':('gate_power','gate_far','slider','hook','eq_pinion_power','cam_disc'),'up':('gate_power','gate_far','slider','hook','eq_pinion_power','cam_disc'),'belt':('geneva_wheel','geneva_driver','belt_tube','sprocket_O:0','sprocket_O:2','sprocket_I:0','sprocket_I:2')}[what]
    for n_,i,st_ in sorted(set(pick(FR6))):
        if n_ in('catch',): pass
        S.add(sol(n_,i,G,st_),col(n_,st_),pale=not(n_ in hot or '%s:%d'%(n_,i) in hot or n_ in('crank_arm','grip','grip_cap','crank_tube')))
    v=S.view(180+38,16,1100,1000,box=np.array([(-205,-112,-95),(-60,150,165)]),margin=1.0); im=S.render(v,ss=2,lw=1.25); P=lambda *q: S.project(v,q)[0]
    a=-phi; arc_arrow(im,ARC(S,v,-200,0,ZC,62,a+38 if False else a+60,a+14),w=10,head=30)                                    # crank: clockwise
    zt=G['gate'][2,3]
    if what=='down': arrow(im,P(-104,0,196),P(-104,0,160),w=11,head=30)
    if what=='up': arrow(im,P(-104,0,150),P(-104,0,190),w=11,head=30)
    if what=='belt': arc_arrow(im,ARC(S,v,-146,YD,ZD,47,40,-52),w=10,head=30)
    return im,[]
def star_pic():
    """the M lever tipped by hand: fork, star, drums and tape gear, crank-side plate left out"""
    G=turning(262.,dict(n=0,match=True,stop=0.,S1=(0,None),S2=(0,None),M=1,Mprev=0,bell=False)); S=Scene(); hot=('move_lever','fork','recentre_arm','star','tape_gear','carrier_D1','carrier_D2','mid_lock')
    for n_,i,st_ in sorted(set(pick(FR6))):
        if n_ in NOFRONT or n_ in('drum_washer',) or n_=='deck' and False: continue
        s=sol(n_,i,G,st_); 
        if n_=='bridge': continue
        S.add(s,col(n_,st_),pale=n_ not in hot)
    v=S.view(180+34,20,1100,1000,box=np.array([(-80,-28,-80),(12,118,42)]),margin=1.0); im=S.render(v,ss=2,lw=1.25); P=lambda *q: S.project(v,q)[0]
    z=G['M'][2,3]; arrow(im,P(LANE['M']-24,0,40),P(LANE['M']+16,0,40),w=11,head=30)
    return im,[]
def chain_order(G):
    """link numbers in the order slot, next to the right, ... round the belt"""
    y=lambda i: G['L%d'%(i%NBAR)][1,3]; up=[i for i in range(NBAR) if G['L%d'%i][2,3]>ZD+10]; s=min(up,key=lambda i:abs(y(i)+21)); d=1 if y(s+1)<y(s) else -1; return [(s+d*k)%NBAR for k in range(NBAR)]
NOFRONT=('side_plate_power','gate_power','slider','hook','hook_roller','cam_roller','cam_disc','gear_crank','gear_D1','gear_D2','geneva_driver','geneva_wheel','outer_plate','crank_arm','grip','grip_cap','crank_tube','hex_washer','catch','eq_pinion_power','crank_spacer','crank_roller','crank_washer','slider_roller','rod_cap','spacer_27.6','spacer_1.2','sleeve_27.2','sleeve_36.0','sleeve_6.8','bushing_outer','collar_8','geneva_axle','geneva_pin','lift_pin','hook_pivot','hook_guide_pin','cam_roller_axle','crank_core','grip_rod','crank_pin','tie_short','wedge','guide_rod_upper','guide_rod_lower','bell_stand','bell_hammer','chime','ball_5','bell_weight','bell_pivot')
def load_pic(have,new,bars=(),newbar=None,n0=1,both=False,pullx=40.,box=((-72,-86,112),(78,52,196)),az=180+24,el=34,W=1200,H=1000,keysof=None):
    """the loading slot, crank-side plate left out. have/new = positions in the chain (0 = slot, +1 = one to the right, -1 = one to the left)"""
    full(); G=turning(0.,dict(n=n0,match=False,stop=0.)); S=Scene(); o=chain_order(G); ar=[]
    for n_,i,st_ in sorted(set(pick(FR6))):
        if n_ in NOFRONT and not(n_=='wedge' and False): continue
        if n_ in('guide_roller','rod_cap') and i<2: continue
        S.add(sol(n_,i,G,st_),col(n_,st_),pale=True)
    for q in list(have)+list(new):
        i=o[q%NBAR]
        for n_ in('link_I','link_O'):
            for k,(g,F) in enumerate(PARTS[n_]['place']):
                if g!='L%d'%i or (F[0,3]<0 and not both): continue
                sg=1 if F[0,3]>0 else -1; off=0. if q in have else -sg*(pullx if n_=='link_I' else pullx*.62); S.add(sol(n_,k,G).translate((off,0,0)),col(n_,0),pale=q in have)
                if q in new: ar.append((sg,off,G['L%d'%i][1,3],G['L%d'%i][2,3],n_))
    for q in list(bars)+([newbar] if newbar is not None else []):
        i=o[q%NBAR]
        for n_,p in PARTS.items():
            for k,(g,F) in enumerate(p['place']):
                if g=='B%d'%i: S.add(sol(n_,k,G).translate((0,0,58 if q==newbar else 0)),col(n_,0),pale=q!=newbar)
    v=S.view(az,el,W,H,box=np.array(box),margin=1.0); im=S.render(v,ss=2,lw=1.25); P=lambda *q: S.project(v,q)[0]
    for sg,off,y,z,n_ in ar: x=sg*85; zz=z+(0. if n_=='link_I' else 27.); arrow(im,P(x+off*.85,y,zz),P(x+off*.1,y,zz),w=9,head=26)
    if newbar is not None:
        y=G['B%d'%o[newbar%NBAR]][1,3]
        for x in(-66,66): arrow(im,P(x,y,ZD+RP+52),P(x,y,ZD+RP+13),w=11,head=30)
    ys=G['L%d'%o[0]][1,3]; return im,[('slot',*map(float,P(80,ys,ZD+RP+14)))]
def path_pic(n=15):
    """side view from the crank side without plate and gears: the chain on its way round to the long drum"""
    full(); G=turning(0.,dict(n=2,match=False,stop=0.)); S=Scene(); o=chain_order(G)
    for n_,i,st_ in sorted(set(pick(FR6))):
        if n_ in NOFRONT or n_ in('deck','bridge','fork','recentre_arm','move_lever','lever','strip_1','tape_gear','star','carrier_D1','carrier_D2','mid_lock','recentre_disc','drum_tube','sleeve_20.2','sleeve_12.2','equaliser_bar','bushing_plate','guide_roller') and True: continue
        if st_ and n_ not in('belt_core','idler_core'): continue
        S.add(sol(n_,i,G,st_),col(n_,st_),pale=True)
    for q in range(-2,n):
        i=o[q%NBAR]
        for n_,p in PARTS.items():
            for k,(g,F) in enumerate(p['place']):
                if g=='L%d'%i or (g=='B%d'%i and 0<q<n-1): S.add(sol(n_,k,G),col(n_,0))
    v=S.view(180,3,1500,900,box=np.array([(-90,-150,40),(90,150,205)]),margin=1.0); im=S.render(v,ss=2,lw=1.25); P=lambda *q: S.project(v,q)[0]
    arrow(im,P(-90,-34,ZD+8),P(-90,-72,ZD+8),w=12,head=34); arrow(im,P(-90,-24,ZD-9),P(-90,14,ZD-9),w=12,head=34); arc_arrow(im,ARC(S,v,-95,YD,ZD,46,150,28),w=12,head=34)
    ys=G['L%d'%o[0]][1,3]; f=G['L%d'%o[n-1]]; return im,[('Loading slot',*map(float,P(-90,ys,203))),('Long drum',*map(float,P(-90,YD,ZD))),('Front end',*map(float,P(-90,f[1,3],f[2,3])))]
def run(a):
    n,out=a
    if not PARTS: mc.build(keys=False); AXIS.update(axes())
    im,lab=pictures()[n](); im.save('%s/%s.png'%(out,n)); json.dump(dict(size=im.size,labels=lab),open('%s/%s.json'%(out,n),'w')); return n
if __name__=='__main__':
    from multiprocessing import Pool
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); w=sys.argv[2].split(',') if len(sys.argv)>2 else list(pictures())
    with Pool(int(os.environ.get('NP','4'))) as p:
        for n in p.imap_unordered(run,[(x,out) for x in w],chunksize=1): print(n,end=' ',flush=True)
