"""Runs whole programs and random torture rules in the physics model and compares every turn with pure logic."""
import sys,time,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from phys import *
from multiprocessing import Pool
def matches(r,st,sym): return all(t=='.' or c in t for t,c in zip(r[:3],(st[0],st[1],sym)))
class Logic:
    def __init__(s,st,tape,pos): s.st=list(st); s.tape=list(tape); s.pos=pos
    def step(s,r):
        if r is None or not matches(r,s.st,s.tape[s.pos]): return False
        for i in(0,1):
            if r[3+i]!='.': s.st[i]=r[3+i]
        if r[5]!='.': s.tape[s.pos]=r[5]
        if r[6]!='.': s.pos+= 1 if r[6]=='R' else -1
        return True
INC=[('0','.','01','.','.','.','R'),('0','.','_','1','.','.','L'),('1','.','1','.','.','0','L'),('1','.','0_','_','.','1','.')]
BB=[('0','.','0_','1','.','1','R'),('0','.','1','_','.','1','L'),('1','.','0_','0','.','1','L'),('1','.','1','.','.','.','R'),('_','.','0_','1','.','1','L'),('_','.','1','.','1','1','R')]      # 3-state busy beaver (S2=1 = halt lever)
def rand_rule(rng,st,sym,want):
    S='0_1'; P=['0','_','1','0_','_1','01','.']
    for _ in range(300):
        r=[P[rng.integers(7)] for _ in range(3)]+[(S+'.')[rng.integers(4)] for _ in range(3)]+['LR.'[rng.integers(3)]]
        if matches(r,st,sym)==want and (want or r[:3]!=['.','.','.']): return tuple(r)
    return None
def key_dist(c):
    """how far the test keys stand from their levers along the belt, mm, measured at the ends of the teeth (+ = the bar stopped too late); the tape's own error counts too.
    All three lanes, because the model has the frame of a test key in every lane"""
    e=c.q('tape'); e-=20*round(e/20); o={}
    for ln in('S1','S2','T'): b=mj.mj_name2id(c.m,mj.mjtObj.mjOBJ_BODY,'F_'+ln); p=c.d.xpos[b]+c.d.xmat[b].reshape(3,3)@np.array([LANE[ln],TOOTH_Y,ZU-KEY_T]); o[ln]=round(float(p[1])-TOOTH_Y-(e if ln=='T' else 0),2)
    return o
