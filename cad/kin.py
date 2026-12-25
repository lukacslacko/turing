"""Motion of every group for a given crank angle. One 'turn' = dict describing what happens on this turn."""
from params import *; from solid import *; import cams, belt, mover, p_drive as dr, p_gate as pg, p_mover as mv, p_bell as bl
from p_drive import AX
import functools
A0G=dr.geneva_wheel_angle(0.)
def adv(phi): return (dr.geneva_wheel_angle(phi)-A0G)/45.
_poses={}
def poses(f):
    k=round(f,5)
    if k not in _poses: _poses[k]=belt.poses(k,True)
    return _poses[k]
@functools.lru_cache(None)
def follow(p,t):
    """lever angle against gate depth while write key t pushes a lever that starts at p (contact tracking, dx=0)"""
    from cell import lever,write_key,put
    arm=lever().intersection(rect(-20,6,20,60)); k=write_key(t); th=p*TH; D=np.arange(0,DIP+.01,.2); out=[]
    for d in D:
        kk=mov(k,0,ZU-d); 
        if kk.intersection(put(arm,th)).area>.004:
            for q in np.arange(.05,4,.05):
                if kk.intersection(put(arm,th+q)).area<=.004: th+=q; break
                if kk.intersection(put(arm,th-q)).area<=.004: th-=q; break
        n=min((-1,0,1),key=lambda s:abs(th-s*TH))
        if abs(th-n*TH)*pi/180*L<1.3 and n==t and p!=t: th=n*TH                 # the ball pulls it into the notch
        out.append(th)
    return D,np.array(out)
def lever_write(p,t,d):
    if t is None or p==t: return p*TH
    D,o=follow(p,t); return float(np.interp(d,D,o))
@functools.lru_cache(None)
def m_range(phi):
    """angles the closing groove leaves to the finger of the move rocker at crank angle phi (finger section against the turned groove)"""
    r=.5; g=rot(mv.rc_groove(),-phi); ok=[]
    for th in np.arange(-12.,12.01,.05):
        x,z=mv.RN; a=radians(th); zz=-x*sin(a)+z*cos(a)-ZS; h=mv.NOSE[0]/2/cos(a)
        if g.contains(rect(-mv.NOSE[1]/2,zz-h,mv.NOSE[1]/2,zz+h)): ok.append(th)
    return (min(ok),max(ok)) if ok else (0.,0.)
_MR=None
def m_limits(phi):
    """m_range, interpolated from a 1 deg table (kept in a file, it only changes with the groove)"""
    global _MR
    if _MR is None:
        import os,hashlib; h=hashlib.md5(repr([(round(x,3),round(y,3)) for x,y in (lambda g:(max(getattr(g,'geoms',[g]),key=lambda q:q.area)).exterior.coords)(mv.rc_groove())]+list(mv.RN)+list(mv.NOSE)).encode()).hexdigest()[:10]; f=os.path.join(os.path.dirname(__file__),'__pycache__','mrange_%s.npy'%h)
        if os.path.exists(f): _MR=np.load(f)
        else: _MR=np.array([m_range(float(p)) for p in range(361)]); np.save(f,_MR)
    p=phi%360; return float(np.interp(p,np.arange(361),_MR[:,0])),float(np.interp(p,np.arange(361),_MR[:,1]))
def clampM(th,phi):
    lo,hi=m_range(round(phi%360,3)); return max(lo,min(hi,th))
def ball_drop(th):
    """how far the detent ball is pushed down at lever angle th"""
    s=min(abs(th-k*TH) for k in(-1,0,1))*pi/180*R2
    f=s*tan(radians(NOTCH_A)); return (f if f<NOTCH*.75 else NOTCH-(NOTCH*.25)*exp(-(f-NOTCH*.75)/(NOTCH*.25))) if abs(th)<TH else f
def flex(d,t):
    """how far the teeth of a test key must give way (+y) to come back up past a nose at position t, gate at depth d"""
    znb=L+RHO-NOSE_T; znb=znb if t==0 else znb*cos(radians(TH))-2.4*sin(radians(TH)); ztop=L+RHO if t==0 else L*cos(radians(TH))+RHO
    if ZU-KEY_T-d>=ztop: return 0.
    b=tan(radians(BEV)); return float(np.clip((ZU-KEY_T+TOOTH_T+(NOSE_Y-TOOTH_Y)*b-d-znb)/b+.06,0,NOSE_Y-TOOTH_Y+.06))
