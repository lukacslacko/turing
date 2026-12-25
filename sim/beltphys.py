"""Physics of the belt in the (y,z) plane: 24 links with loose hinges (0.15 mm radial play), loose bars, groove, gate channel with a height
error, sprockets. The drive drum follows the Geneva law; everything else moves by contact. One side carries half of the bars' weight.
Contacts are spheres on boxes / convex pieces (robust): pins = spheres r2, studs = 8 corner and edge spheres, link notches = spheres on the flanks."""
import sys,time,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim'); import os
from phys import *
from shapely.geometry.polygon import orient
import belt
import p_belt as pb, p_frame as fr
from multiprocessing import Pool
B2=dict(ball=1,wall=2,stud=4,slot=8,endI=16,toothI=32,endO=64,toothO=128,neck=256)
def cb(k):
    P=(('ball','wall'),('stud','wall'),('neck','slot'),('endI','toothI'),('endO','toothO')); return 'contype="%d" conaffinity="%d"'%(B2[k],sum(B2[b] for a,b in P if a==k)+sum(B2[a] for a,b in P if b==k))
def wallboxes(g,attr,keep=lambda x,y: True,t=1.5):
    out=[]
    for q in getattr(g,'geoms',[g]):
        q=orient(q.simplify(.015))
        for r in [q.exterior]+list(q.interiors):
            c=np.array(r.coords)
            for a,b in zip(c[:-1],c[1:]):
                m=(a+b)/2; l=np.hypot(*(b-a))
                if l<1e-3 or not keep(*m): continue
                n=np.array([-(b-a)[1],(b-a)[0]])/l; p=m+n*t/2; out.append('<geom type="box" pos="3 %.4f %.4f" size="3 %.4f %.4f" euler="%.4f 0 0" %s/>'%(*p,l/2,t/2,degrees(atan2(b[1]-a[1],b[0]-a[0])),attr))
    return ''.join(out)
