"""beltshot.py "config" step phi out.png [phi ...] : picture of the belt around the drive drum at given crank angles"""
from beltphys import *
from plot2d import *
b=Belt(**eval('dict('+sys.argv[1]+')')); N=int(sys.argv[2]); out=sys.argv[3]; ph=[float(x) for x in sys.argv[4:]]
for _ in range(int(60/b.dt)): b.step(True)
for k in range(N):
    b.phi=213.; b.turn=k
    while b.phi<362: b.step()
    for _ in range(int(30/b.dt)): b.step(True)
b.phi=213.; b.turn=N; F,ax=fig(11*len(ph),11,1,len(ph)); ax=np.atleast_1d(ax); L_={k:belt.link(k) for k in 'IO'}; P0=belt.poses(0.); f=np.zeros(6)
nm=lambda g: mj.mj_id2name(b.m,mj.mjtObj.mjOBJ_BODY,b.m.geom_bodyid[g]) or 'plate'
def moved(g,k,i,o):   # pose of body k_i : translation + rotation about its joint anchor
    y,z,t=P0[i]; q=lambda j: b.d.qpos[b.a[k+j+str(i)][0]]; return mov(rot(g,degrees(q('a')),(y,z+ZD)),q('y'),q('z'))
for a,p in zip(ax,ph):
    while b.phi<p: b.step()
    add(a,fr.groove_layer(),'#ccc',a=.5)
    for nm_,yy,an in(('DR',YD,dr.DR_REST),):
        for k,c in(('I','#e63b16'),('O','#f0a090')): add(a,mov(rot(SPK[k],an+degrees(b.d.qpos[b.a[nm_][0]])),yy,ZD),c,a=.5)
    for i in range(NBAR):
        y,z,t=P0[i]; k='IO'[i%2]; g=moved(belt.place(L_[k].intersection(rect(-20,-12,20,12)),(y,z+ZD,t)),'L',i,0)
        if g.centroid.x>YD-45 : add(a,g,'#2456e6' if k=='I' else '#999',a=.35); a.text(g.centroid.x,g.centroid.y,'L%d'%i)
        for u in(-P/2,P/2):
            if k=='I' and g.centroid.x>YD-45: add(a,moved(belt.place(circ(PIN/2,u),(y,z+ZD,t)),'L',i,0),'#000',a=.5)
        g=moved(belt.place(stud(),(y,z+ZD,t)) if False else belt.place(belt.stud(),(y,z+ZD,t)),'B',i,0)
        if g.centroid.x>YD-45: add(a,g,'#fc5',a=.6)
    for i in range(b.d.ncon):
        k=b.d.contact[i]; mj.mj_contactForce(b.m,b.d,i,f)
        if f[0]>3 and k.pos[1]>YD-45: a.annotate('',xy=(k.pos[1],k.pos[2]),xytext=(k.pos[1]-k.frame[1]*6,k.pos[2]-k.frame[2]*6),arrowprops=dict(arrowstyle='->',color='g',lw=2)); a.text(k.pos[1]-k.frame[1]*7,k.pos[2]-k.frame[2]*7,'%d'%f[0],color='g',fontsize=13)
    a.set_xlim(YD-42,YD+42); a.set_ylim(ZD-42,ZD+42); a.set_aspect('equal'); a.set_title('step %d phi %.1f adv %.2f torque %.0f'%(N,b.phi,kin.adv(b.phi),-b.d.qfrc_constraint[b.a['DR'][1]]))
F.tight_layout(); F.savefig(out,dpi=60)
