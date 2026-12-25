"""Rigid body physics of the working core (MuJoCo) with the real contact outlines.
Units: mm, g, ms  ->  force in N, torque in N mm, stiffness in N/mm.
Driven: the crank (slider through the cam law, both pin drums). Everything else moves only by contact, gravity, springs and friction.
The belt itself is not in here (see sim/beltphys.py): while the gate is up the bar gets the keys of the next rule."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, mujoco as mj
from params import *; from shapes import *
import cell as ce, cams, p_gate as pg, mover, p_mover as mv, p_drive as dr, kin
import manifold3d as m3
from solid import cs
E_PLA=3000.
# ------------------------------------------------------------------ convex pieces of an outline
def convex_parts(g,tol=.02):
    out=[]
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon' or q.area<1e-3: continue
        q=q.simplify(tol); from shapely.geometry.polygon import orient
        q=orient(q); rings=[np.array(q.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in q.interiors]
        V=np.vstack(rings); F=[list(f) for f in m3.triangulate([r for r in rings])]
        def convex(P):
            a=V[P]; b=np.roll(a,-1,0); c=np.roll(a,-2,0); u=b-a; w=c-b; return np.all(u[:,0]*w[:,1]-u[:,1]*w[:,0]>=-1e-9)
        polys={i:f for i,f in enumerate(F)}; again=True
        while again:
            again=False; edge={}
            for i,f in polys.items():
                for k in range(len(f)): edge[f[k],f[(k+1)%len(f)]]=i
            for (a,b),i in list(edge.items()):
                j=edge.get((b,a))
                if j is None or j==i or i not in polys or j not in polys: continue
                f,h=polys[i],polys[j]; ka=f.index(a) if a in f else -1
                if ka<0 or f[(ka+1)%len(f)]!=b: continue
                kb=h.index(b) if b in h else -1
                if kb<0 or h[(kb+1)%len(h)]!=a: continue
                m=[f[(ka+1+n)%len(f)] for n in range(len(f))]+[h[(kb+2+n)%len(h)] for n in range(len(h)-2)]
                if convex(m): polys[i]=m; del polys[j]; again=True; break
        for f in polys.values():                                            # drop slivers: they carry no load but give wild contact normals
            q=Polygon(V[f]); w=q.minimum_rotated_rectangle; c=np.array(w.exterior.coords) if w.geom_type=='Polygon' else None
            if c is not None and min(np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1])))>.12: out.append(V[f])
    return out
class XML:
    def __init__(s): s.mesh=[]; s.n=0
    def prism(s,P,plane,a,b,attr):
        """convex outline P in plane 'xz' (swept along y) or 'yz' (swept along x)"""
        s.n+=1; nm='m%d'%s.n
        q=[(x,a,z) for x,z in P]+[(x,b,z) for x,z in P] if plane=='xz' else [(a,y,z) for y,z in P]+[(b,y,z) for y,z in P]
        s.mesh.append('<mesh name="%s" vertex="%s"/>'%(nm,' '.join('%.4f'%v for p in q for v in p))); return '<geom type="mesh" mesh="%s" %s/>'%(nm,attr)
    def pts(s,q,attr): s.n+=1; nm='m%d'%s.n; s.mesh.append('<mesh name="%s" vertex="%s"/>'%(nm,' '.join('%.4f'%v for p in q for v in p))); return '<geom type="mesh" mesh="%s" %s/>'%(nm,attr)
    def area(s,g,plane,a,b,attr): return ''.join(s.prism(P,plane,a,b,attr) for P in convex_parts(g))
def box(x0,x1,y0,y1,z0,z1,attr): return '<geom type="box" pos="%.4f %.4f %.4f" size="%.4f %.4f %.4f" %s/>'%((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,abs(x1-x0)/2,abs(y1-y0)/2,abs(z1-z0)/2,attr)
def cylx(r,x0,x1,y,z,attr): return '<geom type="cylinder" fromto="%.4f %.4f %.4f %.4f %.4f %.4f" size="%.4f" %s/>'%(x0,y,z,x1,y,z,r,attr)
def cyly(r,y0,y1,x,z,attr): return '<geom type="cylinder" fromto="%.4f %.4f %.4f %.4f %.4f %.4f" size="%.4f" %s/>'%(x,y0,z,x,y1,z,r,attr)
def inert(m,c,I): return '<inertial pos="%.3f %.3f %.3f" mass="%.4f" diaginertia="%.3f %.3f %.3f"/>'%(*c,m,*I)
# collision classes (contype bit, conaffinity bit)
BIT=dict(tooth=1,nose=2,wkey=4,arm=8,stud=16,rail=32,hook=64,slider=128,pin=256,zslot=512,lift=1024,star=2048,drum=4096,fork=8192,block=16384,column=32768)
PAIRS=(('tooth','nose'),('tooth','arm'),('wkey','arm'),('wkey','nose'),('stud','rail'),('hook','slider'),('pin','zslot'),('lift','slider'),('star','drum'),('star','fork'),('block','column'),('block','nose'))
def cls(k):
    con=sum(BIT[b] for a,b in PAIRS if a==k)+sum(BIT[a] for a,b in PAIRS if b==k and a!=k); return 'contype="%d" conaffinity="%d"'%(BIT[k],con)
# ------------------------------------------------------------------ detent (ball on a sprung strip)
KS=3*E_PLA*(TONGUE_W*TONGUE_T**3/12)/TONGUE_L**3
def detent(th,k=KS,pre=PRELOAD,soft=.12):
    """torque (N mm) on a lever at angle th (rad) and the force on the ball"""
    a=np.degrees(th); n=np.clip(np.round(a/TH),-1,1); d=a-n*TH; ad=np.abs(d); s=np.radians(ad)*R2; t=tan(radians(NOTCH_A)); out=(np.abs(a)>TH)
    f0=s*t; c=.75*NOTCH; f1=NOTCH-.25*NOTCH*np.exp(-(f0-c)/(.25*NOTCH)); inside=f0<c; f=np.where(out|inside,f0,f1); df=np.where(out|inside,t,t*np.exp(-(f0-c)/(.25*NOTCH)))
    F=k*(f+pre); return -F*df*R2*np.tanh(d/soft),F
# ------------------------------------------------------------------ model
class Core:
    def __init__(s,mu=.45,rps=1.,dy=0.,dx=0.,dt=.05,ntape=16,head0=6,seed=0,play=1.,kstrip=1.,s_off=0.,gate_fric=.35,ballast=0.,kdet=1.,ltilt=0.,tplay=.84,rods=True,pinmu=.56,skirt=None,leg=None,tch=None,stiff=False):
        s.tch=globals().get('TIP',(0.,0.)) if tch is None else tch; SK=globals().get('SKIRT',0.) if skirt is None else skirt; LEG_=LEG if leg is None else leg; s.mu,s.rps,s.dt,s.n=mu,rps,dt,ntape; s.rng=np.random.default_rng(seed); s.dy=dy; s.kdet=kdet; s.s_off=s_off; s.tplay=tplay; X=XML(); s.head0=head0; s.play=play; g='friction="%.3f 0.005 0.0001"'%mu
        A=lambda k,extra='': '%s %s %s'%(cls(k),g,extra)
        w=[]; dxl=dx
        # static: Z slot in the power plate, link legs that guide the bar
        zs=pg.zslot(.25); hole=rect(16,-6,48,62).difference(zs); gp='friction="%.3f 0.005 0.0001"'%(mu*pinmu); w.append(X.area(hole,'yz',XPO,XPI,'%s %s'%(cls('zslot'),gp)))          # pinmu < 1: roller on the guide pin
        for sx in(-1,1):
            xs=XBAR[0] if sx<0 else XBAR[1]; a,b=xs+sx*IPL[0],xs+sx*IPL[1]
            w.append('<body pos="0 %.4f %.4f" euler="%.4f 0 0">%s</body>'%(dy,ZH,ltilt,''.join(box(a,b,sy*(BAR_W/2+.3),sy*(BAR_W/2+3.3),-LEG_,3,A('rail')) for sy in(-1,1))))      # link legs; the link may lean in its groove (ltilt, lower end to +y)
        # slider (driven)
        sl=X.area(pg.slider_profile(),'yz',XS[0],XS[1],A('slider'))
        w.append('<body name="S">%s<joint name="S" type="slide" axis="0 0 1"/>%s</body>'%(inert(1e5,(0,0,0),(1e8,1e8,1e8)),sl))
        # gate plates with the channel, hook on the power side
        def lips(x0,x1): return box(x0,x1,-CHAN,CHAN,ZH+GROOVE/2,ZH+7.2,A('rail'))+box(x0,x1,-CHAN,CHAN,ZH-7.2,ZH-GROOVE/2,A('rail'))
        hk=X.area(pg.hook_profile(),'yz',XS[0],XS[1],A('hook'))+cylx(pg.HRR,XPO-6,XPI-1,*pg.KG,'%s %s'%(cls('pin'),gp))
        w.append('<body name="GP">%s<joint name="GP" type="slide" axis="0 0 1"/>%s%s<body name="K">%s<joint name="K" type="hinge" axis="1 0 0" pos="0 %.3f %.3f"/>%s</body></body>'%(
            inert(38.5+7.5+5.7+ballast,(0,0,60),(1e5,1e5,1e5)),lips(XPI-GR_D-.1,XPI-.0),cylx(ROD_M/2,XS[0]+.4,XS[1]+3,0,ZH,A('lift')),inert(8.4,(-107,28,45),(1500,1500,1500)),*pg.KP,hk))
        w.append('<body name="GF">%s<joint name="GF" type="slide" axis="0 0 1"/>%s</body>'%(inert(29.4+(48.0 if rods else 0.)+ballast,(0,0,60),(1e5,1e5,1e5)),lips(XFI,XFI+GR_D+.1)))
        # bar with all keys; the wanted ones are switched on per rule
        zb=ZU; b=[inert(16.5+13.4,(-9.7,0,ZU-4),(600,40000,40000)),'<freejoint name="B"/>']
        st=lambda x0,x1: box(x0,x1,-BAR_W/2,BAR_W/2,ZH-STUD_T/2,ZH+STUD_T/2,A('stud'))
        b+= [st(XBAR[0]-SP_IN-GR_D+.4,XBAR[0]),st(XBAR[1],XBAR[1]+SP_IN+GR_D-.4),box(XBAR[0],XBAR[1],-7,7,ZU+.5,ZH+2,A('stud')),box(XBAR[0]-SP_IN+.4,XBAR[0],-BAR_W/2,BAR_W/2,ZU+.1-SK,ZH+STUD_T/2,A('stud')),box(XBAR[1],XBAR[1]+SP_IN-.4,-BAR_W/2,BAR_W/2,ZU+.1-SK,ZH+STUD_T/2,A('stud'))]
        for ln in('S1','S2','T','M'):
            for t in(-1,0,1):
                k=mov(ce.write_key(t).intersection(rect(-60,-80,60,0)),LANE[ln],zb); b.append(X.area(k,'xz',-7.5,-1.5,A('wkey','name="%s"')).replace('"%s"','"w_%s_%d_@"'%(ln,t)))
        th_z=-KEY_T+1.5; pz=zb+th_z+.85*28.4; Kth=2.25*E_PLA*(2*(STRIP[1]-STRIP[0])*STRIP_T**3/12)/28.4*kstrip; tb=tan(radians(BEV)); s.pz=pz
        wS,xS=STRIP[1]-STRIP[0],sum(STRIP)/2; KX=2*12*E_PLA*(STRIP_T*wS**3/12)/28.4**3*kstrip                                           # the toothed block also gives way sideways: both strips bend in x,
        KZ=(2*12*E_PLA*(wS*STRIP_T**3/12)/28.4**3*xS**2+2*E_PLA/2.7*wS*STRIP_T**3/3*(1-.63*STRIP_T/wS)/28.4)*kstrip; s.stiff=stiff                 # and it turns about the vertical axis. Together 0.44 mm per N at the end of a tooth, the real part gives way a little more (sim/keysoft.py: 0.52). stiff=True: neither, as in the first tests
        for ln in('S1','S2','T'):
            x=LANE[ln]; b.append(box(x-9,x+9,TEST_Y[0],TEST_Y[1],zb-KEY_T+ce.BLOCK_H+COLGAP,zb,A('column')))
            q=box(x-9.6,x+9.6,TEST_Y[0],TEST_Y[1],zb-KEY_T,zb-KEY_T+ce.BLOCK_H,A('block'))
            for p in(-1,0,1):
                xc=x+p*ce.TX; y0,y1=TOOTH_Y,NOSE_Y+1.3; z0=zb-KEY_T; cy,cx=s.tch; pts=[(xc+sg*(TOOTH_W/2-(cx if y<y0+.01 else 0.)),y,z) for sg in(-1,1) for y,z in((TEST_Y[0],z0),(y0,z0),(y0,z0+TOOTH_T),(y0+cy,z0),(y0+cy,z0+TOOTH_T+cy*tb),(y1,z0+TOOTH_T+(y1-y0)*tb),(TEST_Y[0],z0+TOOTH_T+(y1-y0)*tb))]       # tip pointed in plan (cy long, cx per side)
                q+=X.pts(pts,A('tooth','name="t_%s_%d"'%(ln,p)))
            b.append('<body name="F_%s">%s%s<joint name="F_%s" type="hinge" axis="1 0 0" pos="%.3f %.3f %.3f" stiffness="%.4f" damping="%.4f"/>%s</body>'%(ln,inert(1.3,(x,TEST_Y[1]-2.,zb-31),(60,60,60)),
                '' if stiff else '<joint name="FX_%s" type="slide" axis="1 0 0" stiffness="%.4f" damping="%.4f"/><joint name="FZ_%s" type="hinge" axis="0 0 1" pos="%.3f %.3f 0" stiffness="%.4f" damping="%.4f"/>'%(ln,KX,KX*.02,ln,x,TEST_Y[1]-.5,KZ,KZ*.02),ln,x,TEST_Y[1]-.5,pz,Kth,Kth*.02,q))
        w.append('<body name="B">%s</body>'%''.join(b))
        # levers
        ap=ce.lever_arm().intersection(rect(-20,12,20,60)); nz=ce.nose(9.); s.levers=[]
        def lever(nm,x,y,rock=False):
            h=X.area(mov(ap,x,0),'xz',y-6,y+ARM_F,A('arm'))
            if not rock:
                pts=[]
                for (px,pz_) in convex_parts(ce.circ(RHO,0,L).intersection(rect(-9,L+RHO-NOSE_T,9,L+9)))[0]: pts+= [(x+px,y+NOSE_Y,pz_),(x+px,y+ARM_F,pz_)]
                dz=(NOSE_Y-ARM_F)*tb
                for px in(-2.,2.): pts+= [(x+px,y+ARM_F,L+RHO-NOSE_T-dz)]
                h+=X.pts(pts,A('nose'))
            m=5.3 if not rock else 5.6+3.6+6.7+8.5
            I=1500. if not rock else 1700+500+1800+700.
            s.levers.append(nm); j='<joint name="%s" type="hinge" axis="0 1 0" pos="%.3f %.3f 0" limited="true" range="%.4f %.4f" frictionloss="1" damping="1"/>'%(nm,x,y,-TH-1.5,TH+1.5)
            if rock:                                                        # the fork fingers that push the star sideways
                for sg in(-1,1): h+=cyly(2.2,YS-mv.FO_T/2,YS+mv.FO_T/2,x+sg*(mv.STAR_T/2+.3+2.2),-mv.FK,A('fork'))
            return '<body name="%s">%s%s%s</body>'%(nm,inert(m,(x,y,0),(I,I,I)),j,h)
        w+=[lever('S1',LANE['S1']+dxl,0),lever('S2',LANE['S2']+dxl,0),lever('M',LANE['M']+dxl*.5,0,True)]
        s.y0=-(10.+20*head0); w.append('<body name="tape">%s<joint name="tape" type="slide" axis="0 1 0" frictionloss="%.3f"/>%s</body>'%(inert(77*2+17+19+30,(-15,0,-15),(1e6,1e6,1e6)),mu*2.2,''.join(lever('T%d'%i,LANE['T']+dxl,s.y0+10+20*i) for i in range(ntape))))
        # star and drums
        XM=LANE['M']; sty=mov(mover.star(),YS,ZS)
        w.append('<body name="star">%s<joint name="sx" type="slide" axis="1 0 0" frictionloss="%.3f"/><joint name="sy" type="slide" axis="0 1 0" limited="true" range="-.17 .17" solreflimit=".35 1" damping=".02"/><joint name="sz" type="slide" axis="0 0 1" limited="true" range="-.17 .17" solreflimit=".35 1" damping=".02"/><joint name="sr" type="hinge" axis="1 0 0" pos="0 %.3f %.3f" damping="2"/>%s</body>'%(inert(7.5+4.8,(XM+10,YS,ZS),(900,900,900)),.12*mu/.45,YS,ZS,X.area(sty,'yz',XM-mv.STAR_T/2+.8,XM+mv.STAR_T/2-.8,A('star'))+X.area(sty.buffer(-.8,join_style=2),'yz',XM-mv.STAR_T/2,XM+mv.STAR_T/2,A('star'))))
        for k,sg in(('D1',1),('D2',-1)):
            y,z=dr.AX[k]; a=radians(mv.PIN_REST[k]); lk=mov(rot(mover.drum(),mv.PIN_REST[k]),y,z); xa,xb=XM+sg*mv.REL[0],XM+sg*mv.CAR[1]
            w.append('<body name="%s">%s<joint name="%s" type="hinge" axis="1 0 0" pos="0 %.3f %.3f"/>%s%s%s</body>'%(k,inert(1e5,(0,y,z),(1e8,1e8,1e8)),k,y,z,X.pts([(XM+e*(mv.MIDT-c_),y+(mover.RL-(1.-c_))*cos(t_),z+(mover.RL-(1.-c_))*sin(t_)) for e in(-1,1) for c_ in(0.,1.) for t_ in np.linspace(0,2*pi,72,endpoint=False)],A('drum')),X.area(lk,'yz',min(xa,xb),max(xa,xb),A('drum')),cylx(ROD_S/2,XM+sg*mv.PEND,XM+sg*12,y+mover.RPIN*cos(a),z+mover.RPIN*sin(a),A('drum'))))
        xml='''<mujoco><compiler angle="degree" inertiafromgeom="false" boundmass="0.001" boundinertia="0.001"/><option timestep="%g" gravity="0 0 -0.00981" integrator="implicitfast" cone="elliptic" impratio="5" iterations="60" tolerance="1e-9"><flag multiccd="enable"/></option>
<size memory="60M"/><default><geom solref="%g 1" solimp="0.95 0.99 0.02" margin="0" condim="3"/><joint solreflimit="%g 1" solimplimit="0.95 0.99 0.02" solreffriction="%g 1"/></default><asset>%s</asset><worldbody>%s</worldbody></mujoco>'''%(dt,2.2*dt,2.2*dt,2.2*dt,''.join(X.mesh),''.join(w))
        i=0
        while '_@"' in xml: xml=xml.replace('_@"','_n%d"'%i,1); i+=1
        s.xml=xml; s.m=m=mj.MjModel.from_xml_string(xml); s.d=mj.MjData(m); s.adr={mj.mj_id2name(m,mj.mjtObj.mjOBJ_JOINT,j):(m.jnt_qposadr[j],m.jnt_dofadr[j],j) for j in range(m.njnt)}
        s.gn=[mj.mj_id2name(m,mj.mjtObj.mjOBJ_GEOM,i) or '' for i in range(m.ngeom)]; s.con=(m.geom_contype.copy(),m.geom_conaffinity.copy()); s.Lq=np.array([s.adr[k][0] for k in s.levers]); s.Lv=np.array([s.adr[k][1] for k in s.levers])
        s.gfric=gate_fric; m.dof_frictionloss[[s.adr['GP'][1],s.adr['GF'][1]]]=gate_fric; m.dof_damping[[s.adr['GP'][1],s.adr['GF'][1]]]=.02; m.dof_damping[s.adr['K'][1]]=5.; m.dof_frictionloss[s.adr['K'][1]]=mu*.1*4
        s.d.qpos[s.adr['K'][0]]=radians(pg.KOUT); s.d.qpos[s.adr['GP'][0]]=s.d.qpos[s.adr['GF'][0]]=s_off;          # the gate rests on the slider at the start
        s.phi=0.; s.turn=0; s.keqa=120.; s.back=.25; s.log=[]; s.kick=0.
    def q(s,k): return s.d.qpos[s.adr[k][0]]
    def set_symbols(s,st,tape,at=None):
        """st=(S1,S2), tape = string placed from the head cell on"""
        V={'0':-1,'_':0,'1':1}; at=s.head0 if at is None else at
        for k,c in zip(('S1','S2'),st): s.d.qpos[s.adr[k][0]]=radians(TH*V[c])
        for i,c in enumerate(tape): s.d.qpos[s.adr['T%d'%(at-i)][0]]=radians(TH*V[c])      # reading direction = towards -y (right hand side for the person at the crank)
    def rule(s,r):
        """switch on the keys of a rule (None = blank bar). Only teeth and write keys are switched: the frame of a test key stays in every lane, also where a real bar has no key. That makes the tests a little harder than reality"""
        V={'0':-1,'_':0,'1':1,'L':-1,'R':1}; on=set()
        if r:
            for ln,v in zip(('S1','S2','T'),r[:3]):
                if v!='.':
                    al=[V[c] for c in v]; on|={'t_%s_%d'%(ln,p) for p in(-1,0,1) if p not in al}
            for ln,v in zip(('S1','S2','T','M'),r[3:7]):
                if v!='.': on.add('w_%s_%d'%(ln,V[v]))
        for i,n in enumerate(s.gn):
            if n[:2] in('t_','w_'):
                k='_'.join(n.split('_')[:3]); a=k in on; s.m.geom_contype[i]=s.con[0][i] if a else 0; s.m.geom_conaffinity[i]=s.con[1][i] if a else 0
        dv=s.adr['B'][0]; o=s.rng.uniform(-1,1,3)*s.play*np.array([.4,.25,.2]); s.d.qpos[dv:dv+7]=[o[0],s.dy+o[1],s.s_off+o[2],1,0,0,0]; s.d.qvel[s.adr['B'][1]:s.adr['B'][1]+6]=0
        for k in s.adr:
            if k[0]=='F': s.d.qpos[s.adr[k][0]]=0; s.d.qvel[s.adr[k][1]]=0
    def drive(s):
        m,d=s.m,s.d; w=360*s.rps/1000.; f=s.phi; S0=float(cams.slider(f)); S1=float(cams.slider(f+.05)); a=s.adr['S']; d.qpos[a[0]]=-S0+s.s_off; d.qvel[a[1]]=-(S1-S0)/.05*w; s.ds=(S1-S0)/radians(.05)
        for k,sg in(('D1',-1),('D2',1)): a=s.adr[k]; d.qpos[a[0]]=sg*radians(f+360*s.turn); d.qvel[a[1]]=sg*radians(w)
        # detents and their friction
        th=d.qpos[s.Lq]; T,F=detent(th,KS*s.kdet); d.qfrc_applied[s.Lv]=T; m.dof_frictionloss[s.Lv]=s.mu*.6*F*R2+s.mu*F*2.
        # closing groove on the move rocker
        lo,hi=kin.m_limits(f); j=s.adr['M'][2]; m.jnt_range[j]=(radians(max(lo,-TH-1.5)),radians(min(hi,TH+1.5)))
        # equaliser shaft between the gate plates (stiffness, backlash)
        a,b=s.adr['GP'],s.adr['GF']; e=d.qpos[a[0]]-d.qpos[b[0]]; F=-s.keqa*(e-np.clip(e,-s.back,s.back))-.3*(d.qvel[a[1]]-d.qvel[b[1]]); d.qfrc_applied[a[1]]=F; d.qfrc_applied[b[1]]=-F; s.Feq=F
        # star <-> tape: play of the gear on the square sleeve (.60) and of the rack (.24), measured in loads.py; tooth stiffness
        a,b=s.adr['sr'],s.adr['tape']; r=8*5/pi; e=d.qpos[b[0]]+r*d.qpos[a[0]]; F=-60*(e-np.clip(e,-s.tplay,s.tplay))-.5*(d.qvel[b[1]]+r*d.qvel[a[1]]); d.qfrc_applied[b[1]]=F; d.qfrc_applied[a[1]]=F*r; s.Ftape=F
    def step(s):
        s.drive(); mj.mj_step(s.m,s.d); s.phi+=360*s.rps/1000.*s.dt
        if s.phi>=360: s.phi-=360; s.turn+=1
    def forces(s): d=s.d; return dict(S=d.qfrc_constraint[s.adr['S'][1]],D1=d.qfrc_constraint[s.adr['D1'][1]],D2=d.qfrc_constraint[s.adr['D2'][1]])
    def read(s,nm): return '0_1'[int(np.clip(round(degrees(s.q(nm))/TH),-1,1))+1]
    def head(s): return s.head0-int(round(s.q('tape')/20.))
    def tape(s): return ''.join(s.read('T%d'%i) for i in reversed(range(s.n)))
    def pos(s): return s.n-1-s.head()
