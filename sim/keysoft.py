"""How soft are the teeth of a test key? 1 N sideways (across the belt) at the end of one tooth, real solid, voxel solver. The physics model (phys.py) uses 0.44 mm per N:
without this softness a tooth beside a lever's arm would jam it in the model, while the real tooth gives way.   keysoft.py [grid in mm, default .2485. With .4 it takes one minute, but the strips come out too thin]"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/sim',ROOT+'/cad']
from fe import *; from params import *; import p_belt as pb, cell as ce
def side(n,p,h):
    s=pb.test_key3(pb.TESTS[n],n); xt=p*ce.TX; m=lambda q:(q[:,1]<-KEY_T+2.)&(q[:,2]>TEST_Y[1]-TOOTH_Y-1.)&(np.abs(q[:,0]-xt)<TOOTH_W/2)
    r=solve(s,h,lambda q:q[:,1]>-2.2,[(m,(1.,0,0))]); u=r['U'][m(r['P'])].mean(0); st=(np.abs(r['C'][:,0])>STRIP[0]-.2)&(r['C'][:,1]>-KEY_T+3.5)&(r['C'][:,1]<-4.5); return u[0],r['vm'][st].max()/E0*100
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else .2485
    for n,p in(('01',0),('_1',-1)): u,e=side(n,p,h); print('test key %-2s, tooth %+d: %.2f mm sideways per N, strain of the strips %.2f %%, so %.2f %% per mm'%(n,p,u,e,e/u),flush=True)