EYE_=belt.EYE
def cap2(r,p,q,attr): return '<geom type="capsule" size="%.3f" fromto="3 %.4f %.4f 3 %.4f %.4f" %s/>'%(r,p.x,p.y,q.x,q.y,attr)
SPK={k:belt.sprocket_sym(k) for k in 'IO'}
def sph(r,p,attr): return '<geom type="sphere" size="%.3f" pos="3 %.4f %.4f" %s/>'%(r,p.x,p.y,attr)
class Belt:
    def __init__(s,mu=.45,rps=1.,dt=.05,gate=0.,load=1.,hole=0.,seed=0,err=0.,drag=None):
        rng=np.random.default_rng(seed)
        X=XML(); g='friction="%.3f 0.005 0.0001"'%mu; A=lambda k,e='': '%s %s %s'%(cb(k),g,e); w=[]; ten=[]; s.mu,s.rps,s.dt=mu,rps,dt; Pt=lambda u,v: circ(.1,u,v).centroid
        near=lambda y,z: abs(np.hypot(max(abs(y)-YD,0),z-ZD)-RP)<8.5
        w.append(wallboxes(fr.groove_layer(),A('wall'),near))
        c=CHAN; g_=GROOVE/2; lips=[poly((-c,g_+1),(-c+CHF,g_),(c-CHF,g_),(c,g_+1),(c,7.2),(-c,7.2)),poly((-c,-g_-1),(-c+CHF,-g_),(c-CHF,-g_),(c,-g_-1),(c,-7.2),(-c,-7.2))]
        for q in lips: w.append(wallboxes(mov(q,0,ZH+gate),A('wall')))
        P0=belt.poses(0.)
        for i in range(NBAR):
            y,z,t=P0[i]; k='IO'[i%2]; q=lambda G: belt.place(G,(y,z+ZD,t)); pt=lambda u,v: q(circ(.1,u,v)).centroid
            h=cap2(.6,pt(-8.092,belt.VIN+.6),pt(8.092,belt.VIN+.6),A('end'+k))+''.join(cap2(.6,pt(e*8.092,belt.VIN+.6),pt(e*10.23,-2.6),A('end'+k))+sph(EYE_,pt(e*P/2,0),A('end'+k)) for e in(-1,1))
            for sg in(-1,1):
                a=q(rect(sg*belt.SLOT_U,-2.2,sg*(belt.SLOT_U+2.4),LEG-2)); cen=a.centroid; h+='<geom type="box" pos="3 %.4f %.4f" size="3 1.2 %.4f" euler="%.4f 0 0" %s/>'%(cen.x,cen.y,(LEG+.2)/2,t,A('slot'))
            dp=rng.normal(0,err) if err else 0.                                  # printed pitch of this link is off by dp
            for jn,u in((i,-P/2-dp/2),((i+1)%NBAR,P/2+dp/2)):
                p=q(circ(.1,u)).centroid; h+='<site name="%s%d" pos="3 %.4f %.4f"/>'%('a' if u<0 else 'b',i,p.x,p.y)
                if k=='I': h+=sph(PIN/2,p,A('ball'))
            m=4*(2.5 if k=='I' else 2.2); w.append('<body name="L%d" gravcomp="0.75">%s<joint name="Ly%d" type="slide" axis="0 1 0"/><joint name="Lz%d" type="slide" axis="0 0 1"/><joint name="La%d" type="hinge" axis="1 0 0" pos="0 %.4f %.4f"/>%s</body>'%(i,inert(m,(0,y,z+ZD),(m*180,)*3),i,i,i,y,z+ZD,h))
            ten.append('<spatial name="h%d" limited="true" range="0 %.3f"><site site="b%d"/><site site="a%d"/></spatial>'%(i,.15+hole*rng.uniform(.3,1.),i,(i+1)%NBAR))
            mb=(22.3+13)/2*load; cg=q(circ(.1,0,7.)).centroid
            st=''.join(sph(.8,q(circ(.1,sx*xx,sz*(STUD_T/2-.8))).centroid,A('stud')) for sx in(-1,1) for sz in(-1,1) for xx in(BAR_W/2-.8,1.4))+''.join(sph(.8,q(circ(.1,sx*(BAR_W/2-.8),v_)).centroid,A('neck')) for sx in(-1,1) for v_ in(-STUD_T/2+.8,2.,UNDER-.8))
            w.append('<body name="B%d">%s<joint name="By%d" type="slide" axis="0 1 0"/><joint name="Bz%d" type="slide" axis="0 0 1"/><joint name="Ba%d" type="hinge" axis="1 0 0" pos="0 %.4f %.4f"/>%s</body>'%(i,inert(mb,(0,cg.x,cg.y),(mb*90,)*3),i,i,i,y,z+ZD,st))
        for nm,yy,ang in(('DR',YD,dr.DR_REST),('ID',-YD,kin.IDLER0-belt.DRUM0)):
            w.append('<body name="%s">%s<joint name="%s" type="hinge" axis="1 0 0" pos="0 %.3f %.3f"/>%s</body>'%(nm,inert(1e6 if nm=='DR' else 60,(0,yy,ZD),(1e9,)*3 if nm=='DR' else (6000,)*3),nm,yy,ZD,''.join(wallboxes(mov(rot(SPK[k],ang),yy,ZD),A('tooth'+k),t=2.5) for k in 'IO')))
        xml='''<mujoco><compiler angle="degree" inertiafromgeom="false" boundmass="0.001" boundinertia="0.001"/><option timestep="%g" gravity="0 0 -0.00981" integrator="implicitfast" cone="elliptic" impratio="3" iterations="60" tolerance="1e-9"/>
<size memory="200M"/><default><geom solref="%g 1" solimp="0.95 0.99 0.02" margin="0" condim="3"/><tendon solreflimit="%g 1" solimplimit="0.95 0.99 0.02"/></default><asset>%s</asset><worldbody>%s</worldbody><tendon>%s</tendon></mujoco>'''%(dt,2*dt,2*dt,''.join(X.mesh),''.join(w),''.join(ten))
        s.m=m=mj.MjModel.from_xml_string(xml); s.d=mj.MjData(m); s.a={mj.mj_id2name(m,mj.mjtObj.mjOBJ_JOINT,j):(m.jnt_qposadr[j],m.jnt_dofadr[j]) for j in range(m.njnt)}
        m.dof_damping[:]=.002; m.dof_damping[s.a['ID'][1]]=1.; m.dof_frictionloss[s.a['ID'][1]]=mu*4*.8*2+(56*mu if drag is None else drag)          # axle + belt brake (spring washers)
        for i in range(NBAR): m.dof_frictionloss[s.a['La%d'%i][1]]=mu*2*.5                   # hinge friction at about 0.5 N of pull
        s.phi=213.; s.turn=0
    def step(s,hold=False):
        w=360*s.rps/1000 if not hold else 0.; f=s.phi; a0=45*kin.adv(f)+45*s.turn; a1=45*kin.adv(f+.05)+45*s.turn; j=s.a['DR']; s.d.qpos[j[0]]=radians(a0); s.d.qvel[j[1]]=radians((a1-a0)/.05*w); mj.mj_step(s.m,s.d); s.phi+=w*s.dt
    def bar(s,i): p0=belt.poses(0.)[i]; return round(p0[0]+s.d.qpos[s.a['By%d'%i][0]],2),round(p0[1]+ZD-ZH+s.d.qpos[s.a['Bz%d'%i][0]],2),round((p0[2]+degrees(s.d.qpos[s.a['Ba%d'%i][0]])+180)%360-180,1)
