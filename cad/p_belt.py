"""Belt parts: bars, links, sprockets, keys. Machine frame of a bar: hinge line z=0, reading line y=0."""
from reg import *; from cell import *; import belt
LANE_TAG=dict(S1=('S1',34.),S2=('S2',3.6),T=('T',-25.6),M=('M',-38.8),B=('B',-60.6))           # letters next to the grooves, x of their middle
STUD_R=SP_IN+GR_D-.4                                  # stud reach from the bar shoulder
def bar_machine():
    """body 15 wide, studs 10 wide, both flush with the top face so it prints flat without support"""
    a,b=XBAR; zt=STUD_T/2; zb=-UNDER
    body=ext(rnd_out(rect(a,-BAR_Y/2,b,BAR_Y/2),1.),BAR_T,foot=.4,head=.4).translate((0,0,zb))
    c=.8; g=poly((-BAR_W/2+c,-zt),(BAR_W/2-c,-zt),(BAR_W/2,-zt+c),(BAR_W/2,zt-c),(BAR_W/2-c,zt),(-BAR_W/2+c,zt),(-BAR_W/2,zt-c),(-BAR_W/2,-zt+c))
    stud=exx(g,a-STUD_R,b+STUD_R)
    # inside the link plates the stud has the full height of the bar: the link then keeps the bar from tilting (a thin stud can tilt 10 deg and wedge)
    neck=exx(rnd_out(rect(-BAR_W/2,zb,BAR_W/2,zt),.8),a-SP_IN+.4,b+SP_IN-.4)
    m=add(body,stud,neck)
    for x in LANE.values(): m=sub(m,exy(mov(groove_dt(),x,zb),-BAR_Y,BAR_Y))
    for x in LANE.values():                                                                     # small lead-in at both groove mouths
        for s in(-1,1): m=sub(m,hull(exy(mov(groove_dt().buffer(.5,join_style=2),x,zb),s*(BAR_Y/2-.05)-.01,s*(BAR_Y/2-.05)+.01),exy(mov(groove_dt(),x,zb),s*(BAR_Y/2-.9)-.01,s*(BAR_Y/2-.9)+.01)))
    for x in LANE.values():                                                                     # dimples in the groove ceiling for the locking bumps
        for s in(-1,1): m=sub(m,exx(poly((s*BUMP_Y-1.25,zb+DT_DEPTH-.01),(s*BUMP_Y-.55,zb+DT_DEPTH+BUMP+.2),(s*BUMP_Y+.55,zb+DT_DEPTH+BUMP+.2),(s*BUMP_Y+1.25,zb+DT_DEPTH-.01)),x-DT_ROOT/2+.5,x+DT_ROOT/2-.5))
    for t,x in LANE_TAG.values(): m=sub(m,ext(mir(text2d(t,5.2),'y'),1.,0).translate((x,0,zb-.4)))      # .6 deep in the underside, readable from above when the bar is on the top run (or held with the keys up)
    # index mark: a shallow notch on the top edge of the WRITE side (y<0)
    return sub(m,cyl(2.2,1.2,-2,-BAR_Y/2,zt-1.2+.01))
F_BAR=frame((1,0,0),(0,-1,0),(0,0,-1),(0,0,STUD_T/2))                                            # print -> machine: flipped onto its top face
def bar(): return bar_machine().transform(inv(F_BAR))
PINL=SP_IN+GR_D-.5-IPL[1]
def link_I():
    t=IPL[1]-IPL[0]; m=ext(belt.link('I'),t,foot=.2)
    for u in(-P/2,P/2): m=add(m,cyl(PIN/2,PINL-.5,u,0,t-.01),cone(PIN/2,PIN/2-.5,.5,u,0,t+PINL-.52),cone(PIN/2+.45,PIN/2,.45,u,0,t-.01))
    return m
def link_O():
    t=OPL[1]-OPL[0]; m=ext(belt.link('O'),t,foot=.2)
    for u in(-P/2,P/2): m=sub(m,cone(belt.HOLE/2+.6,belt.HOLE/2-.01,.6,u,0,-.01),cone(belt.HOLE/2-.01,belt.HOLE/2+.4,.4,u,0,t-.39))
    return m
TESTS={'0':(-1,),'_':(0,),'1':(1,),'0_':(-1,0),'_1':(0,1),'01':(-1,1)}
WRITES={'0':-1,'_':0,'1':1}
def glyph(c,h=6.4,w=1.2):
    """symbol outline, centred, readable with x to the right"""
    if c=='0': return af.scale(ring(h/2,h/2-w),.72,1,origin=(0,0))
    if c=='1': return U(rect(-w/2,-h/2,w/2,h/2),poly((-w/2,h/2),(-w/2-1.7,h/2-1.7),(-w/2-1.7,h/2-1.7-w*1.3),(-w/2+.1,h/2-w*1.3)))
    return U(rect(-2.4,-h/2,2.4,-h/2+w),rect(-2.4,-h/2,-2.4+w,-h/2+2.6),rect(2.4-w,-h/2,2.4,-h/2+2.6))        # blank = open box
