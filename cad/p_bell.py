"""Bell (hammer lever lifted by the bell key, falls on a steel chime) and the catch that stops the crank from turning backwards.
Sketches are (y,z) seen from +x."""
from params import *; from reg import *; from cell import KEY_W
import p_drive as dr, p_frame as fr
XB=LANE['B']; DECK_TOP=-28.95                           # lane of the bell, top of the deck's front left block
PV=(-13.5,16.6); LH=31.0; REST=12.0; ARM=(8.06,4.0); RT=2.2   # hammer pivot (y,z), shank length, rest angle below horizontal, arm tip from the pivot, tip radius
HW=8.0; SHT=1.0; BALLS=5.0                              # hammer width, shank thickness, striker ball
STRZ=-7.3; GAPC=.45                                     # striker ball centre below the head's middle, gap to the chime at rest
def _r(p,a=REST): c,s=cos(radians(a)),sin(radians(a)); return (p[0]*c-p[1]*s,p[0]*s+p[1]*c)
_b=_r((-LH,STRZ)); CHR=2.5; CH=(PV[0]+_b[0],PV[1]+_b[1]-BALLS/2-GAPC-CHR)       # chime: d5 rod along y, height of its axis
CHY=(-92.5,-2.5); NODE=.2242*(CHY[1]-CHY[0]); SUP=(CHY[0]+NODE,CHY[1]-NODE)        # chime ends and supports (at the vibration nodes)
STOPX=-8.5
def hammer_profile():
    sh=U(rect(-LH,-SHT/2,-9,SHT/2),rnd_out(rect(-11,-3,0,3),1.)); head=U(circ(6.4,-LH,0),rect(-LH-4.6,-8.,-LH+4.6,0)); head=rnd_out(head,.8)
    g=rot(rnd_in(U(sh,head),1.2),REST); arm=U(hull2(circ(2.8,0,-.6),circ(1.7,6.6,.5)),hull2(circ(1.7,6.6,.5),circ(RT,*ARM))); g=U(rnd_in(U(g,circ(5.),arm),1.5))
    return g.difference(circ((ROD_L+FIT_RUN)/2))
def hull2(a,b): return U(a,b).convex_hull
def hammer():
    m=ext(hammer_profile(),HW,foot=.2,head=.2); c=_r((-LH,0)); b=_r((-LH,STRZ))
    return sub(m,ext(mov(rot(ribhole(ROD_M),0),*c),HW+2,-1),M.sphere(BALLS/2+.05,48).translate((b[0],b[1],HW/2)))
def hammer_angle(d,bell=True):
    """rotation of the hammer (deg, negative = head up) at gate depth d; the key pushes the arm tip"""
    if not bell: return 0.
    zk=ZU-KEY_W-d-PV[1]; ra=hypot(*ARM); a0=degrees(atan2(ARM[1],ARM[0])); s=(zk-RT)/ra
    return 0. if s>=sin(radians(a0)) else degrees(asin(max(-1.,s)))-a0
def stand():
    """machine position, printed as it stands (base down)"""
    x0,x1=XB-8.6,XB+6.9; b=ext(rnd_out(rect(x0,CHY[0]-3.2,x1,CHY[1]+2.),1.),3.,DECK_TOP,foot=.4); w=[b]; zc=CH[1]
    for s in(-1,1):                                                            # pivot walls
        g=poly((-23,DECK_TOP+2.9),(-6.5,DECK_TOP+2.9),(-9.,PV[1]),(-9.8,PV[1]+4.6),(-17.2,PV[1]+4.6),(-22.,PV[1]-4.)); g=rnd_out(g,1.); xa=XB+s*(HW/2+.3)+(0 if s>0 else -2.6); w.append(exx(g,xa,xa+2.6))
    # stop bar under the root of the shank
    q=[_r((STOPX-1.6,-3.)),_r((STOPX+1.6,-3.))]; w.append(exx(poly((PV[0]+q[0][0],PV[1]+q[0][1]),(PV[0]+q[1][0],PV[1]+q[1][1]),(PV[0]+q[1][0],PV[1]+q[1][1]-3.4),(PV[0]+q[0][0],PV[1]+q[0][1]-3.4)),XB-HW/2-.5,XB+HW/2+.5))
    # chime supports: narrow saddles with cheeks, end stops
    for y in SUP:
        w.append(exx(poly((y-3.,DECK_TOP+2.9),(y+3.,DECK_TOP+2.9),(y+.8,zc+3.2),(y-.8,zc+3.2)),XB-6.9,XB+6.9))
    for y,s in((CHY[0]-.5,-1),(CHY[1]+.5,1)): w.append(exx(poly((y,DECK_TOP+2.9),(y+s*1.5,DECK_TOP+2.9),(y+s*1.5,zc+2.5),(y,zc+2.5)),XB-4.,XB+4.))
    m=add(*w); u=U(circ(CHR+.35,0,zc),rect(-CHR-.35,zc,CHR+.35,zc+9)); u=mov(u,XB,0)
    m=sub(m,*[exy(u,y-4,y+4) for y in SUP])
    m=sub(m,ext(tearx(ROD_L/2+.13),40).transform(frame((0,1,0),(0,0,1),(1,0,0),(XB-6.7,*PV))))
    for y in PEGS: m=sub(m,ext(mov(ribhole(6.,.08,6,.12),XB-.8,y),4.,DECK_TOP-.5))
    return m
