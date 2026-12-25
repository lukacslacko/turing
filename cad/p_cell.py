"""Symbol cells: lever, spring strip, tape segment. Machine frame, lane axis x=0, z=0 pivot."""
from reg import *; from cell import *
ZB=-(R2+BR)                       # underside of the ball when seated and spring at its preload
FLOOR=0.6                         # floor of the ball cup
CUP=1.2                           # cup depth below the strip's top face
TT=TONGUE_T; TS=3.0               # tongue and frame thickness
ZS_TOP=ZB+PRELOAD+CUP             # top face of the relaxed strip
ZLED=ZS_TOP-TS                    # ledge carrying the frame
ZHOLD=ZS_TOP+.55                  # underside of the cell walls: 24 mm bridges, so leave room for sagging (the ball springs keep the strip down)
ZPOCK=ZS_TOP-CUP-FLOOR-2.0        # bottom of the free space under the tongues
ZRTIP=-28.9; MR=5/pi              # rack tip plane, rack module (5 mm pitch)
ZFLOOR=ZPOCK-1.5
PTOP=5.6
VG=1.5                            # V groove depth in the flanks
RODH=ROD_L/2+.13; WALL=(CELL-CELL_IN)/2
def strip(n,open_end=False):
    """printed UPSIDE DOWN: print z=0 is the top face in use. Ball of cell i at y=20*i. Frame 3 thick, tongues 0.8."""
    w=TONGUE_W/2; root=-TONGUE_L; tip=2.9; sl=.7
    y0=root-2.9; y1=20.*(n-1)+(tip+.3 if open_end else tip+sl+2.2)
    frame_=rect(-11.6,y0,11.6,y1)
    for i in range(n): frame_=frame_.difference(rect(-w-sl,20*i+root,w+sl,20*i+tip+sl))
    m=[ext(rnd_out(frame_,.6),TS,foot=.2)]
    for i in range(n):
        m.append(ext(rect(-w,20*i+root-1,w,20*i+tip),TT))
        m.append(cone(w-.01,w-.01,.01,0,20*i,0) if False else None)
        m.append(cyl(BR+1.35,CUP+FLOOR,0,20*i))
        m.append(exx(poly((20*i+root-.01,TT-.01),(20*i+root+1.2,TT-.01),(20*i+root-.01,TT+1.2)),-w,w))      # fillet at the root
    m=add(*m)
    cups=[cyl(BR+.13,CUP+.01,0,20*i,-.01) for i in range(n)]+[cone(BR+.45,BR+.13,.32,0,20*i,-.01) for i in range(n)]
    return sub(m,*cups)
STRIP_Y0=-TONGUE_L-2.9; STRIP_END=2.9+.7+2.2
def body_xz(kind):
    """cross sections: 'base' = everywhere, 'wall' = cell partition"""
    if kind=='base':
        g=rect(-BODY_X,ZRTIP,BODY_X,ZLED)
        g=U(g,rect(-BODY_X,ZLED,-CELL_X,-7),rect(CELL_X,ZLED,BODY_X,-7))
        g=g.difference(rect(-5.9,ZPOCK,5.9,ZLED+1))
        return g
    return U(rect(-BODY_X,ZHOLD,BODY_X,-7),poly((-BODY_X,-7.01),(BODY_X,-7.01),(BODY_X,-5),(6.0,PTOP),(-6.0,PTOP),(-BODY_X,-5)))
def partition(y0,y1): return sub(exy(body_xz('wall'),y0,y1),exy(tear(RODH),y0-1,y1+1))
def vgroove(sgn,grow=0.,z=-25.4): d=VG+grow; return poly((sgn*(BODY_X+.01),z-d),(sgn*(BODY_X-d),z),(sgn*(BODY_X+.01),z+d))
BOWX=11.0
def bow(play=0.):
    a,b,h=.95+play,1.85+play,6.0+play
    return poly((-a,0),(-b,h),(b,h),(a,0),(b,-h),(-b,-h))
def tape_segment(n=8):
    L0=0.; L1=20.*n
    m=exy(body_xz('base').difference(U(vgroove(1),vgroove(-1))),L0,L1)
    walls=[partition(L0,WALL),partition(L1-WALL,L1)]+[partition(20*i-WALL,20*i+WALL) for i in range(1,n)]
    m=add(m,*walls)
    # underside: rack in the middle, channels beside it. tooth i sits at y = 2.5+5i, so a gap faces every cell centre and boundary
    m=sub(m,box3(-8,L0-1,ZRTIP-1,-6,L1+1,ZFLOOR),box3(6,L0-1,ZRTIP-1,8,L1+1,ZFLOOR))
    p=5.; t=tan(radians(20)); w=(p-2*.12)/4; hd=1.25*MR; zp=ZRTIP+MR
    gaps=[]
    for i in range(int((L1-L0)/p)+1):                      # gap centred at y=5i
        c=L0+p*i; q=p/2
        gaps.append(poly((c-q+w-MR*t*1.35,zp-1.35*MR),(c+q-w+MR*t*1.35,zp-1.35*MR),(c+q-w-hd*t,zp+hd),(c-q+w+hd*t,zp+hd)))
    m=sub(m,exx(U(*gaps),-6.01,6.01))
    for s in(-1,1):                                       # bow tie pockets joining segments
        for y in(L0,L1): m=sub(m,ext(mov(bow(.12),s*BOWX,y),3.1+1).translate((0,0,ZRTIP-1)))
    return m
def tape_cap(sgn):
    """end cap: closes the rod holes, houses the strip end. sgn=-1: at y=0 side (strip sticks out here), +1: far end"""
    y0,y1=(-9.,0.) if sgn<0 else (0.,9.)
    m=exy(U(rect(-BODY_X,ZRTIP,BODY_X,-7),body_xz('wall')).difference(U(vgroove(1),vgroove(-1))),y0,y1)
    if sgn<0: m=sub(m,exy(U(rect(-CELL_X+.1,ZLED,CELL_X-.1,ZHOLD),rect(-5.9,ZPOCK,5.9,ZLED+.01)),y0+2.2,y1+1),exy(tear(RODH),y0+2.2,y1+1))
    else: m=sub(m,exy(tear(RODH),y0-1,y1-2.2))
    m=sub(m,box3(-8,y0-1,ZRTIP-1,8,y1+1,ZFLOOR))
    for s in(-1,1): m=sub(m,ext(mov(bow(.12),s*BOWX,0),4.1).translate((0,0,ZRTIP-1)))
    return m
def bowtie(): return ext(bow(0),2.8,foot=.4)
if __name__=='__main__':
    print('ZB',ZB,'ledge',ZLED,'hold',ZHOLD,'pocket',ZPOCK,'floor',ZFLOOR,'rack pitch line',round(ZRTIP+MR,3),'star axis for 16T',round(ZRTIP+MR-16*MR/2,3),ZS)
    for n,s in dict(strip8=strip(8,True),strip1=strip(1),seg=tape_segment(),capA=tape_cap(-1),capB=tape_cap(1),bow=bowtie(),lever=ext(lever(),LEVER_W,foot=.4)).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'vol cm3',round(s.volume()/1000,2),[round(x,1) for x in b]); save_stl(s,preview_dir()+n+'.stl')
