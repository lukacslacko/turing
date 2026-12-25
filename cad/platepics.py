"""pictures of all plates for the guide: platepics.py <out dir> [plate numbers]"""
import sys,json; import plates as pl; from render import *; from solid import *; from reg import PARTS
from multiprocessing import Pool
def pic(a):
    i,name,items,col,out=a; S=Scene(); bed=box3(0,0,-3.,256,256,-.02); S.add(bed,'#d9dbe0')
    for v,f in items: S.add((v,f),col)
    v=S.view(-90,58,1500,1130,margin=1.02); S.render(v,ao=24,lw=1.2).save('%s/plate_%02d.png'%(out,i)); return i
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); L_=pl.layout(); w=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(L_)); J=[]
    C=dict(cream='#EFE6CF',yellow='#FFC91F',blue='#2456E6',red='#E63B16',black='#4a4945',any='#FFC91F')
    for i in w: J.append((i,L_[i]['name'],[mesh(pl.placed(*q)) for q in L_[i]['put']],C[L_[i]['colour']],out))
    with Pool(3) as p:
        for i in p.imap_unordered(pic,J): print(i,end=' ',flush=True)
