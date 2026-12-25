"""Writes web/model.js: every printed part as a small mesh, all positions, the motion tables and the assembly steps. export.py [tolerance mm]"""
import sys,os,json,base64; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/cad')
import numpy as np
from params import *; from solid import *
import machine as mc, kin, cams, belt, mover, p_drive as dr, p_gate as pg, p_mover as mv, p_bell as bl, programs as pr
from p_drive import AX
from reg import PARTS,STEEL
TOL=float(sys.argv[1]) if len(sys.argv)>1 else .05
r4=lambda v: [round(float(x),4) for x in np.asarray(v,float).ravel()]
b64=lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def mesh(s):
    """closed solid -> few triangles, at most TOL mm off (quadric simplification keeps flat faces and sharp edges)"""
    import meshoptimizer as mo
    m=s.simplify(.01).to_mesh(); v=np.asarray(m.vert_properties,float)[:,:3]; t=np.asarray(m.tri_verts,np.int64)
    if len(m.merge_from_vert): idx=np.arange(len(v)); idx[np.asarray(m.merge_from_vert)]=np.asarray(m.merge_to_vert); t=idx[t]
    u,inv=np.unique(t,return_inverse=True); v=v[u]; t=inv.reshape(-1,3); lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; vf=(v-c).astype(np.float32); src=t.astype(np.uint32).ravel(); dst=np.zeros_like(src); err=np.zeros(1,np.float32)
    n=mo.simplify(dst,src,vf,target_index_count=36,target_error=TOL,options=mo.SIMPLIFY_ERROR_ABSOLUTE,result_error=err); t=dst[:n].reshape(-1,3).astype(np.int64)
    u,inv=np.unique(t,return_inverse=True); v=v[u]; t=inv.reshape(-1,3); k=float((hi-lo).max()/2/32000); q=np.round((v-c)/k).astype(np.int16)
    t=t[(q[t[:,0]]!=q[t[:,1]]).any(1)&(q[t[:,1]]!=q[t[:,2]]).any(1)&(q[t[:,2]]!=q[t[:,0]]).any(1)]
    # number the vertices in the order of use
    o=np.full(len(q),-1); f=t.ravel(); _,first=np.unique(f,return_index=True); seq=f[np.sort(first)]; o[seq]=np.arange(len(seq)); q=q[seq]; t=o[t]
    return c,k,q,t.astype(np.uint16 if len(q)<65536 else np.uint32)
