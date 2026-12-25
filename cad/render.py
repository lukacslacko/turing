"""Pictures of many parts in the look of a building-block manual: flat toy colours, dark outlines, soft contact shadows (embree, no GPU).
S=Scene(); S.add(solid,'#ffc91f'[,F][,pale=True][,line=...]); img=S.render(az,el,W,H,...)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from solid import mesh,comp
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
class Scene:
    def __init__(s): s.V=[]; s.F=[]; s.C=[]; s.L=[]; s.n=0; s.O=[]; s.pale=[]; s._i=None
    def add(s,solid,col,F=None,pale=False,line=None):
        """line = colour of the outline (new parts). pale = washed out (parts that are already there)"""
        v,f=solid if isinstance(solid,tuple) else mesh(solid)
        if F is not None: v=v@F[:,:3].T+F[:,3]
        s.V.append(v); s.F.append(f+s.n); s.n+=len(v); s.O.append(np.full(len(f),len(s.C))); s.C.append(rgb(col)); s.pale.append(pale); s.L.append(rgb(line) if line else None); s._i=None; return len(s.C)-1
    def build(s):
        import trimesh
        from trimesh.ray.ray_pyembree import RayMeshIntersector
        V=np.vstack(s.V); F=np.vstack(s.F); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); l=np.linalg.norm(n,axis=1); ok=l>1e-9; F=F[ok]; s.o=np.concatenate(s.O)[ok]; s.nn=n[ok]/l[ok][:,None]; s.v0=V[F[:,0]]; s.allV=V
        s.tm=trimesh.Trimesh(V,F,process=False); s._i=RayMeshIntersector(s.tm)
    def basis(s,az,el,roll=0):
        a,e=np.radians(az),np.radians(el); d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); r=np.array([-np.sin(a),np.cos(a),0]); u=np.cross(d,r)
        if roll: q=np.radians(roll); r,u=r*np.cos(q)+u*np.sin(q),u*np.cos(q)-r*np.sin(q)
        return d,r,u                                   # d points from the scene to the camera
    def view(s,az,el,W,H,box=None,margin=1.05,roll=0):
        """camera direction from azimuth (deg from +x towards +y) and elevation. box = (min,max) to fit, default all"""
        if s._i is None: s.build()
        d,r,u=s.basis(az,el,roll); P=s.allV if box is None else np.array([[box[i][0],box[j][1],box[k][2]] for i in(0,1) for j in(0,1) for k in(0,1)],float)
        a,b=P@r,P@u; k=max(np.ptp(a)/W,np.ptp(b)/H)*margin; c=(a.max()+a.min())/2*r+(b.max()+b.min())/2*u; return dict(d=d,r=r,u=u,k=k,c=c,W=W,H=H)
    @staticmethod
    def project(v,p):
        """3D point(s) to picture pixels"""
        p=np.atleast_2d(np.array(p,float))-v['c']; return np.c_[p@v['r']/v['k']+v['W']/2,v['H']/2-p@v['u']/v['k']]
    def render(s,v,ss=2,ao=20,bg=(255,255,255),lw=1.0,aor=26.,pale_mix=.62):
        W,H=v['W']*ss,v['H']*ss; k=v['k']/ss; d,r,u=v['d'],v['r'],v['u']
        def rays(W,H,k):
            X,Y=np.meshgrid((np.arange(W)+.5-W/2)*k,(H/2-np.arange(H)-.5)*k); return v['c']+X.reshape(-1,1)*r+Y.reshape(-1,1)*u+d*2000.
        def cast(o,D):
            t=np.concatenate([s._i.intersects_first(o[i:i+400000],np.broadcast_to(-D,(len(o[i:i+400000]),3)).copy() if D.ndim==1 else D[i:i+400000]) for i in range(0,len(o),400000)]); return t
        o=rays(W,H,k); t=cast(o,d); hit=t>=0; ti=np.where(hit,t,0); n=s.nn[ti]; dn=n@d; dist=np.einsum('ij,ij->i',s.v0[ti]-o,n)/np.where(np.abs(dn)<1e-6,1e-6,-dn); p=o-d*dist[:,None]
        flip=dn<0; n=np.where(flip[:,None],-n,n); obj=np.where(hit,s.o[ti],-1)
        # light: from the upper left of the picture, plus sky
        Lk=d*.55-r*.45+np.array([0,0,1.])*.75; Lk/=np.linalg.norm(Lk); lam=np.clip(n@Lk,0,1); sky=.5+.5*n[:,2]; sh=.50+.40*lam+.14*sky
        C=np.array(s.C+[np.array([255.]*3)]); pale=np.array(s.pale+[False]); base=C[obj]; pl=pale[obj]
        g=base.mean(1,keepdims=True); base=np.where(pl[:,None],(base*.45+g*.55)*(1-pale_mix)+246*pale_mix,base); sh=np.where(pl,.80+.20*(sh-.5)/.54,sh)
        img=np.where(hit[:,None],base*sh[:,None],np.array(bg,float)).reshape(H,W,3)
        if ao:
            w,h=v['W'],v['H']; o2=rays(w,h,v['k']); t2=cast(o2,d); h2=t2>=0; ii=np.where(h2)[0]; q=t2[ii]; nn=s.nn[q]; dq=nn@d; di=np.einsum('ij,ij->i',s.v0[q]-o2[ii],nn)/np.where(np.abs(dq)<1e-6,1e-6,-dq); pp=o2[ii]-d*di[:,None]; nn=np.where((dq<0)[:,None],-nn,nn); pp=pp+nn*.05
            rng=np.random.default_rng(1); occ=np.zeros(len(ii)); 
            a=np.where(np.abs(nn[:,2:3])<.9,np.array([[0,0,1.]]),np.array([[1.,0,0]])); tx=np.cross(a,nn); tx/=np.linalg.norm(tx,axis=1)[:,None]; ty=np.cross(nn,tx)
            for m in range(ao):
                z=np.sqrt((m+rng.random(len(ii)))/ao); ph=2*np.pi*(m*.618034+rng.random(len(ii))*.35); rr=np.sqrt(1-z*z); D=tx*(rr*np.cos(ph))[:,None]+ty*(rr*np.sin(ph))[:,None]+nn*z[:,None]
                tt=np.concatenate([s._i.intersects_first(pp[i:i+400000],D[i:i+400000]) for i in range(0,len(pp),400000)]); hh=tt>=0; q2=np.where(hh,tt,0); dd=np.einsum('ij,ij->i',s.v0[q2]-pp,s.nn[q2])/np.where(np.abs(np.einsum('ij,ij->i',D,s.nn[q2]))<1e-6,1e-6,np.einsum('ij,ij->i',D,s.nn[q2])); occ+=np.where(hh,np.clip(1-dd/aor,0,1),0)
            A=np.ones(w*h); A[ii]=1-.62*occ/ao; A=A.reshape(h,w); O=np.full(w*h,-1); O[ii]=s.o[q]; O=O.reshape(h,w); Nz=np.zeros((w*h,3)); Nz[ii]=nn; Nz=Nz.reshape(h,w,3)
            num=np.zeros_like(A); den=np.zeros_like(A)
            for dy in range(-3,4):
                for dx in range(-3,4):
                    B=np.roll(A,(dy,dx),(0,1)); wgt=((np.roll(O,(dy,dx),(0,1))==O)&((np.roll(Nz,(dy,dx),(0,1))*Nz).sum(2)>.95))*np.exp(-(dx*dx+dy*dy)/8.); num+=B*wgt; den+=wgt
            A=np.where(den>0,num/np.maximum(den,1e-9),1); A=np.kron(A,np.ones((ss,ss))); A=np.where(pl.reshape(H,W),.45+.55*A,A); img*=np.where(hit.reshape(H,W),A,1)[...,None]
        # outlines
        ob=obj.reshape(H,W); N=n.reshape(H,W,3); Pn=p.reshape(H,W,3); e1=np.zeros((H,W),bool); e2=np.zeros((H,W),bool); own=ob.copy()
        for ax in(0,1):
            a=[slice(None)]*2; b=[slice(None)]*2; a[ax]=slice(0,-1); b[ax]=slice(1,None); a,b=tuple(a),tuple(b)
            do=ob[a]!=ob[b]; same=~do&(ob[a]>=0); cr=same&((N[a]*N[b]).sum(2)<.86); st=same&~cr&(np.abs(((Pn[a]-Pn[b])*N[a]).sum(2))>np.maximum(.35,2.5*k)); e1[a]|=do; e2[a]|=cr|st
        q=lambda e,m: nd.binary_dilation(e,iterations=m) if m>0 else e
        thick=max(1,int(round(lw*ss*.55))); E1=q(e1,thick); E2=e2 if ss<3 else q(e2,1); sil=q((ob<0)!=nd.minimum_filter(ob<0,3),thick) if False else E1
        ink=np.full((H,W,3),38.); palep=pl.reshape(H,W); ink[palep]=150.
        img=np.where(E2[...,None],img*.42+ink*.32,img); 
        # colour of the thick lines: a highlighted neighbour wins
        hl=np.array([l is not None for l in s.L]+[False]); H1=hl[ob]; near=nd.binary_dilation(H1&(ob>=0),iterations=thick+1); lc=np.zeros((H,W,3)); 
        pal=nd.binary_dilation((~palep)&(ob>=0),iterations=thick+1); L_=np.where(pal[...,None],38.,140.)
        if hl.any(): c=[l for l in s.L if l is not None][0]; L_=np.where(near[...,None],c,L_); E1=E1|(near&q(e1,thick+max(1,ss//2)))
        img=np.where(E1[...,None],L_,img)
        im=Image.fromarray(np.clip(img,0,255).astype('uint8')); return im.resize((v['W'],v['H']),Image.LANCZOS) if ss>1 else im
FONTS='/System/Library/Fonts/Supplemental/'
def font(size,bold=True):
    for f in('/System/Library/Fonts/Avenir Next.ttc','/System/Library/Fonts/Helvetica.ttc'):
        try: return ImageFont.truetype(f,size,index=0 if bold else 5)
        except Exception: pass
    return ImageFont.load_default()
def arrow(img,a,b,col=(230,59,22),w=7,head=22,rim=3):
    """thick arrow a -> b in pixels with a white rim"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.hypot(*d); 
    if L<4: return
    d/=L; n=np.array([-d[1],d[0]]); m=b-d*min(head,L*.7); dr=ImageDraw.Draw(img)
    def shape(w,head,g): return [tuple(a+n*w/2-d*g),tuple(m+n*w/2),tuple(m+n*(head*.55+g)-d*g*.6),tuple(b+d*g*1.6),tuple(m-n*(head*.55+g)-d*g*.6),tuple(m-n*w/2),tuple(a-n*w/2-d*g)]
    dr.polygon(shape(w+2*rim,head,rim),fill=(255,255,255)); dr.polygon(shape(w,head,0),fill=tuple(int(c) for c in col))
