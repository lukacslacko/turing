"""Assembly order. Every step is a list of moves; a move = (pieces, start offset). Pieces: 'name' = all placements, 'name:0,2' = some, '#name' = steel.
Used for the path check (steps.py check), the pictures and the guide."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from params import *; from solid import *; from reg import PARTS,STEEL
import machine as mc, kin
X=(170,0,0); XM=(-90,0,0)
WI='wedge:8,10,12,14,16'; WO='wedge:9,11,13,15,17'
STEPS=[
 ('posts',   [(['tie_short'],(-70,0,0))]+[([w],(0,0,40) if k in(8,12,16) else (0,-40,0)) for k,w in((k,'wedge:%d'%k) for k in(8,10,12,14,16))]),
 ('d2',      [(['drum_tube:1','bushing_plate:1','sleeve_20.2:1','carrier_D2','#star_drive_pin:1','mid_lock:1','sleeve_12.2','collar_8:1','#drum_core:1'],X)]),
 ('d1star',  [(['drum_tube:0','bushing_plate:0','recentre_disc','sleeve_20.2:0','mid_lock:0','carrier_D1','#star_drive_pin:0','collar_8:0','#drum_core:0','star','#star_rod'],X)]),
 ('drums',   [(['belt_tube','#belt_core','bushing_thin','sprocket_O:0,2','sprocket_I:0,2','sleeve_55.6:0,2','spring_washer:0,2','drum_washer:0'],X),(['idler_tube','#idler_core','sprocket_O:1,3','sprocket_I:1,3','sleeve_55.6:1,3','spring_washer:1,3','drum_washer:1,2'],X)]),
 ('equal',   [(['equaliser_bar','bushing_plate:2'],X)]),
 ('ties',    [(['tie_long'],X)]),
 ('deck',    [(['deck','tape_gear','strip_1:0,1','lever:0,1','#state_pivot','#ball_3:0,1'],X)]),
 ('bridge',  [(['bridge'],(120,0,0))]),
 # the short spring strip slides in over the two bumps of its cell and drops behind them. They are .55 high, exactly the room above the strip: a light click
 ('rocker',  [(['strip_1:2'],[(0,-70,0),(0,0,.55)]),(['#ball_3:2'],(0,0,60)),(['move_lever'],(0,0,70)),(['fork'],(0,0,70)),(['recentre_arm'],[(0,0,90),(7,0,0)]),(['#move_pivot'],(0,120,0)),(['#move_tie'],(0,110,0))]),
 ('bell',    [(['bell_stand','bell_hammer','#chime','#bell_pivot','#bell_weight','#ball_5'],(0,0,70))]),
 ('far',     [(['bushing_plate:3'],X),(['side_plate_far'],X)]+[(['wedge:%d'%k],(0,0,40) if k<4 or k>=18 else (0,-40,0) if k<6 else (0,40,0)) for k in(0,1,2,3,4,5,6,7,18,19,20,21,22,23)]),
 ('rods',    [(['#guide_rod_upper'],(-240,0,0)),(['#guide_rod_lower'],(-240,0,0))]),
 ('gates',   [(['guide_roller:0,1'],XM),(['guide_roller:2,3'],(90,0,0)),(['gate_power','#lift_pin','#hook_pivot','eq_pinion_power'],XM),(['gate_far','eq_pinion_far','#gate_weight_5','#gate_weight_4'],(90,0,0)),(['rod_cap:0'],XM),(['rod_cap:2,3'],(60,0,0))]),
 ('slider',  [(['#crank_core'],XM),(['crank_spacer'],(-120,0,0)),(['crank_roller','slider_roller'],(-120,0,0)),(['slider','hook','#hook_guide_pin','hook_roller','#cam_roller_axle','cam_roller'],(-120,0,0)),(['rod_cap:1','crank_washer'],(-120,0,0))]),
 ('gears',   [(['geneva_axle' if False else '#geneva_axle'],XM),(['spacer_27.6'],XM),(['sleeve_27.2','sleeve_36.0'],XM),(['cam_disc','crank_tube','hex_washer','gear_crank'],(-120,0,0)),(['gear_D1','gear_D2'],XM),(['geneva_driver','#geneva_pin','geneva_wheel'],XM),(['collar_8:2','spacer_1.2','sleeve_6.8'],XM)]),
 ('outer',   [(['catch'],XM),(['bushing_outer'],XM),(['outer_plate'],XM)]+[([w],(0,0,40) if k in(9,13,17) else (0,-40,0)) for k,w in((k,'wedge:%d'%k) for k in(9,11,13,15,17))]),
 ('crank',   [(['crank_arm','grip','#grip_rod','grip_cap'],XM),(['#crank_pin'],(0,60,0))]),
]
def pick(sel):
    """[(name, index, steel?)]"""
    out=[]
    for s in sel:
        st=s[0]=='#'; n,_,i=s.lstrip('#').partition(':'); D=STEEL if st else PARTS; k=[int(v) for v in i.split(',')] if i else range(len(D[n]['place'])); out+=[(n,j,st) for j in k]
    return out
_S={}
def solid_of(n,i,st):
    if (n,i,st) not in _S:
        D=STEEL if st else PARTS; g,F=D[n]['place'][i]
        s=(M.sphere(D[n]['d']/2,24) if D[n]['len']==0 else M.cylinder(D[n]['len'],D[n]['d']/2,D[n]['d']/2,32)) if st else D[n]['solid']
        _S[n,i,st]=s.transform(F)
    return _S[n,i,st]
def wedge_list(): return [(i,[round(float(v)) for v in F[:,3]]) for i,(g,F) in enumerate(PARTS['wedge']['place'])]
def check(which=None,step=5.):
    done=[]; bad=0
    for name,moves in STEPS:
        for sel,off in moves:
            pcs=pick(sel); offs=off if isinstance(off,list) else [off]
            if which is None or name in which:
                hits={}; end=np.zeros(3)
                for o in reversed(offs):                                       # last leg first: from the end position backwards
                    o=np.array(o,float); L=np.linalg.norm(o); 
                    for t in np.arange(0.,L+.01,step):
                        d=end+o*t/L
                        for p in pcs:
                            s=solid_of(*p).translate(tuple(d)); b=s.bounding_box()
                            for q in done:
                                c=solid_of(*q).bounding_box()
                                if b[0]>c[3] or c[0]>b[3] or b[1]>c[4] or c[1]>b[4] or b[2]>c[5] or c[2]>b[5]: continue
                                v=(s^solid_of(*q)).volume()
                                if v>.05: h=hits.setdefault((p[0],q[0]),[0,None,0]); h[2]+=1; (h.__setitem__(0,round(v,2)),h.__setitem__(1,[round(float(x)) for x in d])) if v>h[0] else None
                    end=end+o
                hits={k:h for k,h in hits.items() if not (h[1]==[0,0,0] and h[0]<4) and h[0]>2.5}
                if hits: bad+=1; print(name,sel[:3],'->',*['%s hits %s: %.1f mm3 at offset %s (%d spots)'%(k[0],k[1],h[0],h[1],h[2]) for k,h in sorted(hits.items(),key=lambda x:-x[1][0])[:8]],sep='\n      ')
            done+=pcs
    print('moves with contact:',bad)
def belt_check():
    """a bar with its keys comes in through the chute from above; an inner link is pushed out through two outer links"""
    G=kin.state(0.,dict(n=0,match=False,stop=0.)); up=[i for i in range(NBAR) if G['B%d'%i][2,3]>ZD+10]; i=min(up,key=lambda i:abs(G['B%d'%i][1,3]+19.8)); print('bar at the chute: B%d at y %.1f'%(i,G['B%d'%i][1,3]))
    W=[(n,g,p['solid'].transform(comp(G[g],F))) for n,p in PARTS.items() for g,F in p['place']]; mv=[w for w in W if w[1]=='B%d'%i]; rest=[w for w in W if w[1] not in('B%d'%i,)]; hits={}
    for t in np.arange(0,75,3.):
        for a in mv:
            s=a[2].translate((0,0,t)); b=s.bounding_box()
            for q in rest:
                c=q[2].bounding_box()
                if b[0]>c[3] or c[0]>b[3] or b[1]>c[4] or c[1]>b[4] or b[2]>c[5] or c[2]>b[5]: continue
                v=(s^q[2]).volume()
                if v>.3: hits[(a[0],q[0],q[1])]=max(hits.get((a[0],q[0],q[1]),0),round(v,1))
    print('bar from above, contacts:',hits)
    hits={}; j=min((i for i in up if i%2==0),key=lambda i:abs(G['L%d'%i][1,3]+30)); mv=[w for w in W if w[1]=='L%d'%j]; rest=[w for w in W if w[1] not in('L%d'%j,'B%d'%j,'B%d'%(j-1),'B%d'%(j+1))]
    for t in np.arange(0,16,1.):
        for a in mv:
            sgn=1 if a[2].bounding_box()[0]<0 else -1; s=a[2].translate((sgn*t,0,0)); b=s.bounding_box()
            for q in rest:
                c=q[2].bounding_box()
                if b[0]>c[3] or c[0]>b[3] or b[1]>c[4] or c[1]>b[4] or b[2]>c[5] or c[2]>b[5]: continue
                v=(s^q[2]).volume()
                if v>.3: hits[(a[0],q[0],q[1],sgn)]=max(hits.get((a[0],q[0],q[1],sgn),0),round(v,1))
    print('inner link L%d pushed outwards, contacts:'%j,hits)
if __name__=='__main__':
    mc.build(keys=len(sys.argv)>1 and sys.argv[1]=='belt')
    if sys.argv[1]=='belt': belt_check(); sys.exit()
    if len(sys.argv)>2 and sys.argv[1]=='list': print(wedge_list())
    else: check(sys.argv[2].split(',') if len(sys.argv)>2 else None)
