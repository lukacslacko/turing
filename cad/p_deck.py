"""Deck: tape channel, two state cells, move cell, plus the bridge for the far end of the move pivot. Machine frame, printed as it stands."""
from params import *; from reg import *; from cell import *; import p_cell as pc, p_frame as fr, p_mover as mv, p_bell as bl
from p_cell import ZLED,ZHOLD,ZPOCK,ZFLOOR,ZRTIP,PTOP,RODH,WALL,VG
ZB_=-35.0; FL=ZRTIP-.05; TCL=.35                             # deck underside, tape floor, side clearance of the tape
XT=LANE['T']; XM=LANE['M']; Y0,Y1=-96.,141.; XE=-33.0        # deck ends, edge of the main part towards the move lane
def cell_block(x,rod_len):
    """a fixed cell: tray for a one-ball strip (slides in from -y), two pivot walls"""
    B=BODY_X; y0,y1=-17.6,10.
    prof=U(rect(-B,ZB_,B,ZLED),rect(-B,ZLED,-CELL_X,-7),rect(CELL_X,ZLED,B,-7)).difference(rect(-5.9,ZPOCK,5.9,ZLED+1))
    m=exy(prof,y0,y1)
    wall=U(rect(-B,ZHOLD,B,-7),poly((-B,-7.01),(B,-7.01),(B,-5),(6.0,PTOP),(-6.0,PTOP),(-B,-5)))
    w1=sub(exy(wall,-CELL/2,-CELL/2+WALL),exy(tear(RODH),-8.9 if rod_len>12 else -20,0)); w2=exy(wall,CELL/2-WALL,CELL/2)
    w2=sub(w2,exy(tear(RODH if rod_len>12 else ROD_L/2+.02),0,rod_len if rod_len>12 else CELL/2-1.2))      # short pivots are pressed into this wall, they must not creep out
    stop=exy(rect(-B,ZLED-.01,B,ZHOLD+.01),pc.STRIP_END+.35,y1)                 # end stop of the strip
    m=add(m,w1,w2,stop)
    lip=exy(rect(-6,ZLED-.01,6,ZLED+.01),y0,y0+.1)
    return m.translate((x,0,0))
def bosses(x,s=1):                                                              # two small bumps that keep a strip from sliding out again
    return add(*[hull(box3(x+t*8.6-1.6,-17.5,ZLED-.05,x+t*8.6+1.6,-16.75,ZLED+.55),box3(x+t*8.6-1.6,-17.55,ZLED-.05,x+t*8.6+1.6,-17.5,ZLED+.0)) for t in(-1,1)])
def channel():
    """floor and rails of the tape lane"""
    a=BODY_X+TCL; rz=-21.0; x0,x1=XT-a,XT+a
    fl=rect(XE,ZB_,XFI-.2,FL); g=U(rect(XE,FL-.01,x0,rz),rect(x1,FL-.01,3.05,rz))
    for s in(-1,1):                                                             # V ridge
        d=VG-.05; z=-25.4; e=XT+s*a; g=U(g,poly((e+s*.5,z-d-.5),(e,z-d),(e-s*(d-TCL*0),z),(e,z+d),(e+s*.5,z+d+.5)))
    return fl,g
