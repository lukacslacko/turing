"""starphys.py : physics of the tape mover's 4-slot star against one lock drum, real outlines (same idea as genevaphys.py). The star hangs loosely on its 5 mm rod (radial play R,
contact with friction), carries the tape (inertia, friction load) and may be pushed by a tilted table (tq, N mm). fat = mm added to every printed outline."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from phys import *
import mover
from multiprocessing import Pool
def run(a):
    mu,rps,R,load,side,tq,fat=a; X=XML(); dt=.05; g='friction="%.3f 0.005 0.0001"'%mu; CT=mover.CT; rp=mover.RPIN
    ST=mover.star().buffer(fat); LK=mov(mover.drum().buffer(fat),-CT,0); c=lambda t,b: 'contype="%d" conaffinity="%d" %s'%(t,b,g); w=[]; n=30; Rj=2.5+R         # drum at the left, its pin points to the star at phi = 288
    w.append(cylx(2.5,-2,6,0,0,c(4,8))); I=37000.
    w.append('<body name="W">%s<joint name="wy" type="slide" axis="0 1 0"/><joint name="wz" type="slide" axis="0 0 1"/><joint name="wr" type="hinge" axis="1 0 0" frictionloss="%.2f"/>%s%s</body>'%(inert(60,(3,0,0),(I,I,I)),load,X.area(ST,'yz',0,4,c(1,2)),''.join('<geom type="box" pos="2 %.4f %.4f" size="2 1 .35" euler="%.4f 0 0" %s/>'%((Rj+1)*cos(t),(Rj+1)*sin(t),degrees(t),c(8,4)) for t in np.linspace(0,2*pi,n,endpoint=False))))
    w.append('<body name="D">%s<joint name="D" type="hinge" axis="1 0 0" pos="0 %.4f 0"/>%s%s</body>'%(inert(1e5,(0,-CT,0),(1e9,1e9,1e9)),-CT,X.area(LK,'yz',0,4,c(2,1)),cylx(mover.PD/2,0,4,-CT+rp,0,c(2,1))))
    xml='''<mujoco><compiler angle="degree" inertiafromgeom="false" boundmass="0.001" boundinertia="0.001"/><option timestep="%g" gravity="0 0 -0.00981" integrator="implicitfast" cone="elliptic" impratio="5" iterations="60" tolerance="1e-9"/><size memory="40M"/><default><geom solref="%g 1" solimp="0.95 0.99 0.02" margin="0" condim="3"/><joint solreffriction="%g 1"/></default><asset>%s</asset><worldbody>%s</worldbody></mujoco>'''%(dt,2.2*dt,2.2*dt,''.join(X.mesh),''.join(w))
    m=mj.MjModel.from_xml_string(xml); d=mj.MjData(m); A={mj.mj_id2name(m,mj.mjtObj.mjOBJ_JOINT,j):(m.jnt_qposadr[j],m.jnt_dofadr[j]) for j in range(m.njnt)}
    om=2*pi*rps/1000; ph=-75.; td=0; pk=(0,0); al=dt/2; k=0; err=[]
    ideal=lambda x: -(float(mover.star_angle(x))+45.)                      # drum turns by +x, star by minus
    while ph<75:
        d.qpos[A['D'][0]]=radians(ph); d.qvel[A['D'][1]]=om; d.qfrc_applied[A['wy'][1]]=side[0]; d.qfrc_applied[A['wz'][1]]=side[1]; d.qfrc_applied[A['wr'][1]]=tq; mj.mj_step(m,d); ph+=degrees(om*dt); k+=1
        td+=al*(d.qfrc_constraint[A['D'][1]]-td)
        if k>200 and abs(td)>pk[0]: pk=(abs(td),ph)
        if k%100==0 and ph>-65: err.append(degrees(d.qpos[A['wr'][0]])-ideal(ph))
    return a,round(pk[0]),round(pk[1]),round(min(err),2),round(max(err),2)
if __name__=='__main__':
    fr='tape 2.2 N x mu x 12.7 mm; a table tilted by 10 deg pushes with 5 N mm'; J=[(mu,rps,R,k*mu*28,s,tq,fat) for fat in(0.,.1,-.1) for mu in(.2,.4,.6) for rps in(.3,1.3) for R in(.1,.2,.3) for k in(.6,1.2) for tq in(-6.,6.) for s in((0,0),(2,0),(-2,0),(0,2),(0,-2))]; T={}; print(len(J),'runs')
    with Pool(10) as p:
        for r in p.imap_unordered(run,J,chunksize=4): T.setdefault((r[0][6],r[0][0]),[]).append(r)
    for k in sorted(T): v=sorted(T[k],key=lambda r:-r[1]); print('outlines %+.2f mm, mu %.2f'%k,'over 1500: %d of %d'%(sum(r[1]>1500 for r in v),len(v)),'drum torque peaks',[(r[1],r[2]) for r in v[:5]],'median',v[len(v)//2][1],'star angle error %.2f..%.2f'%(min(r[3] for r in v),max(r[4] for r in v)),[r[0] for r in v if r[1]>1500][:2])