def main():
    from guide import NAME,STEPS as GS
    mc.build(keys=False); K=__import__('p_belt').all_keys(); cnt=json.load(open(R+'/out/counts.json'))['parts']
    col={'#efe6cf':0,'#ffc91f':1,'#2456e6':2,'#e63b16':3,'#2b2a27':4}; parts=[]; ix={}; V=[]; T=[]; nt=0; nv=0
    def add(n,s,c,place):
        nonlocal nt,nv
        o,k,q,t=mesh(s); u=int(t.dtype==np.uint32); ix[n]=len(parts); parts.append(dict(n=n,l=NAME.get(n,n),c=c,o=r4(o),k=round(k,9),nv=len(q),nt=len(t),w=u,m=cnt.get(n,{}).get('n',0),pl=[int(p) for p in cnt.get(n,{}).get('plates',{}) if p!='0'],at=[[g]+r4(F) for g,F in place])); V.append(q); T.append(t); nt+=len(t); nv+=len(q)
    for n,p in PARTS.items():
        if n!='prop' and not n.startswith('fit_'): add(n,p['solid'],col[p['color']],p['place'])
    # keys: name -> solid in the pose used by program_keys
    mc.program_keys(dict(name='x',rules=[('0','0_','01','0','1','_','R',1),('1','_','0','.','.','.','L',0),('_','01','1','.','.','.','.',0)],tape='',state=('0','_')))
    F={}
    for n,p in PARTS.items():
        if n.startswith(('test_','write_','bell_key')):
            add(n,p['solid'],col[p['color']],[])
            for g,A in p['place']: lane=min(LANE,key=lambda q:abs(LANE[q]-A[0,3])); F.setdefault(n,{})[lane]=r4(A)
    kinds={}
    for n in F:                                                                    # placement on the bar = the same for all keys of a family, only x changes with the lane
        A=np.array(list(F[n].values())[0]).reshape(3,4); l0=list(F[n])[0]; kinds[n]=[[r4(np.c_[A[:,:3],A[:,3]+np.array([LANE[l]-LANE[l0],0,0])]) if l in LANE else None for l in('S1','S2','T','M','B')],ix[n]]
    st_=[dict(n=n,d=p['d'],len=p['len'],at=[[g]+r4(F_) for g,F_ in p['place']]) for n,p in STEEL.items()]
    f=np.linspace(0,1,41); po=[kin.poses(float(x)) for x in f]; B=np.array([[po[i][m] for m in range(NBAR)] for i in range(41)]); B[:,:,2]=np.degrees(np.unwrap(np.radians(B[:,:,2]),axis=0))
    fol={'%d,%d'%(p,t):[round(float(x),2) for x in kin.follow(p,t)[1]] for p in(-1,0,1) for t in(-1,0,1) if p!=t}
    ph=np.arange(0,361,1.); u=np.arange(0,360.1,.5)
    C=dict(SDIP=SDIP,DIP=DIP,LOST=LOST,T=cams.T,TH=TH,R2=R2,NOTCH_A=NOTCH_A,NOTCH=NOTCH,ZD=ZD,YD=YD,YL=-21.2,LANE=LANE,AX={k:list(map(float,v)) for k,v in AX.items()},KP=list(pg.KP),D_OUT=D_OUT if 'D_OUT' in globals() else pg.D_OUT,D_IN=pg.D_IN,KOUT=pg.KOUT,MG=MG,ZPEQ=ZPEQ,
        HM=[ZU-KEY_W,*bl.PV,*bl.ARM,bl.RT],RPIN=mv.RPIN,CT=CT,FK=mv.FK,TGZ=mv.TGZ,HEAD0=mc.HEAD0,DR0=float(dr.DR_REST),ID0=float(kin.IDLER0-belt.DRUM0),NBAR=NBAR,ZU=ZU)
    tab=dict(slider=[round(float(cams.slider(a if a<360 else 359.999)),3) for a in u],adv=[round(float(kin.adv(a if a<360 else 359.999)),5) for a in ph],belt=[round(float(x),3) for x in B.ravel()],follow=fol,ml=[[round(kin.m_limits(float(a))[0],2),round(kin.m_limits(float(a))[1],2)] for a in ph])
    prog=[dict(id=k,**{q:p[q] for q in('name','text','rules','tape','start_head')},state=list(p['state'])) for k,p in pr.P.items()]
    out=dict(parts=parts,steel=st_,keys=kinds,C=C,tab=tab,prog=prog,steps=build_steps(GS),tol=TOL)
    vb=np.concatenate([q.ravel() for q in V]); t16=np.concatenate([t.ravel() for t in T if t.dtype==np.uint16]); t32=[t.ravel() for t in T if t.dtype==np.uint32]
    s='/* written by export.py: meshes (16 bit), positions, motion tables, steps */\nwindow.MODEL='+json.dumps(out,separators=(',',':'),ensure_ascii=False)+';\nMODEL.V="'+b64(vb)+'";\nMODEL.T="'+b64(t16)+'";\n'+('MODEL.T32="'+b64(np.concatenate(t32))+'";\n' if t32 else '')
    open(R+'/web/model.js','w').write(s); inst=sum(p['nt']*len(p['at']) for p in parts); print('parts',len(parts),'triangles',nt,'vertices',nv,'in the machine without keys',inst,'file %.2f MB'%(len(s)/1e6)); import gzip; print('gzipped %.2f MB'%(len(gzip.compress(s.encode()))/1e6)); print({k:round(v,3) if isinstance(v,float) else v for k,v in C.items()}); print(kinds.keys())
# words that only make sense in the PDF
PDF=[('<b>',''),('</b>',''),('in the order of the row picture','in the order of the row picture in the PDF guide'),('Compare with the pictures:','Compare with the pictures in the PDF guide:'),('look at the page “If something goes wrong”','look at “If something goes wrong” in the PDF guide'),
     ('Take the first program from page {programs}. The keys on this page are the set for “Add one”: six bars of each of its four rules.','Start with the program “Add one”: six bars of each of its four rules.'),(' In the pictures the crank-side plate is left out.','')]
def say(t):
    for a,b in PDF: t=t.replace(a,b)
    assert '{' not in t,t
    return t
