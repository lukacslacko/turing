"""Frame: side plates, outer plate, ties, posts, wedges. Sketches (y,z) seen from +x."""
from params import *; from reg import *; import belt, p_gate, p_drive as dr
from p_drive import AX,JR
YL=-21.2                                                       # loading chute (a bar rests here in the top run)
TIES=((-35.,109.),(35.,109.)); FEET=((-100.,-86.),(105.,-86.))  # tenon centres
POSTS=dict(A=(-103.,20.),B=(-75.,-86.),C=(75.5,9.5),D=(74.,-86.),E=(108.,22.))
TW,TT_=10.,10.; BW,BT=16.,14.                                    # tenon width/height, body width/height
DT_Y=dict(P=(-91.,-69.),F=(-91.,-69.,58.,98.)); DT_W=14.; DT_Z=(-35.,-28.)
STAD=34.6
def mort(y,z,play=.2): return rect(y-TW/2-play,z-TT_/2-play,y+TW/2+play,z+TT_/2+play)
def ear(g,r=.8): return U(g,*[circ(r,x,y,16) for x in g.bounds[0::2] for y in g.bounds[1::2]])       # relieved corners so square tenons seat
def outline():
    st=U(circ(STAD,-YD,ZD,160),circ(STAD,YD,ZD,160),rect(-YD,ZD-STAD,YD,ZD+STAD))
    low=poly((-114,ZBASE),(126,ZBASE),(126,30),(YD+STAD,ZD-10),(-YD-STAD,ZD-10),(-114,30))
    g=U(st,low); g=g.difference(U(rnd(rect(-58,ZBASE-9,-30.5,ZBASE+9),6) if False else None,rnd_out(poly((-60,ZBASE-9),(58,ZBASE-9),(50,ZBASE+8),(-52,ZBASE+8)),3)))
    return rnd_in(rnd_out(g,4),6)
def windows(side):
    w=[rect(-90,-14,-32,66),rect(-92,-68,-60,-46),rect(55,-72,93,-54),rect(-25,97,-9,125),rect(9,97,25,125),rect(47,20,94,44) if side=='P' else rect(14,-14,96,66)]
    return U(*[rnd_out(x,6) for x in w])
def groove2():
    g=mov(belt.groove(.3),0,ZD); return g
def flare(s,extra=0.):
    """lead-in where pins and studs cross between the rail and the gate channel. s = side"""
    y=WINDOW+1.9; return poly((s*(WINDOW-.5),ZH-GROOVE/2-1.1),(s*y,ZH-GROOVE/2),(s*y,ZH+GROOVE/2),(s*(WINDOW-.5),ZH+GROOVE/2+1.1))
def groove_layer():
    """the plate at half groove depth (used by the belt physics)"""
    return outline().intersection(rect(-200,ZH-12,200,200)).difference(U(groove2(),window_cut(),flare(-1),flare(1),chute()))
CHW=7.6                                                          # half width: the links of the slack top run can stand 1-2 mm off
def chute():
    """loading chute in the outer wall of the top run"""
    return U(rect(YL-CHW,ZD+RP-2,YL+CHW,ZD+STAD+2),poly((YL-CHW,ZD+STAD-4),(YL-CHW-3,ZD+STAD+1),(YL+CHW+3,ZD+STAD+1),(YL+CHW,ZD+STAD-4)))
def window_cut(): return rect(-WINDOW-.15,ZH-DIP-8.4,WINDOW+.15,ZH+8.6)
def side_plate(side):
    """side 'P' (power, inner face = +x) or 'F' (far). Built with the inner face up; the far plate is mirrored by the caller"""
    g=outline().difference(windows(side))
    keep=[circ(JR+7,*AX[n]) for n in(('D1','D2','EQ','DR') if side=='P' else('EQ',))]+[circ(12,*AX[n]) for n in(('D1','D2','ID','DR','ST')+(('G','C') if side=='P' else ()))]
    keep+= [rect(y-11,z-11,y+11,z+11) for y,z in TIES+FEET+(tuple(POSTS.values()) if side=='P' else ())]
    keep+= [rect(y-DT_W/2-6,DT_Z[0]-6,y+DT_W/2+6,DT_Z[1]+6) for y in DT_Y[side]]
    g=U(g,U(*keep).intersection(outline())); g=g.difference(window_cut())
    thr=[ear(mort(*p)) for p in TIES+FEET+(tuple(POSTS.values()) if side=='P' else ())]
    thr+= [ear(rect(y-DT_W/2-.2,DT_Z[0]-.15,y+DT_W/2+.2,DT_Z[1]+.2)) for y in DT_Y[side]]
    thr+= [circ(JR,*AX[n],96) for n in(('D1','D2','EQ','DR') if side=='P' else('EQ',))]
    thr+= [mov(ribhole(ROD_S),0,z) for z in GUZ]
    m=ext(g.difference(U(*thr)),SP_T,foot=.4)
    if side=='P': m=sub(m,ext(p_gate.zslot(),SP_T,-1.))                              # slot of the hook's pin, closed by a 1 mm skin on the inside
    # groove with a softened mouth
    gr=groove2(); m=sub(m,ext(gr,GR_D+1,SP_T-GR_D),ext(gr.buffer(.3),.41,SP_T-.4))
    # window edges: lead-ins where pins and studs cross from the rail into the gate channel
    for s in(-1,1):
        m=sub(m,ext(flare(s),GR_D+1,SP_T-GR_D))
    # loading chute in the outer wall of the top run
    m=sub(m,ext(chute(),GR_D+1.1,SP_T-GR_D-.1))
    # blind rod holes from the inner face
    def blind(p,d,depth,push=False): return add(ext(mov(ribhole(d) if push else circ(d/2+FIT_RUN/2),*p),depth+1,SP_T-depth),cone(d/2+.15,d/2+1.2,1.05,*p,z=SP_T-1.04))     # with a wide mouth, so that all rods find their holes
    m=sub(m,blind(AX['ST'],ROD_S,7.,True),blind(AX['ID'],ROD_M,7.))
    if side=='F': m=sub(m,blind(AX['D1'],ROD_M,7.),blind(AX['D2'],ROD_M,7.),blind(AX['DR'],ROD_M,7.))
    else:
        m=sub(m,ext(circ(ROD_M/2+FIT_RUN/2,*AX['C']),8.,-1.),ext(mov(ribhole(ROD_S),*AX['G']),8.,-1.))     # from the outer face
        m=sub(m,ear3(BRIDGE))
    return m