def run(a):
    a=dict(a); n=a.pop('n',2); t0=time.time(); tqs=[]
    b=Belt(**a); al=b.dt/2.; tq=0; mx=0; at=0; res=[]; vm=0; back=0
    for _ in range(int(60/b.dt)): b.step(True)
    s0=b.bar(0)
    for k in range(n):
        b.phi=213.; b.turn=k; mk=0.
        while b.phi<362.:
            b.step(); T=b.d.qfrc_constraint[b.a['DR'][1]]; tq+=al*(T-tq)
            if b.phi>215 and -tq>mx: mx=-tq; at=round(b.phi)
            back=max(back,tq); mk=max(mk,-tq if b.phi>215 else 0)
            if not np.isfinite(tq) or abs(b.d.qpos).max()>900: return a,'unstable',b.phi,'%.0fs'%(time.time()-t0)
        for _ in range(int(30/b.dt)): b.step(True)
        res.append(b.bar((-(k+1))%NBAR)); tqs.append(round(float(mk)))
    ys=[float(r[0]) for r in res]; return a,'torque per step',tqs,'at %s braking %.0f'%(at,back),'bar y %.2f..%.2f'%(min(ys),max(ys)),[round(v,2) for v in ys],'tilt max %.1f'%max(abs(float(r[2])) for r in res),'%.0fs'%(time.time()-t0)
if __name__=='__main__':
    if sys.argv[1]=='none': pass
    elif sys.argv[1]=='one': b=Belt(); print('geoms',b.m.ngeom,'dof',b.m.nv); print(*run(dict(n=1)))
    else:
        ex=eval('dict('+sys.argv[2]+')') if len(sys.argv)>2 else {}
        K=('mu','rps','gate','load','hole','err','seed')
        J=[dict(dict(zip(K,v),n=8),**ex) for v in((.3,1,0,1,0,0,0),(.45,1,0,1,.1,.04,1),(.6,1,0,1,.1,.04,2),(.45,1,.7,1,.1,.04,3),(.6,1,-.7,1,.1,.04,4),(.6,.5,.7,1,0,.06,5),(.45,2,0,1,.1,.04,6),(.6,1,0,1.5,.1,.04,7),(.6,2,.4,1,.15,.06,8),(.3,2,-.4,1.3,.15,.06,9))]
        if sys.argv[1]=='hard':
            K=('mu','rps','gate','load','hole','err','drag','seed'); J=[dict(dict(zip(K,v),n=5),**ex) for v in((.45,1,0,1,.2,.05,60,11),(.6,1,0,1,.2,.05,80,12),(.6,1,.7,1.5,.1,.08,80,13),(.6,1,-.7,1.5,.15,.08,80,14),(.45,1,0,1,.25,.08,30,15),(.6,2,0,1,.2,.05,60,16),(.75,1,0,1,.1,.05,50,17),(.75,1,.5,1,.2,.08,80,18),(.3,1,0,1,.25,.08,20,19),(.6,1,0,1,-.1,.03,60,20))]
        bad=0; ymin,ymax,tmax=9,-9,0
        with Pool(10) as p:
            for r in p.imap(run,J):
                print(*r,flush=True) if len(sys.argv)<4 else None
                if r[1]=='torque per step': ys=r[5]; ymin=min(ymin,*ys); ymax=max(ymax,*ys); tmax=max(tmax,*r[2]); bad+=sum(t>1500 for t in r[2])
                else: bad+=100
        print('== %s RAISE %s LAG %s SCL %s: jams %d, torque max %d, stop y %.2f..%.2f'%(sys.argv[1:],belt.RAISE,belt.LAG,belt.SCL,bad,tmax,ymin,ymax))
