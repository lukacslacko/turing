"""quick shaded previews without a GPU: python view3d.py out.png file.stl[:az:el] ..."""
import sys, numpy as np, trimesh
from PIL import Image
def shade(mesh,az=35,el=30,W=520,H=420,col=(222,205,160)):
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    a,e=np.radians(az),np.radians(el); d=np.array([np.cos(e)*np.sin(a),-np.cos(e)*np.cos(a),np.sin(e)]); r=np.array([np.cos(a),np.sin(a),0]); u=np.cross(d,r)*1.0; u=np.cross(d,r)
    c=mesh.bounds.mean(0); v=(mesh.vertices-c); s=max(np.ptp(v@r)/W,np.ptp(v@u)/H)*1.06
    X,Y=np.meshgrid((np.arange(W)-W/2)*s,(H/2-np.arange(H))*s); mid=c+r*0+((v@r).max()+(v@r).min())/2*r+((v@u).max()+(v@u).min())/2*u
    o=mid+X.reshape(-1,1)*r+Y.reshape(-1,1)*u+d*1000; D=np.tile(-d,(len(o),1))
    t=RayMeshIntersector(mesh).intersects_first(o,D); n=mesh.face_normals; l=np.array([.35,-.5,.8]); l=l@np.eye(3); L=d*.6+r*.35+u*.7; L/=np.linalg.norm(L)
    k=np.clip(n@L,0,1)*.75+.28; img=np.full((W*H,3),255.); m=t>=0; img[m]=np.array(col)*k[t[m]][:,None]
    ids=t.reshape(H,W); img=img.reshape(H,W,3); nn=np.where((ids>=0)[...,None],n[ids],0)
    ed=(np.abs(np.diff(nn,axis=0,prepend=0)).sum(2)>.5)|(np.abs(np.diff(nn,axis=1,prepend=0)).sum(2)>.5); img[ed]*=.35
    return Image.fromarray(np.clip(img,0,255).astype('uint8'))
if __name__=='__main__':
    ims=[]
    for f in sys.argv[2:]:
        q=f.split(':'); ims.append(shade(trimesh.load(q[0]),*(float(x) for x in q[1:3])))
    n=len(ims); c=min(4,n); R=(n+c-1)//c; o=Image.new('RGB',(530*c,430*R),'white')
    for i,m in enumerate(ims): o.paste(m,(530*(i%c),430*(i//c)))
    o.save(sys.argv[1])
