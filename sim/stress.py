"""Stress of the loaded parts with the voxel solver. Loads = highest filtered force of the physics runs x 1.5. Coordinates = print pose of each part."""
import sys,json,time,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim'); sys.path.insert(0,ROOT+'/cad')
from fe import *; from params import *; from solid import *
import p_gate as pg, p_drive as dr, p_belt as pb, p_mover as mv, p_cell as pc, p_bell as bl, belt, mover
from multiprocessing import Pool
R=lambda p,x=0,y=0: np.hypot(p[:,0]-x,p[:,1]-y)
def c_hook():
    s=pg.hook(); zt=LUG_[0]-LOST; return s,.8,(lambda p:R(p,*pg.KP)<4.6),[(lambda p:(p[:,0]<pg.LUG[2])&(p[:,0]>pg.TOE)&(np.abs(p[:,1]-zt)<.7),(0,-30.,0))],'30 N on the toe'
LUG_=pg.LUG
def c_slider():
    s=pg.slider(); return s,1.,(lambda p:R(p,0,ZC-R0)<3.4),[(lambda p:(p[:,0]>pg.TOE)&(np.abs(p[:,1]-pg.LUG[0])<.7),(0,30.,0))],'30 N on the lug'
def c_gate():
    s=pg.gate_plate('P'); return s,1.3,(lambda p:(p[:,2]>GATE_T+GATE_GAP+4)),[(lambda p:R(p,*pg.KP)<5.2,(0,-30.,0))],'30 N at the hook pivot'
def c_sprI():
    s=dr.sprocket_I(); v=belt.sprocket_sym('I').bounds; return s,.7,(lambda p:np.hypot(p[:,0],p[:,1])<7.6),[(lambda p:(p[:,2]<2.3)&(np.abs(np.hypot(p[:,0],p[:,1])-(TIP_I-1.5))<.8)&(p[:,0]>0)&(p[:,1]>0)&(p[:,1]>p[:,0]),(25.,-25.,0))],'35 N on one tooth'
TIP_I=float(np.hypot(*np.array(belt.sprocket_sym('I').exterior.coords).T).max())
def c_pin():
    s=pb.link_I(); t=IPL[1]-IPL[0]; return s,.4,(lambda p:(p[:,2]<.3)&(p[:,0]<6)),[(lambda p:(R(p,P/2)<2.2)&(p[:,2]>t+.4)&(p[:,2]<t+3.4),(35.,0,0))],'35 N chain pull on one pin (across the layers)'
def c_linkO():
    s=pb.link_O(); return s,.5,(lambda p:(R(p,-P/2)<2.6)&(p[:,0]<-P/2)),[(lambda p:(R(p,P/2)<2.6)&(p[:,0]>P/2),(35.,0,0))],'35 N chain pull'
def c_geneva():
    s=dr.geneva_part(); rp,rw,lock,depth=dr.geneva_geom(); a=dr.direction('DR','G')+22.5-dr.DR_REST; u=(cos(radians(a)),sin(radians(a))); n=(-u[1],u[0])
    return s,.9,(lambda p:np.hypot(p[:,0],p[:,1])<7.6),[(lambda p:(np.abs(p[:,0]*u[0]+p[:,1]*u[1]-rw+4)<1.6)&(np.abs(p[:,0]*n[0]+p[:,1]*n[1]-GP_)<.8),(20*n[0],20*n[1],0))],'20 N at the end of a slot (pin entry)'
GP_=dr.GP/2+.4
def c_star():
    s=mv.star_part(); a=radians(45); u=(cos(a),sin(a)); n=(-u[1],u[0]); return s,.5,(lambda p:p[:,2]>30.),[(lambda p:(p[:,2]<4.1)&(np.abs(p[:,0]*u[0]+p[:,1]*u[1]-mover.RSTAR+3.2)<.9)&(np.abs(p[:,0]*n[0]+p[:,1]*n[1]-mover.PD/2-mover.PCL)<.6),(15*n[0],15*n[1],0))],'15 N at the end of a horn (pin entry)'
def c_crank():
    s=dr.crank_arm(); b=s.bounding_box(); return s,1.4,(lambda p:np.hypot(p[:,0],p[:,1])<8.6),[(lambda p:np.hypot(p[:,0],p[:,1]-dr.CRK)<5.,(50.,0,0))],'50 N by hand'
def c_lever():
    s=mv.lever_solid(); return s,.6,(lambda p:R(p)<2.6),[(lambda p:(p[:,1]>L)&(p[:,2]<8),(8.,-12.,0))],'12 N down, 8 N sideways on the tip'
def c_key():
    """test key: block pushed away by the bevel"""
    s=pb.test_key3(pb.TESTS['1'],'1'); return s,.4,(lambda p:p[:,1]>-2.2),[(lambda p:(p[:,1]<-KEY_T+4.)&(p[:,2]>5.),(0,0,-1.))],'1 N on the teeth (flexing strips)'
def c_strip():
    s=pc.strip(1); return s,.27,(lambda p:(p[:,1]<-15.)|(np.abs(p[:,0])>6.5)),[(lambda p:R(p)<2.6,(0,0,1.))],'1 N on the ball (sprung tongue)'
def c_hammer():
    s=bl.hammer(); return s,.4,(lambda p:R(p)<3.),[(lambda p:R(p,*bl._r((-bl.LH,0)))<5.2,(0,1.,0))],'1 N on the head'
CASES=dict(hook=c_hook,slider=c_slider,gate=c_gate,tooth=c_sprI,link_pin=c_pin,link_O=c_linkO,geneva=c_geneva,star=c_star,crank_arm=c_crank,lever=c_lever,test_key=c_key,ball_strip=c_strip,hammer=c_hammer)
FLEX=dict(test_key=2.7,ball_strip=1.25,hammer=.8)                             # parts that are bent to a given travel
def run(n):
    s,h,fx,ld,txt=CASES[n](); r=solve(s,h,fx,ld,verbose=False); i=int(r['vm'].argmax()); m=np.zeros(len(r['P']),bool)
    for q,_ in ld: m|=q(r['P'])
    d=float(np.linalg.norm(r['U'][m].mean(0))); srt=np.sort(r['vm']); pk=float(srt[-max(3,len(srt)//4000)]); out=dict(part=n,load=txt,stress=pk,move=d,at=[round(float(x),1) for x in r['C'][i]],h=h,cells=len(r['vm']))
    if n in FLEX: k=FLEX[n]/d; out.update(travel=FLEX[n],force=sum(np.linalg.norm(f) for _,f in ld)*k,strain=pk*k/E0*100,stress=pk*k)
    return out
if __name__=='__main__':
    names=sys.argv[1:] or list(CASES); t=time.time()
    with Pool(6) as p: Q=p.map(run,names,chunksize=1)
    for q in Q: print('%-11s %-48s stress %5.1f MPa  moves %.3f mm at %s (h %.2f, %d cells)%s'%(q['part'],q['load'],q['stress'],q['move'],q['at'],q['h'],q['cells'],'  -> %.2f mm travel: %.2f N, %.2f %% strain'%(q['travel'],q['force'],q['strain']) if 'travel' in q else ''))
    print('%.0f s'%(time.time()-t))
    if len(names)==len(CASES): json.dump(Q,open(ROOT+'/sim/results/stress.json','w'),indent=1)