def build_steps(GS):
    """the 24 steps of the printed guide as moves: [pieces, start offset(s)], pieces = [name, place index, steel?]"""
    import steps as st, guide_pics as gp
    X=(170,0,0); XM=(-110,0,0); W=lambda ks,o: [([ 'wedge:%d'%k],o) for k in ks]
    M={1:[(['tie_short'],(-90,0,0)),'flip']+W((8,12,16),(0,0,45))+W((10,14),(0,-45,0)),
       2:[(gp.G_D2,X)],3:[(gp.G_D1,X)],4:[(gp.G_DR,X),(gp.G_ID,X)],5:[(gp.G_EQ,X),(gp.G_TI,X)],
       6:[(['deck','tape_gear'],X),(['strip_1:0,1'],(0,-55,0)),(['#ball_3:0,1'],(0,0,50)),(['lever:0,1'],(0,0,70)),(['#state_pivot'],(0,-60,0))],
       7:[(['bridge'],(120,0,0)),(['strip_1:2'],(0,-70,0)),(['#ball_3:2'],(0,0,60)),(['move_lever','fork','recentre_arm'],(0,0,70)),(['#move_pivot'],(0,120,0)),(['#move_tie'],(0,110,0))],
       8:[(['side_plate_far','bushing_plate:3'],X)]+W((0,2,18,19,20,21),(0,0,45))+W((4,),(0,-45,0))+W((6,),(0,45,0)),
       9:['stand']+W((1,3,22,23),(0,0,45))+W((5,),(0,-45,0))+W((7,),(0,45,0)),
       10:[(gp.G_BE,(0,0,75))],
       11:[(['gate_power'],'P'),(['#lift_pin','#hook_pivot'],'Pp'),(['gate_far'],'F'),(['#gate_weight_5','#gate_weight_4'],'Fp')],
       12:[(['#guide_rod_upper','#guide_rod_lower'],(-240,0,0)),(['guide_roller:0,1'],XM),('go',['gate_power','#lift_pin','#hook_pivot']),(['eq_pinion_power'],XM),(['rod_cap:0'],XM),(['guide_roller:2,3'],(100,0,0)),('go',['gate_far','#gate_weight_5','#gate_weight_4']),(['eq_pinion_far'],(100,0,0)),(['rod_cap:2,3'],(80,0,0))],
       13:[(['#crank_core'],XM),(['crank_spacer','crank_roller','slider_roller'],XM),(['slider','hook','#hook_guide_pin','hook_roller','#cam_roller_axle','cam_roller'],XM),(['rod_cap:1','crank_washer'],XM)],
       14:[(['#geneva_axle','spacer_27.6','sleeve_27.2','sleeve_36.0'],XM),(['cam_disc','crank_tube','hex_washer','gear_crank'],XM),(['gear_D1','gear_D2'],XM)],
       15:[(['geneva_driver','#geneva_pin','geneva_wheel'],XM),(['collar_8:2','spacer_1.2','sleeve_6.8'],XM)],16:[],
       17:[(['catch'],XM),(['bushing_outer'],XM),(['outer_plate'],XM)]+W((9,13,17),(0,0,45))+W((11,15),(0,-45,0)),
       18:[(['crank_arm','grip','#grip_rod','grip_cap'],XM),(['#crank_pin'],(0,70,0))],19:[],
       20:[(['tape_segment'],'tape0'),(['strip_8'],'tapeS'),(['#ball_3:3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18'],'tapeB'),(['lever:2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17'],'tapeL'),(['#tape_pivot'],'tapeR'),(['tape_cap_start','tape_cap_end','bowtie:0,1,2,3,4,5'],'tapeC')],
       21:['tapein'],22:['keys'],23:['belt1'],24:['belt2']}
    from guide import STEPS as G2
    out=[]
    for i,g in enumerate(GS,1):
        mv_=[]
        for m in M[i]:
            if isinstance(m,str): mv_.append(m); continue
            if m[0]=='go': mv_.append(['go',[[n,k,int(s)] for n,k,s in st.pick(m[1])]]); continue
            mv_.append([[[n,k,int(s)] for n,k,s in st.pick(m[0])],m[1]])
        out.append(dict(t=g['title'],s=say(g['sub']),x=[say(t) for t in g['text']],c=say(g['check'] or g['care'] or ''),m=mv_))
    return out
if __name__=='__main__': main()