def label(t,mirror):
    n=len(t); g=rot(U(*[mov(glyph(c),(i-(n-1)/2)*6.6,0) for i,c in enumerate(t)]),180); return mir(g,'x') if mirror else g          # upright when the keys stand up (bar on the top run or in the hand)
def tongue3(z0,z1,zb):
    """tongue from print height z0 to z1 with its locking bump centred at zb"""
    m=ext(tongue(),z1-z0,z0,head=.4); b=DT_ROOT/2-.12; x0,x1=b-3.1,b-1.7; y0=DT_DEPTH-.6; y1=DT_DEPTH+.25
    w0,w1=.3+BUMP,.3; return add(m,hull(box3(x0,y0,zb-w0,x1,y1,zb+w0),box3(x0+.1,y0,zb-w1,x1-.1,y1+BUMP,zb+w1)))
LIPZ=3.0
def test_key3(allow,text=''):
    """REV F test key. print: outer face (y=TEST_Y[1]) down, print z = TEST_Y[1]-y. sketch x = machine x, sketch y = height below the bar"""
    Y1=TEST_Y[1]; pt=Y1-TEST_Y[0]; zk=-KEY_T; zt=zk+BLOCK_H; a,b=STRIP; pz=lambda y:Y1-y; lip=Y1-BAR_Y/2; hg=pz(KEY_GAP+.1)          # lip touches the side of the bar
    plate=U(rect(-9.,zt+COLGAP,9.,0),rect(-b,-4.,b,0)); block=U(rect(-BLOCK_X,zk,BLOCK_X,zt),rect(-b,zk,b,zk+3.))
    m=add(ext(rnd_out(plate,.4),pt,foot=.4),ext(rect(-9.,-4.,9.,.01),hg),ext(rnd_out(block,.4),pt,foot=.4),
          *[ext(rect(s*a,zk+1.5,s*b,-2.),STRIP_T,foot=.2) for s in(-1,1)],
          ext(rnd_out(rect(-7.5,-1.,7.5,LIPZ),.6),lip,foot=.4),tongue3(lip-.01,hg,pz(BUMP_Y)))
    t=tan(radians(BEV)); y0,y1=TOOTH_Y,NOSE_Y+1.3
    for p in bad_of(allow):
        w=exx(poly((zk,pz(TEST_Y[0])-.01),(zk,pz(y0)),(zk+TOOTH_T,pz(y0)),(zk+TOOTH_T+(y1-y0)*t,pz(y1)),(zk+TOOTH_T+(y1-y0)*t,pz(TEST_Y[0])-.01)),p*TX-TOOTH_W/2,p*TX+TOOTH_W/2)
        h,(cy,cx)=TOOTH_W/2,TIP; plan=mov(poly((-h,pz(TEST_Y[0])-.02),(-h,pz(y0+cy)),(-h+cx,pz(y0)+.01),(h-cx,pz(y0)+.01),(h,pz(y0+cy)),(h,pz(TEST_Y[0])-.02)),p*TX,0)          # pointed end
        m=add(m,cap(cap(w,ext(rnd_out(rect(p*TX-TOOTH_W/2,zk,p*TX+TOOTH_W/2,0),.5),20,-1)),exy(plan,zk-1.,zt+3.)))
    if text: m=sub(m,ext(mov(label(text,True),0,-15.),.6,-.0001))
    return m
def write_key3(g,text=''):
    """write and bell keys. print: outer face (y=-8.5) down, print z = y+8.5, sketch mirrored in x"""
    g=mir(g,'x'); body=g.intersection(rect(-60,-80,60,0)); h=BAR_Y/2+LIP-KEY_GAP
    m=add(ext(body,h,foot=.4,head=.4),ext(rnd_out(rect(-7.5,-1.,7.5,LIPZ),.6),LIP,foot=.4),ext(rect(-6.,-1.2,6.,.05),h),tongue3(LIP-.01,h,BAR_Y/2+LIP-BUMP_Y))
    if text: t=WRITES[text]; m=sub(m,ext(mov(af.scale(label(text,True),.8,.8,origin=(0,0)) if t==0 else label(text,True),t*3. if t else -9.6,-9. if t else -6.6),.6,-.0001))
    return m
def all_keys():
    d={'test_'+k:test_key3(v,k) for k,v in TESTS.items()}; d.update({'write_'+k:write_key3(write_key(v),k) for k,v in WRITES.items()}); d['bell_key']=write_key3(bell_key()); return d
if __name__=='__main__':
    D=preview_dir()
    for n,s in dict(bar=bar(),linkI=link_I(),linkO=link_O(),**all_keys()).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'cm3',round(s.volume()/1000,2),'g',round(s.volume()*1.24e-3,1),[round(x,1) for x in b]); save_stl(s,D+n+'.stl')
