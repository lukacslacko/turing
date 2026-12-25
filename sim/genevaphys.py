"""genevaphys.py : physics of the belt's 8-slot Geneva alone, real outlines. The wheel hangs on a loose journal (radial play R, contact with friction), carries the
belt's inertia, a friction load and (last number, N mm) the torque of a belt that is heavier on one side; the driver turns at the given speed. Looks for wedging: forces at pin and lock disc averaged over 2 ms."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from phys import *
import p_drive as dr, belt
from multiprocessing import Pool
def run(a,watch=None):
    mu,rps,R,load,side,seed=a; X=XML(); dt=.05; g='friction="%.3f 0.005 0.0001"'%mu; rp,rw,lock,depth=dr.geneva_geom(); G0=radians(dr.G_PIN0)
    W=mov(dr.geneva_wheel(),YD,ZD); LK=mov(rot(dr.geneva_lock(),dr.G_PIN0),YG,ZG); c=lambda t,b: 'contype="%d" conaffinity="%d" %s'%(t,b,g); w=[]
    Rj=12.; n=40; w.append(''.join('<geom type="box" pos="3 %.4f %.4f" size="3 1.5 1" euler="%.4f 0 0" %s/>'%(YD+(Rj+1)*cos(t),ZD+(Rj+1)*sin(t),degrees(t)-90,c(4,8)) for t in np.linspace(0,2*pi,n,endpoint=False)))
    I=960*belt.RP**2 if hasattr(belt,'RP') else 960*46.**2
    w.append('<body name="W">%s<joint name="wy" type="slide" axis="0 1 0"/><joint name="wz" type="slide" axis="0 0 1"/><joint name="wr" type="hinge" axis="1 0 0" pos="0 %.4f %.4f" frictionloss="%.2f"/>%s%s</body>'%(inert(400,(3,YD,ZD),(I,I,I)),YD,ZD,load,X.area(W,'yz',0,6,c(1,2)),'<geom type="cylinder" fromto="0 %.4f %.4f 6 %.4f %.4f" size="%.4f" %s/>'%(YD,ZD,YD,ZD,Rj-R,c(8,4))))
    w.append('<body name="D">%s<joint name="D" type="hinge" axis="1 0 0" pos="0 %.4f %.4f"/>%s%s</body>'%(inert(1e5,(0,YG,ZG),(1e9,1e9,1e9)),YG,ZG,X.area(LK,'yz',0,6,c(2,1)),cylx(dr.GP/2,0,6,YG+rp*cos(G0),ZG+rp*sin(G0),c(2,1))))
    xml='''<mujoco><compiler angle="degree" inertiafromgeom="false" boundmass="0.001" boundinertia="0.001"/><option timestep="%g" gravity="0 0 -0.00981" integrator="implicitfast" cone="elliptic" impratio="5" iterations="60" tolerance="1e-9"/><size memory="40M"/><default><geom solref="%g 1" solimp="0.95 0.99 0.02" margin="0" condim="3"/><joint solreffriction="%g 1"/></default><asset>%s</asset><worldbody>%s</worldbody></mujoco>'''%(dt,2.2*dt,2.2*dt,''.join(X.mesh),''.join(w))
    m=mj.MjModel.from_xml_string(xml); d=mj.MjData(m); A={mj.mj_id2name(m,mj.mjtObj.mjOBJ_JOINT,j):(m.jnt_qposadr[j],m.jnt_dofadr[j]) for j in range(m.njnt)}
    om=2*pi*rps/1000; phi=radians(T0); td=0; pk=(0,0); al=dt/2; tl=0; k=0; f=np.zeros(6); th0=radians(dr.geneva_wheel_angle(0)); sg=0; err=[]; fr=0; frp=0
    d.qpos[A['wr'][0]]=radians(dr.geneva_wheel_angle(T0)); d.qpos[A['D'][0]]=-phi
    while phi<radians(T0+360):
        d.qpos[A['D'][0]]=-phi; d.qvel[A['D'][1]]=-om; d.qfrc_applied[A['wy'][1]]=side[0]; d.qfrc_applied[A['wz'][1]]=side[1]; d.qfrc_applied[A['wr'][1]]=seed; mj.mj_step(m,d); phi+=om*dt; k+=1
        td+=al*(d.qfrc_constraint[A['D'][1]]-td); fr=max(abs(d.qpos[A['wy'][0]]),abs(d.qpos[A['wz'][0]]))
        if k>200 and abs(td)>pk[0]: pk=(abs(td),degrees(phi))
        ph=degrees(phi)
        if watch and watch[0]<ph<watch[1] and k%int(.5/degrees(om*dt)+1)==0:
            o=[]
            for i in range(d.ncon):
                q=d.contact[i]; mj.mj_contactForce(m,d,i,f); nm=lambda g_: {4:'journal',8:'journal'}.get(int(m.geom_contype[g_]),'wheel' if m.geom_contype[g_]==1 else 'pin' if m.geom_type[g_]==5 else 'lock')
                if abs(f[0])>.3: F=q.frame.reshape(3,3).T@f[:3]; o.append((nm(q.geom1)+'>'+nm(q.geom2),[round(float(x),1) for x in q.pos[1:]],[round(float(x),1) for x in F[1:]]))
            print('phi %.1f wheel ahead %.2f off (%.2f %.2f) torque %.0f'%(ph,degrees(d.qpos[A['wr'][0]])-dr.geneva_wheel_angle(ph),d.qpos[A['wy'][0]],d.qpos[A['wz'][0]],td),o)
        if k%200==0: err.append((ph,degrees(d.qpos[A['wr'][0]])-dr.geneva_wheel_angle(ph)))
    e=[x for p,x in err if p>T0+20]
    return a,round(pk[0]),round(pk[1]),round(min(e),2),round(max(e),2)
T0=100.
if __name__=='__main__':
    J=[(mu,rps,R,load,s,0) for mu in(.2,.45,.65) for rps in(.3,1.,1.5) for R in(.2,.4,.55) for load in(60.,300.) for s in((0,0),(6,0),(-6,0),(0,-8))]; bad=[]; T={}
    with Pool(10) as p:
        for r in p.imap_unordered(run,J,chunksize=2): T.setdefault((r[0][1],r[0][3]),[]).append(r)
    for k in sorted(T): v=sorted(T[k],key=lambda r:-r[1]); print('%.1f turns/s, belt load %d Nmm: driver torque peak median %d, highest'%(*k,np.median([r[1] for r in v])),[(r[1],'at %d'%r[2],'mu %.2f play %.2f side %s'%(r[0][0],r[0][2],r[0][4])) for r in v[:3]],'angle error %.2f..%.2f'%(min(r[3] for r in v),max(r[4] for r in v)))