def deck():
    fl,rail=channel(); R=2.
    plan=rnd_out(rect(XE,Y0,XFI-.2,Y1),3); m=ext(plan,FL-ZB_,ZB_,foot=.4)
    far_cut=rnd_out(rect(20,24,70,56),5)                                        # saves plastic
    m=sub(m,ext(rnd_out(rect(12,24,56,46),5),20,-40),ext(rnd_out(rect(12,70,56,86),5),20,-40),ext(rnd_out(rect(12,108,56,130),5),20,-40),ext(rnd_out(rect(12,-60,56,-28),5),20,-40),ext(rnd_out(rect(12,-90,56,-68),5),20,-40))
    m=add(m,exy(rail,Y0,Y1))
    m=sub(m,box3(XT-7,Y0-1,FL-1.4,XT+7,Y1+1,FL+1))                              # room for the rack teeth
    for y,s in((Y0,-1),(Y1,1)):                                                 # flared channel mouths
        a=BODY_X+TCL; m=sub(m,hull(box3(XT-a-1.8,y-.01,FL-.8,XT+a+1.8,y+.01,-10),box3(XT-a+1.3,y-s*7-.01,FL,XT+a-1.3,y-s*7+.01,-10)))
    m=add(m,cell_block(LANE['S1'],0),cell_block(LANE['S2'],0),bosses(LANE['S1']),bosses(LANE['S2']))
    # front left block with the move cell
    fb=rnd_out(rect(XPI+.2,Y0,XE+3,-10.0),3); m=add(m,ext(fb,FL-ZB_,ZB_,foot=.4),ext(rect(XM-BODY_X,-17.6,XE+3,10.),FL-ZB_,ZB_,foot=.4))
    mc=cell_block(XM,40); m=add(m,mc,bosses(XM))
    m=sub(m,ext(rnd_out(rect(-62,-80,-40,-36),5),20,-40))
    # tenons through the plates
    for y in fr.DT_Y['F']: m=add(m,tenon(XFI-.2,y,1))
    for y in fr.DT_Y['P']: m=add(m,tenon(XPI+.2,y,-1))
    # clearances
    zs=ZS; cl=[]
    for n,(ax,r,x0,x1) in dict(rc=('D1',mv.RC_R+1.2,mv.RC_X[0]-2,mv.RC_X[1]+1.5),d1=('D1',mv.DISC+1.2,XM-mv.MIDT-1.2,XM+mv.CAR[1]+1.2),d2=('D2',mv.DISC+1.2,XM-mv.CAR[1]-1.2,XM+mv.MIDT+1.2)).items():
        y,z=fr.AX[ax]; cl.append(cylx(r,x0,x1,y,z))
    cl.append(cylx(ROD_M/2+.9,-90,XFI+1,*fr.AX['D1'])); cl.append(cylx(ROD_M/2+.9,-90,XFI+1,*fr.AX['D2']))
    cl.append(cylx(mv.RSTAR+1.2,XM-mv.DX-3.4,XM+mv.DX+3.4,*fr.AX['ST']))
    for a,b in((XPI-1,XPI+2.4),(XFI-2.4,XFI+1)): cl.append(cylx(14.9,a,b,*fr.AX['EQ']))          # equaliser bushing flanges
    for k in('D1','D2'): cl.append(cylx(10.2,XE-3,XM+mv.CAR[1]+7.3,*fr.AX[k]))                    # collars on the drum rods
    # star sleeve relief under the deck, gear slot
    cl.append(box3(XE-1,YS-7.4,ZB_-1,10,YS+7.4,ZS+6.36+.75))
    h=ZB_-ZS; w=sqrt(15.2**2-h*h); cl.append(box3(XT-mv.TGW/2-.35,YS-w,ZB_-1,XT+mv.TGW/2+.35,YS+w,FL+1))
    m=sub(m,*cl)
    # rail foot for the bridge
    b=fr.BRIDGE; m=add(m,ext(rnd_out(rect(XE-.0,b[0]-7,XT-BODY_X-TCL,b[0]+7),.0) if False else rect(XE,b[0]-7,XT-BODY_X-TCL,b[0]+7),12.,-21.01))
    m=sub(m,box3(XE-1,b[0]-1.1,-15.,XT,b[0]+4.1,0))
    return add(m,bl.deck_pegs())
def cylx(r,x0,x1,y,z,n=128): return ext(circ(r,y,z,n),x1-x0).transform(frame((0,1,0),(0,0,1),(1,0,0),(x0,0,0)))
def tenon(x,y,s):
    t=SP_T+.2; L_=t+11.5; w=fr.DT_W/2; g=rect(-.5,-w,L_,w).difference(rect(t-1.2,-fr.WT/2-.15,t+6.8,fr.WT/2+.15)); g=g.difference(U(rect(t+10.2,-w-1,t+13,-w+1.2),rect(t+10.2,w-1.2,t+13,w+1)))
    return ext(g,fr.DT_Z[1]-fr.DT_Z[0],0,foot=.4,head=.4).transform(frame((s,0,0),(0,s,0),(0,0,1),(x,y,fr.DT_Z[0])))
def bridge():
    """flat bar in the (x,z) plane, 8 thick in y. sketch x = machine x, print up = -y. tenon in the power plate, foot in the deck rail"""
    z=0.; te=rect(XPI-SP_T+.6,fr.BRIDGE[1]-4,XPI+.5,fr.BRIDGE[1]+4); g=U(rect(XPI+.2,-6.5,XE+1.0,6.5),poly((XE-3.5,6.5),(XT-BODY_X-TCL-.3,6.5),(XT-BODY_X-TCL-.3,-14.6),(XE-3.5,-14.6)))
    g=g.difference(poly((XPI+8,-6.6),(XPI+12,-3.2),(XM-10,-3.2),(XM-6,-6.6))); g=U(rnd_in(g,1.2),te)          # no fillet at the tenon, it must seat flat
    m=ext(g,8.,foot=.4,head=.4); m=sub(m,ext(mov(ribhole(ROD_L),XM,0),20,-1))
    # foot tongue is 5 thick, flush with the print bed, sits in the 5.2 slot of the rail
    m=sub(m,box3(XE-5.,-15,5.,XT,-8.9,9))
    return m
if __name__=='__main__':
    D=preview_dir()
    for n,s in dict(deck=deck(),bridge=bridge(),cap1=pc.strip(1),seg=pc.tape_segment()).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'cm3',round(s.volume()/1000,1),[round(x,1) for x in b]); save_stl(s,D+n+'.stl')
