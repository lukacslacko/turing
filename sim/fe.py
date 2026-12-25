"""Small voxel finite element solver (8 node bricks with bubble modes, so thin strips bend correctly) for stress and stiffness checks.
solve(solid, h, fix(p)->mask, loads=[(mask fn, (Fx,Fy,Fz)) ...]) -> dict(u, vm, pts ...). mm, N, MPa."""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/cad')
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, trimesh, time
from solid import mesh
E0,NU=3000.,.35
def _ke(h,E=E0,nu=NU):
    g=1/np.sqrt(3); X=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float)
    l=E*nu/(1+nu)/(1-2*nu); m=E/2/(1+nu); D=np.zeros((6,6)); D[:3,:3]=l; D[range(3),range(3)]+=2*m; D[3:,3:]=np.eye(3)*m
    def B(xi):
        dN=np.array([[X[i,a]*np.prod([1+X[i,b]*xi[b] for b in range(3) if b!=a])/8 for i in range(8)] for a in range(3)])*2/h
        b=np.zeros((6,24)); 
        for i in range(8):
            x,y,z=dN[:,i]; b[:,3*i:3*i+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
        dM=np.diag([-2*xi[0],-2*xi[1],-2*xi[2]])*2/h; bb=np.zeros((6,9))          # bubble modes 1-xi^2
        for i in range(3):
            x,y,z=dM[:,i]; bb[:,3*i:3*i+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
        return b,bb
    K=np.zeros((24,24)); Kub=np.zeros((24,9)); Kbb=np.zeros((9,9)); v=(h/2)**3
    for a in(-g,g):
        for b_ in(-g,g):
            for c in(-g,g): b,bb=B((a,b_,c)); K+=b.T@D@b*v; Kub+=b.T@D@bb*v; Kbb+=bb.T@D@bb*v
    R=np.linalg.solve(Kbb,Kub.T); b0=[]
    for s in X*.5:                                                            # stress points half way to the corners
        b,bb=B(s); b0.append(D@(b-bb@R))
    return K-Kub@R,b0
def voxels(solid,h):
    v,f=mesh(solid); t=trimesh.Trimesh(v,f,process=False); lo,hi=v.min(0),v.max(0); n=np.maximum(1,np.round((hi-lo)/h).astype(int)); hh=h
    g=[lo[a]+(np.arange(n[a])+.5)*(hi[a]-lo[a])/n[a] for a in range(3)]; P=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3)
    ins=np.zeros(len(P),bool)
    for z in range(n[2]):                                                     # slice by slice with exact cross sections
        import shapely
        from shapely.geometry import Polygon
        c=solid.slice(float(g[2][z]-0)) if hasattr(solid,'slice') else None
        pol=[np.array(q) for q in c.to_polygons()]; sel=np.arange(len(P)).reshape(n)[:,:,z].ravel(); w=np.zeros(len(sel),int)
        for q in pol:
            if len(q)<3: continue
            pg=Polygon(q); s=1 if pg.exterior.is_ccw else -1; w+=s*shapely.contains_xy(pg,P[sel,0],P[sel,1]).astype(int)
        ins[sel]=w>0
    return ins.reshape(n),lo,(hi-lo)/n
def solve(solid,h,fix,loads,E=E0,verbose=True):
    t0=time.time(); V,lo,hv=voxels(solid,h); h=float(np.mean(hv)); n=np.array(V.shape); N=n+1
    el=np.argwhere(V); nid=lambda i,j,k: (i*N[1]+j)*N[2]+k; o=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
    con=np.stack([nid(el[:,0]+a,el[:,1]+b,el[:,2]+c) for a,b,c in o],1); used,inv=np.unique(con,return_inverse=True); con=inv.reshape(con.shape)
    P=np.stack([used//(N[1]*N[2]),(used//N[2])%N[1],used%N[2]],1)*hv+lo; nd=3*len(P)
    Ke,S=_ke(h,E); dof=(con[:,:,None]*3+np.arange(3)).reshape(len(con),24); I=np.repeat(dof,24,1).ravel(); J=np.tile(dof,(1,24)).ravel(); K=sp.csr_matrix((np.tile(Ke.ravel(),len(con)),(I,J)),shape=(nd,nd))
    F=np.zeros(nd)
    for m,f in loads:
        q=np.where(m(P))[0]; assert len(q),'load touches no node'
        for a in range(3): F[3*q+a]+=f[a]/len(q)
    fx=fix(P); fx=fx if fx.ndim==2 else np.repeat(fx[:,None],3,1); free=np.where(~fx.ravel())[0]; Kf=K[free][:,free]
    d=1/Kf.diagonal(); x,info=sl.cg(Kf,F[free],rtol=1e-6,maxiter=6000,M=sp.diags(d)); u=np.zeros(nd); u[free]=x; U_=u.reshape(-1,3)
    ue=u[dof]; vm=np.zeros(len(con))
    for s in S:
        q=ue@s.T; a,b,c,t1,t2,t3=q.T; vm=np.maximum(vm,np.sqrt(.5*((a-b)**2+(b-c)**2+(c-a)**2)+3*(t1**2+t2**2+t3**2)))
    if verbose: print('  elements %d nodes %d h %.2f cg %s %.0fs'%(len(con),len(P),h,info,time.time()-t0))
    return dict(P=P,U=U_,vm=vm,C=P[con].mean(1),F=F.reshape(-1,3),h=h)
def cantilever_test():
    from solid import box3
    s=box3(0,0,0,24,4,2.); r=solve(s,.5,lambda p:p[:,0]<.01,[(lambda p:p[:,0]>23.99,(0,0,1.))]); d=r['U'][r['P'][:,0]>23.99,2].mean(); print('cantilever: FE %.4f  theory %.4f mm, stress FE %.2f theory %.2f'%(d,24**3/(3*E0*4*8/12),r['vm'].max(),24*6/(4*4)))
if __name__=='__main__':
    cantilever_test()
    import p_drive as dr
    s=dr.spring_washer(); r=solve(s,.4,lambda p:(np.hypot(p[:,0],p[:,1])<11.3),[(lambda p:p[:,2]>3.15,(0,0,-3.))])
    d=r['U'][r['P'][:,2]>3.15,2].mean(); q=np.hypot(r['C'][:,0],r['C'][:,1])>11.8; print('spring washer: %.3f mm at 3 N -> %.2f N/mm per washer, stress at 3 N %.1f MPa; pair squeezed 1.7 mm gives %.1f N, strain %.2f %%'%(d,3/abs(d),r['vm'][q].max(),1.7/2*3/abs(d),r['vm'][q].max()*(.85/abs(d))/E0*100))
