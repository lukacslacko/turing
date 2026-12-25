"""Small picture of every printed part for the guide: thumbs.py <out dir> [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
VIEW={'side_plate_power':(-90,62),'side_plate_far':(-90,62),'outer_plate':(-90,62),'deck':(-60,42),'gate_power':(-25,50),'gate_far':(-25,50),'slider':(-25,50),'hook':(-25,50),'tie_long':(-60,35),'tie_short':(-60,35),'tape_segment':(-35,32),'strip_8':(-35,40),'bar':(-70,48),'equaliser_bar':(-60,35),'belt_tube':(-60,35),'idler_tube':(-60,35),'drum_tube':(-60,35),'bell_stand':(-35,30)}
COLOUR={'cream':'#EFE6CF','yellow':'#FFC91F','blue':'#2456E6','red':'#E63B16','black':'#55534c'}
def init():
    global pl,R,PARTS,mesh
    import plates as pl, render as R; from reg import PARTS; from solid import mesh; pl.layout()
def one(a):
    n,out=a; S=R.Scene(); S.add(PARTS[n]['solid'],COLOUR['yellow' if n.startswith('fit_') else pl.colour(PARTS[n])]); az,el=VIEW.get(n,(-60,38)); v=S.view(az,el,420,300,margin=1.06); S.render(v,ss=2,ao=24,lw=1.1).save('%s/%s.png'%(out,n)); return n
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); init(); w=sys.argv[2].split(',') if len(sys.argv)>2 else list(PARTS)
    with Pool(6,init) as p:
        for n in p.imap_unordered(one,[(x,out) for x in w],chunksize=4): pass
    print(len(w),'thumbs')