def tearx(r): return tear(r)
PEGS=(-84.,-34.)
def deck_pegs(): return add(*[add(cyl(3.,2.0,XB-.8,y,DECK_TOP-.01),cone(3.,2.5,.6,XB-.8,y,DECK_TOP+1.98)) for y in PEGS])
# ------------------------------------------------------------------ catch: a leaf on the post above gear D2
PO=(fr.POSTS['E'][0],fr.POSTS['E'][1]-5+fr.BT/2); SLX=(dr.XO[1]+.15,XPO-.15); LFT=1.2; LFW=XG[1]-dr.XO[1]+.4-.15; PSI=15.25; LFA=33.; DIPT=1.7      # sleeve ends, leaf thickness and width, contact place on the gear, leaf angle to the tangent, how deep the tip reaches below the tooth tips
RA=MG*Z1/2+MG
def tip_point(dip=DIPT): a=radians(PSI); r=RA-dip; return dr.AX['D2'][0]-r*sin(a),dr.AX['D2'][1]+r*cos(a)
def leaf_line(): x,y=tip_point(); a=radians(PSI+LFA); return (x,y),(x+cos(a)*40,y+sin(a)*40)
def catch_profile():
    w,h=16.,14.; o=rnd_out(rect(PO[0]-w/2-2.5,PO[1]-h/2-2.5,PO[0]+w/2+2.5,PO[1]+h/2+2.5),2.5); i=rect(PO[0]-w/2-.15,PO[1]-h/2-.15,PO[0]+w/2+.15,PO[1]+h/2+.15)
    A,B=leaf_line(); a=radians(PSI+LFA); n=(-sin(a),cos(a)); L_=LineString([A,B]).buffer(LFT/2,cap_style=2); L_=mov(L_,n[0]*LFT/2,n[1]*LFT/2)      # underside passes through the tip point
    tip=poly((A[0]-.9*cos(a),A[1]-.9*sin(a)),(A[0]+2.2*cos(a),A[1]+2.2*sin(a)),(A[0]+2.2*cos(a)+n[0]*2.,A[1]+2.2*sin(a)+n[1]*2.),(A[0]-.6*cos(a)+n[0]*2.,A[1]-.6*sin(a)+n[1]*2.)) # thicker end
    L_=L_.intersection(rect(0,-60,PO[0]+w/2+2.5,PO[1]-h/2-1.)); L_=big(L_) if L_.geom_type!='Polygon' else L_
    return o,i,U(L_,rnd_out(tip,.25))
def catch():
    o,i,L_=catch_profile(); f=rnd_in(U(o,L_),2.0).difference(i); return add(ext(o.difference(i),SLX[1]-SLX[0],foot=.2),ext(f,LFW,foot=.2))
def check_catch(verbose=True):
    """turn the gear forwards and backwards against the leaf (beam bending as a rigid leaf hinged .15 L from its root)"""
    g=rot(dr.gear38(),dr.PH['D2']); o,i,L_=catch_profile(); A,B=leaf_line(); D2=dr.AX['D2']; body=o.difference(i); root=L_.intersection(o.buffer(.05)).centroid; ln=hypot(root.x-A[0],root.y-A[1]); a=radians(PSI+LFA); h=(root.x-cos(a)*.15*ln,root.y-sin(a)*.15*ln)
    leaf=L_.difference(o); out=[]
    for k in np.arange(0,360/Z1,.25):
        G_=mov(rot(g,k),*D2); q=0.
        for q in np.arange(0,9,.1):
            if rot(leaf,-q,h).intersection(G_).area<.01: break
        out.append(q)
    out=np.array(out); lift=np.radians(out)*ln*.85; d=lift.max()
    # backwards: free turn until the leaf's end is pushed along its own length
    back=[]
    for k0 in np.arange(0,360/Z1,1.):
        for b in np.arange(0,360/Z1+1,.1):
            q0=np.interp((k0)%(360/Z1),np.arange(0,360/Z1,.25),out); G_=mov(rot(g,k0-b),*D2); q=q0
            ov=rot(leaf,-0.,h).intersection(G_)
            # the leaf rides on the gear; a stop is reached when lifting by .4 deg does not clear the tooth
            f=[q for q in np.arange(0,9,.2) if rot(leaf,-q,h).intersection(G_).area<.01]
            if f and f[0]>q0+1.2 and b>0: break
            q0=f[0] if f else 9
        back.append(b)
    if verbose:
        I=LFW*LFT**3/12; Ic=min(LFW,8.4)*LFT**3/12; print('catch: leaf %.1f mm, lift %.2f..%.2f mm, strain %.2f %%, force %.1f N, holds back after %.1f..%.1f deg, buckling load %.0f N = %.1f N m at the gear'%(ln,lift.min(),d,1.5*LFT*d/ln**2*100,3*3000*I*d/ln**3,min(back),max(back),2.05*pi**2*3000*Ic/ln**2,2.05*pi**2*3000*Ic/ln**2*37.5e-3))
    return lift
