"""beltpeak.py "mu=.6,gate=-.7,..." limit [n steps] : contacts at the moment the drive torque first exceeds the limit"""
from beltphys import *
b=Belt(**eval('dict('+sys.argv[1]+')')); lim=float(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 8; shots=int(sys.argv[4]) if len(sys.argv)>4 else 2
for _ in range(int(60/b.dt)): b.step(True)
al=b.dt/2; tq=0; n=0; nm=lambda g: mj.mj_id2name(b.m,mj.mjtObj.mjOBJ_BODY,b.m.geom_bodyid[g]) or 'plate'; last=-9; kind={v:k for k,v in B2.items()}
for k_ in range(N):
    b.phi=213.; b.turn=k_; last=-9
    while b.phi<362 and n<shots:
        b.step(); tq+=al*(b.d.qfrc_constraint[b.a['DR'][1]]-tq)
        if -tq>lim and b.phi>215 and b.phi-last>1.2:
            last=b.phi; n+=1; F=[]; f=np.zeros(6)
            for i in range(b.d.ncon):
                k=b.d.contact[i]; mj.mj_contactForce(b.m,b.d,i,f)
                if f[0]>.6: F.append((round(float(f[0]),1),nm(k.geom1),nm(k.geom2),kind.get(int(b.m.geom_contype[k.geom1])),kind.get(int(b.m.geom_contype[k.geom2])),'pos',[round(float(k.pos[1]),1),round(float(k.pos[2])-ZD,1)],'n',[round(float(x),2) for x in k.frame[1:3]],'pen',round(-k.dist,3)))
            print('step %d phi %.1f adv %.2f torque %.0f'%(k_,b.phi,kin.adv(b.phi),-tq),'contacts',b.d.ncon); [print('   ',*x) for x in sorted(F,reverse=True)[:12]]
            print('    hinge stretch:',{i:round(float(b.d.ten_length[i]),2) for i in range(NBAR) if b.d.ten_length[i]>.22})
    for _ in range(int(30/b.dt)): b.step(True)
    if n>=shots: break