def run(a):
    """a: dict(prog, turns, and any Core arguments). dist=True adds a list of all strokes: rule fits?, distances just before the teeth reach the levers, lanes that must block, gate depth"""
    a=dict(a); dist=a.pop('dist',False); DS=[]; prog=a.pop('prog'); rk=a.pop('rollkick',0.); turns=a.pop('turns'); init=a.pop('init',('0_','1011')); seed=a.get('seed',0); tag=dict(a); t0=time.time()
    c=Core(**a); rng=np.random.default_rng(1000+seed)
    if prog=='rand':
        tp=''.join('0_1'[i] for i in rng.integers(0,3,c.n)); st=''.join('0_1'[i] for i in rng.integers(0,3,2)); c.set_symbols(st,tp,c.n-1)
    else: st,tp=init; c.set_symbols(st,tp)
    L_=Logic(st,c.tape(),c.pos()); bad=[]; stat=dict(Fpush=0,Flift=0,torque=0,dist=0,missd=[],resid=0,lagmax=0,flexmax=0,move=[],hook=0,Tdrum=0,Fd=0,roll=0,ta=0,side=0,bend=0); ta=0.; f6=np.zeros(6); CT_=c.m.geom_contype
    nxt=lambda k: (rand_rule(rng,L_.st,L_.tape[L_.pos],rng.random()<.6) if prog=='rand' else dict(inc=INC,bb=BB)[prog][k%len(dict(inc=INC,bb=BB)[prog])])
    fs=td=0.                                                          # forces averaged over 2 ms (single steps contain meaningless contact spikes)
    r=nxt(0); c.rule(r); near=[c.levers.index(k) for k in('S1','S2','M')]
    for k in range(turns):
        th0=c.d.qpos[c.Lq].copy(); m=r is not None and matches(r,L_.st,L_.tape[L_.pos]); t_y0=c.q('tape'); dmax=0; hd=c.levers.index('T%d'%c.head()); wr=set()
        if m:
            for i,nm in enumerate(('S1','S2')):
                if r[3+i]!='.': wr.add(c.levers.index(nm))
            if r[5]!='.': wr.add(hd)
        wr.add(c.levers.index('M')); keep=np.array([i for i in range(len(c.levers)) if i not in wr]); sw=False
        i=-1; kd=[float(x) for x in 20.+12.*np.random.default_rng(seed*100+k).random(2)]; ks=np.random.default_rng(seed*100+k+50).choice([-1,1])
        of=None; bl=[ln for ln,v,s_ in zip(('S1','S2','T'),r[:3],(L_.st[0],L_.st[1],L_.tape[L_.pos])) if v!='.' and s_ not in v] if r else []
        while c.turn==k:
            i+=1; c.step()
            if dist and r and of is None and c.phi<122 and -c.q('GP')>2.6: of=key_dist(c)
            if rk and kd and m and c.phi<120 and -c.q('GP')>min(kd): kd.remove(min(kd)); c.d.qvel[c.adr['B'][1]+3]+=ks*rk; c.d.qvel[c.adr['B'][1]+1]+=ks*rk*ZH          # test: throw the bar into a roll about its own axis, twice per stroke
            f=c.d.qfrc_constraint; ph=c.phi; al=c.dt/2.; fs+=al*(f[c.adr['S'][1]]-fs); td+=al*(abs(f[c.adr['D1'][1]])+abs(f[c.adr['D2'][1]])-td); Fs=fs
            if ph>3 and c.turn==k:
                stat['Fpush']=max(stat['Fpush'],Fs); stat['Flift']=min(stat['Flift'],Fs); w=radians(1)
                Td=td; stat['torque']=max(stat['torque'],abs(Fs*c.ds)+Td); stat['Tdrum']=max(stat['Tdrum'],Td)
                dg=-c.q('GP'); dmax=max(dmax,dg)
                if ph<50: stat['lagmax']=max(stat['lagmax'],min(-c.q('S'),12.8)-dg if m else 0)
            if i%10==0:
                if -c.q('GP')>20: stat['roll']=max(stat['roll'],abs(degrees(2*float(c.d.qpos[c.adr['B'][0]+4]))))       # bar turned about its long axis
                F_=0.
                for j_ in range(c.d.ncon):
                    q_=c.d.contact[j_]
                    if CT_[q_.geom1]+CT_[q_.geom2]==9: mj.mj_contactForce(c.m,c.d,j_,f6); F_+=abs(f6[0])                # test tooth against the arm of a lever: must not happen
                ta+=.2*(F_-ta); stat['ta']=max(stat['ta'],ta)
                e=np.abs(c.d.qpos[c.Lq][keep]-th0[keep]).max()*L; stat['dist']=max(stat['dist'],float(e)); stat['flexmax']=max(stat['flexmax'],*[abs(c.q('F_'+k_))*24 for k_ in('S1','S2','T')])
                if not c.stiff:                                              # test teeth pushed sideways: mm at the end of the tooth, and strain of the strips in %
                    for k_ in('S1','S2','T'): x_,z_=c.q('FX_'+k_),c.q('FZ_'+k_); stat['side']=max(stat['side'],abs(x_)+abs(z_)*(TEST_Y[1]-.5-TOOTH_Y)); stat['bend']=max(stat['bend'],300*(STRIP_T*abs(z_)*sum(STRIP)/2+(STRIP[1]-STRIP[0])*abs(x_))/28.4**2)
            if not sw and ph>=cams.T['belt']:
                sw=True; exp=L_.step(r) if r else False; r2=nxt(k+1); c.rule(r2)
                if exp!=m: bad.append((k,'internal'))
                if exp and dmax<DIP-1.5 or not exp and dmax>D_OUT and r is not None: bad.append((k,'gate depth %.1f'%dmax,'match' if exp else 'miss',r))
                if not exp and r: stat['missd'].append(round(dmax,2))
        if of: DS.append((bool(m),of,bl,round(dmax,2)))
        r_old,r=r,r2
        if r_old and m and r_old[6]!='.': stat['move'].append(round(c.q('tape')-t_y0,2))
        got=(c.read('S1')+c.read('S2'),c.tape(),c.pos()); want=(''.join(L_.st),''.join(L_.tape),L_.pos)
        th=c.d.qpos[c.Lq]; n=np.clip(np.round(np.degrees(th)/TH),-1,1); res=np.abs(np.degrees(th)-n*TH); res[c.levers.index('M')]=0; stat['resid']=max(stat['resid'],float(res.max()))
        if got!=want: bad.append((k,'state',got,want,r_old)); break
        if prog=='rand' and (L_.pos<2 or L_.pos>c.n-3): break
    if stat['Fpush']>60 or stat['Flift']<-60: bad.append(('blocked','the crank would stop here',round(stat['Fpush']),round(stat['Flift'])))      # the simulated crank pushes through anything, a hand does not
    if stat['Tdrum']>1500: bad.append(('blocked','the tape mover jams',round(stat['Tdrum'])))
    md=stat.pop('missd'); mvs=stat.pop('move')
    return tag,prog,k+1,bad,{q:round(float(v),2) for q,v in stat.items()},(min(md),max(md)) if md else None,(min(map(abs,mvs)),max(map(abs,mvs))) if mvs else None,c.tape(),c.read('S1')+c.read('S2'),round(time.time()-t0,1),*([DS] if dist else [])
def show(R):
    nb=0
    for r in R: nb+=bool(r[3]); print(r[1],{k:v for k,v in r[0].items()},'turns',r[2],'BAD' if r[3] else 'ok',r[4],'miss',r[5],'move',r[6],'%ss'%r[9]); [print('     ',b) for b in r[3][:3]]
    print('runs',len(R),'turns',sum(r[2] for r in R),'runs with errors',nb)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='inc': J=[dict(prog='inc',turns=t,mu=mu,rps=1.) for mu,t in((.45,26),(.6,26),(.3,26))]
    elif mode=='rand': J=[dict(prog='rand',turns=8,mu=mu,rps=rps,seed=sd,dy=dy,dx=dx) for sd,(mu,rps,dy,dx) in enumerate([(.45,1,0,0),(.6,1,.9,.6),(.6,1,-.9,-.6),(.3,1,.9,-.6),(.2,1,0,.6),(.6,.5,0,0),(.45,1.5,0,0),(.6,1.5,.5,0),(.45,1,-.9,.9),(.6,1,.9,-.9),(.35,1,0,0),(.6,1,0,0)])]
    with Pool(min(10,len(J))) as p: show(p.map(run,J,chunksize=1))