def arc_arrow(img,pts,col=(230,59,22),w=9,head=26,rim=3):
    """curved arrow along a list of pixel points with a white rim"""
    p=np.array(pts,float); seg=np.hypot(*np.diff(p,axis=0).T); s=np.r_[0,np.cumsum(seg)]; e=max(s[-1]-head,s[-1]*.4); q=[tuple(v) for v,t in zip(p,s) if t<e]+[tuple(np.array([np.interp(e,s,p[:,0]),np.interp(e,s,p[:,1])]))]; b=p[-1]; m=np.array(q[-1]); d=(b-m)/np.hypot(*(b-m)); n=np.array([-d[1],d[0]]); dr=ImageDraw.Draw(img)
    def path(w_,c): 
        dr.line(q,fill=c,width=int(w_),joint='curve')
        for v in q[::max(1,len(q)//40)]+[q[-1]]: dr.ellipse([v[0]-w_/2,v[1]-w_/2,v[0]+w_/2,v[1]+w_/2],fill=c)
    tri=lambda g: [tuple(m+n*(head*.55+g)-d*g*.6),tuple(b+d*g*1.6),tuple(m-n*(head*.55+g)-d*g*.6)]
    path(w+2*rim,(255,255,255)); dr.polygon(tri(rim),fill=(255,255,255)); path(w,col); dr.polygon(tri(0),fill=col)
def grid(ims,cols,pad=12,bg='white',titles=None,fs=20):
    w=max(i.width for i in ims); h=max(i.height for i in ims)+(fs+10 if titles else 0); R=(len(ims)+cols-1)//cols; o=Image.new('RGB',(cols*(w+pad)+pad,R*(h+pad)+pad),bg); d=ImageDraw.Draw(o)
    for k,i in enumerate(ims):
        x,y=pad+(k%cols)*(w+pad),pad+(k//cols)*(h+pad); o.paste(i,(x,y))
        if titles: d.text((x+6,y+h-fs-8),titles[k],fill='black',font=font(fs))
    return o
