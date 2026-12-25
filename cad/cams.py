"""Slider cam (groove cam), timeline and motion laws. REV E.
Everything is drawn in the (y,z) plane seen from +x: y right, z up. The crank turns by +phi (counter-clockwise here,
clockwise for the person at the crank, who stands on the -x side)."""
from params import *; from shapes import *
import numpy as np
T=dict(f0=2.,f1=118.,l0=127.,l1=216.,belt=288.,star=288.,re0=354.,re1=416.)
FALL=(12.8,50.,.56)      # depth reached by gravity, angle it takes, where braking starts (fraction of the rest)
def _profile():
    """fall: constant acceleration (kind to gravity), then constant speed, then even braking. returns angle (0..1), travel (0..1)"""
    n=4000; u=np.linspace(0,1,n+1)
    def make(a,b):       # speed-up share a, braking share b, both with eased corners
        ss=lambda x:np.clip(x,0,1)
        v=np.where(u<a,u/a,1.)*np.where(u>1-b,(1-u)/b,1.)
        k=int(.035*n); w=np.hanning(2*k+1); w/=w.sum(); e=np.r_[np.zeros(k),v,np.zeros(k)]; v=np.convolve(e,w,'valid')
        v=np.clip(v-np.linspace(v[0],v[-1],n+1),0,None); s=np.r_[0,np.cumsum((v[1:]+v[:-1])/2)]; return s/s[-1]
    return u,make(.50,.28),make(.32,.36)
_U,_SF,_SL=_profile()
def wrap(a): return np.mod(np.asarray(a,float),360)
def slider(a):
    a=wrap(a); f=np.interp((a-T['f0'])/(T['f1']-T['f0']),_U,_SF); l=np.interp((a-T['l0'])/(T['l1']-T['l0']),_U,_SL); return SDIP*(f-l)
def gate_match(a,touch=12.8):
    """gate depth on a match: falls with the slider, waits for the lost motion where the first key meets a lever, then is pulled"""
    a=wrap(a); s=slider(a); down=np.where(s<touch,s,np.maximum(touch,s-LOST)); up=np.minimum(s,DIP); return np.where(a<(T['f1']+T['l0'])/2,down,up)
def gate_miss(a,stop=3.9): return np.minimum(slider(a),stop)
def pitch(n=1440):
    f=np.arange(n)*360/n; r=R0+slider(f); t=np.radians(-90-f); return np.c_[r*np.cos(t),r*np.sin(t)]
DISC_R=R0+SDIP+CR+.2+3.4
def groove_ring(clear=.2):
    p=Polygon(pitch()); return p.buffer(CR+clear,quad_segs=32).difference(p.buffer(-CR-clear,quad_segs=32))
def disc_profile(): return circ(DISC_R,n=240)
if __name__=='__main__':
    f=np.arange(0,360,.25); s=slider(f); v=np.gradient(s,np.radians(.25)); a=np.gradient(v,np.radians(.25)); r=R0+s
    pa=np.degrees(np.arctan(np.abs(v)/r)); i=pa.argmax()
    print('stroke %.1f, max pressure angle %.1f at crank %.0f (depth %.1f), max ds/dphi %.1f mm/rad'%(s.max(),pa[i],f[i],s[i],np.abs(v).max()))
    push=(f<112)&(s>12.8); print('pressure angle while pushing keys %.1f .. %.1f'%(pa[push].max(),pa[push].min()))
    g=(f<112)&(s<13); print('depth 5.3 at crank %.1f, 11.8 at %.1f, 12.8 at %.1f'%tuple(np.interp(x,s[f<112],f[f<112]) for x in(5.3,11.8,12.8)))
    lift=f>T['l0']; print('on the way up: 11.8 at %.1f, 5.3 at %.1f, 4 at %.1f'%tuple(np.interp(-x,-s[lift],f[lift]) for x in(11.8,5.3,4)))
    for rps in(.5,1,1.5,2): print('  %.1f turns/s: gate must fall with %.2f m/s2'%(rps,a[g].max()*(2*pi*rps)**2/1000))
    G=groove_ring(); print('groove parts',len(getattr(G,'geoms',[G])),'inner wall smallest radius %.1f'%min(hypot(*c) for c in list(G.interiors[0].coords)),'disc radius %.1f'%DISC_R)
    play=[]                                                         # radial play of the roller
    W=disc_profile().difference(G)
    for x in range(0,360,3):
        w=rot(W,x); z=-(R0+float(slider(x))); ok=[q for q in np.arange(-.8,.81,.05) if circ(CR,0,z+q).distance(w)>1e-6]; play.append((min(ok),max(ok)))
    p=np.array(play); print('roller play down %.2f..%.2f up %.2f..%.2f'%(p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max()))
    import sys
    if len(sys.argv)>1:
        from plot2d import *
        F,ax=fig(17,7,1,2); ax[0].plot(f,s,label='slider'); ax[0].plot(f,gate_match(f),label='gate, match'); ax[0].plot(f,gate_miss(f),label='gate, miss'); ax[0].legend(); ax[0].grid()
        add(ax[1],W,'#fc5'); add(ax[1],circ(CR,0,-R0),'#444'); ax[1].set_aspect('equal'); ax[1].autoscale_view(); F.savefig(sys.argv[1],dpi=80)