# ------------------------------------------------------------------ hammer dynamics
def strike(rps,gap=GAPC,mu=.5,dt=1e-5):
    """lever + head on a bending shank, driven by the key on the way up. returns the speeds (mm/s) at which the head hits the chime. SI units"""
    import cams
    L=LH*1e-3; mh=7.3e-3; I1=2.5e-7; g=9.81; k=3*3e9*(HW*1e-3*(SHT*1e-3)**3/12)/(.022**3); c=.05*2*sqrt(k*mh); gp=gap*1e-3
    P=np.arange(cams.T['f1']+2,cams.T['l1']+.01,.5); QK=np.array([-radians(hammer_angle(float(cams.gate_match(p)))) for p in P])           # lever angle forced by the key
    q=QK[0]; w=0.; z=q*L; v=0.; t=0.; hit=[]; tq=mu*.08*2e-3
    while t<.45/rps+.3 and len(hit)<4:
        ph=P[0]+360*rps*t; qk=float(np.interp(ph,P,QK)) if ph<P[-1] else 0.
        F=k*(q*L-z)+c*(w*L-v); v+=(F/mh-g)*dt; z+=v*dt; w+=(-F*L-np.sign(w)*tq)/I1*dt; q+=w*dt
        lo=max(qk,0.)
        if q<lo: w=max(w,(qk-float(np.interp(ph-.5,P,QK)))/(.5/(360*rps)) if qk>0 else -.2*w) ; q=lo
        if z<-gp: hit.append(-v*1e3); z=-gp; v=-.55*v
        t+=dt
    return hit
if __name__=='__main__':
    import sys
    D=preview_dir()
    print('chime axis z %.2f, y %s, supports %s'%(CH[1],CHY,[round(v,1) for v in SUP]),'hammer up',round(hammer_angle(DIP),1),'deg, contact from depth',next(d for d in np.arange(0,DIP,.1) if hammer_angle(d)<0))
    L=CHY[1]-CHY[0]; print('chime d5 x %g: %.0f Hz'%(L,3.56/(L*1e-3)**2*(5e-3/4)*5050))
    for r in(.2,.3,.5,.75,1.,1.5): print('%.2f turns/s: hits (mm/s)'%r,[round(float(v)) for v in strike(r)[:3]])
    check_catch(); w=0.
    for d in np.arange(0,DIP+.01,.5):
        for dy in(-.7,0,.7): w=max(w,mov(rot(hammer_profile(),hammer_angle(d)),*PV).intersection(rect(-7.5+dy,ZU-KEY_W-d,-1.5+dy,ZU-KEY_W-d+30)).area)
    print('hammer against key, worst overlap %.3f mm2'%w)
    for n,s in dict(hammer=hammer(),stand=stand(),catch=catch()).items():
        b=s.bounding_box(); print(n,s.status(),'bodies',len(s.decompose()),'g',round(s.volume()*1.24e-3,1),[round(x,1) for x in b]); save_stl(s,D+n+'.stl')
    if len(sys.argv)>1:
        import plot2d as p2
        F,ax=p2.fig(22,12,1,2); a=ax[0]
        S_=stand().transform(frame((0,0,1),(1,0,0),(0,1,0)))
        for z,c in((XB,'#888'),(XB+5.5,'#ccc')):
            for q in S_.slice(z).to_polygons(): a.plot(*np.r_[q,q[:1]].T,color=c)
        for th,c in((0,'#c60'),(hammer_angle(DIP),'#fc8')): p2.add(a,mov(rot(hammer_profile(),th),*PV),c);
        p2.add(a,rect(CHY[0],CH[1]-2.5,CHY[1],CH[1]+2.5),'#36c'); p2.add(a,rect(-7.5,ZU-KEY_W-DIP,-1.5,ZU-KEY_W-DIP+20),'#0a0'); p2.add(a,rect(-7.5,ZU-KEY_W,-1.5,ZU-KEY_W+20),'#0a0',a=.2)
        o,i,L_=catch_profile(); a=ax[1]; p2.add(a,U(o,L_).difference(i),'#c60'); p2.add(a,mov(rot(dr.gear38(),dr.PH['D2']),*dr.AX['D2']),'#aaa'); p2.done(F,ax,sys.argv[1]);