def rot_x(deg,y,z): return rotx(deg,(0,y,z))
def state(phi,turn):
    """turn: match(bool), stop(depth of a miss), S1,S2,T=(before,after or None), M=move written this turn (-1,0,1) , Mprev=move of the turn before,
    n=turn number (belt position). returns transforms by group name"""
    m=turn.get('match',True); s=float(cams.slider(phi)); d=float(cams.gate_match(phi) if m else cams.gate_miss(phi,turn.get('stop',3.9)))
    down=phi<(cams.T['f1']+cams.T['l0'])/2; G={'fix':ID,'slider':tr(0,0,-s),'gate':tr(0,0,-d)}
    G['hook']=comp(tr(0,0,-d),rot_x(pg.hook_angle(d),*pg.KP)); G['EQ']=rot_x(-degrees(d/(MG*ZPEQ/2)),*AX['EQ'])
    G['crank']=rot_x(phi,*AX['C']); G['D1']=rot_x(-phi,*AX['D1']); G['D2']=rot_x(phi,*AX['D2']); G['G']=rot_x(-phi,*AX['G'])
    G['HM']=rot_x(bl.hammer_angle(d,bool(turn.get('bell'))),*bl.PV)
    a=adv(phi); tn=turn.get('n',0)%8; G['DR']=rot_x(45*(a+tn)+dr.DR_REST,*AX['DR']); G['ID']=rot_x(45*(a+tn)+IDLER0-belt.DRUM0,*AX['ID'])
    for k in('S1','S2'):
        p,t=turn.get(k,(0,None)); th=p*TH if not m else (lever_write(p,t,d) if down else (p if t is None else t)*TH); G[k]=roty(th,(LANE[k],0,0)); G['b'+k]=tr(0,0,-ball_drop(th))
    # move rocker: written by the key, brought back to the middle by the closing groove
    mk=turn.get('M',0) if m else 0; pr=turn.get('Mprev',0)
    if phi<60 and pr: th=clampM(pr*TH,phi); th=0. if phi>cams.T['re1']-360+3 else th
    elif mk: th=clampM(lever_write(0,mk,d) if down else mk*TH,phi)
    else: th=0.
    G['M']=roty(th,(LANE['M'],0,0)); G['bM']=tr(0,0,-ball_drop(th)); dl=max(-45.,min(45.,phi-cams.T['star'])); idx=(float(mover.star_angle(dl))+45.) if mk else 0.
    st=-mk*idx if mk else 0.; G['star']=comp(tr(-mv.FK*sin(radians(th)),0,0),rot_x(st,*AX['ST'])); G['tgear']=rot_x(st,*AX['ST'])
    ty=-radians(st)*mv.TGZ*(5/pi)/2; G['tape']=tr(0,ty,0)
    import machine as mc
    for i in range(8*mc.NSEG):
        p,t=turn['tape'][i] if 'tape' in turn else (0,None); y=mc.tape_y0()+10+20*i
        th=p*TH if (not m or t is None) else (lever_write(p,t,d) if down else t*TH); G['T%d'%i]=comp(tr(0,ty,0),roty(th,(LANE['T'],y,0))); G['bT%d'%i]=tr(0,ty,-ball_drop(th))
    n=turn.get('n',0); f=a; q=poses(min(max(f,0.),1.))
    for i in range(NBAR):
        y,z,t=q[(i+n)%NBAR]; L_=comp(tr(0,y,ZD+z),rotx(t)); G['L%d'%i]=L_; G['B%d'%i]=comp(tr(0,0,-d),L_) if (i+n)%NBAR==0 and phi<cams.T['belt']-68 else L_
    return G
IDLER0=0.
def set_idler():
    """turn the idler so that its teeth sit in the middle between the links (the pattern repeats every 90 deg)"""
    global IDLER0
    q=poses(0.); A=np.arange(0,90,.25); o=np.zeros(len(A))
    for par,k in enumerate('IO'):
        sp=belt.sprocket(k); L_=belt.link(k); near=U(*[belt.place(L_,p) for i,p in q.items() if p[0]<-YD+40 and i%2==par]); o+=np.array([mov(rot(sp,a),-YD,0).intersection(near).area for a in A])
    free=np.where(o<=o.min()+.02)[0]; c=np.exp(1j*np.radians(A[free]*4)).mean(); IDLER0=float(np.degrees(np.angle(c))/4%90); return o.min(),len(free)*.25
_idler=set_idler()
if __name__=='__main__':
    print('idler offset',IDLER0,_idler)
    for f in(0,212,240,280,320,348): print(f,round(adv(f),4),end='; ')