BRIDGE=(88.,-2.5)                                               # bridge tenon centre (y,z), a bit below the pivot so that a thick wall stays next to post C
def ear3(c): return ext(ear(rect(c[0]-4.15,c[1]-4.15,c[0]+4.15,c[1]+4.15)),SP_T+2,-1)
def tie(length,plate_a=SP_T,plate_b=SP_T):
    """bar with a wedged tenon at both ends, print lying: x along the bar, z up. body starts at x=0"""
    prof=rect(0,-BW/2,length,BW/2); m=ext(prof,BT,foot=.4,head=.4)
    for x0,s,t in((0.,-1,plate_a),(length,1,plate_b)):
        te=rect(0,-TW/2,t+11.5,TW/2); te=te.difference(U(rect(t+10.2,-TW/2-1,t+13,-TW/2+1.2),rect(t+10.2,TW/2-1.2,t+13,TW/2+1)))
        te=te.difference(rect(t-1.2,-WT/2-.15,t+6.8,WT/2+.15))
        q=ext(te,TT_,foot=.4,head=.4); q=q.transform(frame((s,0,0),(0,1,0),(0,0,1))) if s>0 else q.transform(frame((-1,0,0),(0,-1,0),(0,0,1)))
        m=add(m,q.translate((x0-s*.01,0,0)))
    if plate_a!=plate_b: m=sub(m,cyl(2.2,1.,length-7,0,BT-.6))            # dot: this end belongs into the thicker plate
    return m
WT=4.2; WL=25.
def wedge():
    """taper 1:12, self-locking. lies flat"""
    return ext(rnd_out(poly((0,0),(WL,0),(WL,7.4),(0,7.4-WL/12.)),.5),WT,foot=.2,head=.2)
PROP=63.6
def prop(): return sub(cyl(13.,PROP,n=6),cyl(8.,PROP+2,z=-1))     # two of these carry the top of the power plate while it lies on its five posts
def strut(a,b,w=14.): return LineString([a,b]).buffer(w/2,cap_style=1)
def outer_profile():
    P_=POSTS; C,D1,D2,G=AX['C'],AX['D1'],AX['D2'],AX['G']
    e=[(P_['A'],C),(P_['B'],C),(P_['A'],P_['B']),(C,D1),(C,P_['C']),(D1,P_['D']),(D1,P_['B']),(P_['C'],D2),(P_['C'],G),(G,P_['E']),(P_['E'],D2),(D2,P_['D']),(P_['C'],P_['D']),(C,G)]
    g=U(*[strut(a,b) for a,b in e],*[circ(17,*q) for q in(C,D1,D2)],circ(10,*G),*[circ(12.5,*q) for q in P_.values()])
    feet=[rnd_out(rect(y-19,ZBASE,y+19,ZBASE+14),2) for y in(P_['B'][0],P_['D'][0])]; g=U(g,*feet); g=g.intersection(rect(-200,ZBASE,200,200)); g=rnd_in(g,5)
    h=[ear(mort(*q)) for q in P_.values()]+[circ(JR,*q,96) for q in(C,D1,D2)]
    return g.difference(U(*h))
def outer_plate():
    """printed outer face down, inner face up (+x)"""
    m=ext(outer_profile(),XO[1]-XO[0],foot=.4,head=.4); return sub(m,ext(mov(ribhole(ROD_S),*AX['G']),8,XO[1]-XO[0]-6.))
if __name__=='__main__':
    D=preview_dir()
    for n,s in dict(plateP=side_plate('P'),plateF=side_plate('F'),outer=outer_plate(),tie=tie(XFI-XPI),post=tie(XPO-XO[1],SP_T,XO[1]-XO[0]),wedge=wedge()).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'cm3',round(s.volume()/1000,1),[round(x,1) for x in b]); save_stl(s,D+n+'.stl')
