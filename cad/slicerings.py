"""slicerings.py [n]: slices every plain ring part at n random places and angles (each run holds all of them), with a time limit"""
import sys,os,shutil,subprocess,time; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
from multiprocessing.pool import ThreadPool
import numpy as np, bambu, p_drive as dr, p_gate as pg
from solid import *
from params import *
R=dict(crank_spacer=dr.ring_spacer(7.2,6.2,ROD_M+.4),spacer_27=dr.ring_spacer(27.6,7.,ROD_S+.4),spacer_1=dr.ring_spacer(1.2,8.,ROD_S+.4),guide_roller=pg.guide_roller(),slider_roller=pg.slider_roller(),crank_roller=pg.crank_roller(),cam_roller=pg.cam_roller(),hook_roller=pg.hook_roller(),crank_washer=pg.crank_washer(),grip=dr.grip(),cap=pg.cap(),cap8=dr.cap8(),grip_cap=dr.grip_cap(),drum_washer=dr.drum_washer(),bushA=dr.bushing(9.2,1.4,name='A'),sleeve=dr.sleeve(20.2))
O=ROOT+'/out/tmp/rings'
def one(k):
    d='%s/%d'%(O,k); shutil.rmtree(d,ignore_errors=True); os.makedirs(d); g=np.random.default_rng(k); F=[]
    for i,(n,s) in enumerate(R.items()):
        f='%s/%s.stl'%(d,n); save_stl(s.rotate((0,0,float(g.uniform(0,360)))).translate((40+45*(i%4)+float(g.uniform(-5,5)),40+45*(i//4)+float(g.uniform(-5,5)),0)),f); F.append(f)
    c=bambu.presets(d+'/cfg',dict(wall_loops='4',sparse_infill_density='25%',sparse_infill_pattern='gyroid',top_shell_layers='4',bottom_shell_layers='4',brim_type='no_brim',elefant_foot_compensation='0.15')); t=time.time()
    a=[bambu.APP,'--load-settings',c[0]+';'+c[1],'--load-filaments',c[2],'--curr-bed-type','Textured PEI Plate','--arrange','0','--orient','0','--ensure-on-bed','--allow-newer-file','--slice','0','--debug','2','--export-3mf','x.3mf','--outputdir',d]+F
    try: r=subprocess.run(a,capture_output=True,text=True,timeout=100); s='ok' if os.path.exists(d+'/x.3mf') else 'FAILED'; v=sum('Detected' in q for q in (r.stdout+r.stderr).splitlines())
    except subprocess.TimeoutExpired: s='HANGS'; v=-1
    return k,s,v,round(time.time()-t)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 12
    with ThreadPool(6) as p: Q=p.map(one,range(n))
    print('runs',n,'parts each',len(R),'hang or fail',[q for q in Q if q[1]!='ok'],'Voronoi warnings',[q[2] for q in Q],'seconds',max(q[3] for q in Q)); shutil.rmtree(O,ignore_errors=True)
