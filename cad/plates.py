"""Packs every printed part onto P1S plates (one colour per plate), writes the part STLs, slices with Bambu Studio.
plates.py pack | plates.py slice [plate numbers]"""
import sys,os,json,re,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from params import *; from solid import *; from reg import PARTS,STEEL,COL
import machine as mc, p_deck as dk, p_belt as pb, p_drive as dr, p_frame as fr, p_mover as mv, p_cell as pc, bambu
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=ROOT+'/out'
BED=256.; EDGE=2.5; GAPP=3.5; EXC=(18.5,28.5)                      # printable square, margin, gap between parts, corner kept free by the printer
FIL={'cream':'#EFE6CF','yellow':'#FFC91F','blue':'#2456E6','red':'#E63B16','black':'#2B2A27'}
MAP={'frame':'cream','white':'cream','yellow':'yellow','blue':'blue','red':'red','dark':'black','grey':'black','green':'blue'}
def colour(p): k=[c for c,h in COL.items() if h==p['color']][0]; return MAP[k]
def fit_test():
    """small pieces that show within an hour whether the printer hits the fits"""
    chip=rnd(rect(0,0,96,40),3); h=[mov(fr.ear(rect(-5.2,-5.2,5.2,5.2)),84,20),mov(circ(dr.JR,0,0,96),13,20),mov(ribhole(ROD_L),33,30),mov(circ((ROD_L+FIT_RUN)/2),33,12),mov(ribhole(ROD_S),46,30),mov(circ((ROD_S+FIT_RUN)/2),46,12),mov(ribhole(ROD_M),63,29),mov(circ((ROD_M+FIT_RUN)/2),63,11)]
    c=ext(chip.difference(U(*h)),SP_T,foot=.4)
    cell=dk.cell_block(0,0).translate((0,0,35.)); bar=pb.bar()^box3(-32.,-20,-1,-1.,20,20)
    bar=bar.translate((16.5,0,0))
    return dict(fit_chip=c,fit_cell=cell,fit_bar=bar,fit_tube=dr.tube(34.),fit_tie=fr.tie(10.)^box3(-12.,-20,-1,60,20,30))
def rects(items):
    """items: list of (name,w,h). skyline-free greedy packing on free rectangles; returns list of plates [(name,x,y,rot)]"""
    plates=[]
    items=sorted(items,key=lambda q:-max(q[1],q[2])*1000-min(q[1],q[2]))
    def fresh(): return dict(free=[(EXC[0],EDGE,BED-EDGE,BED-EDGE),(EDGE,EXC[1],BED-EDGE,BED-EDGE)],put=[])
    def split(P,x,y,w,h):
        n=[]
        for a,b,c,d in P['free']:
            if x>=c or x+w<=a or y>=d or y+h<=b: n.append((a,b,c,d)); continue
            if x>a: n.append((a,b,x,d))
            if x+w<c: n.append((x+w,b,c,d))
            if y>b: n.append((a,b,c,y))
            if y+h<d: n.append((a,y+h,c,d))
        n=[r for r in n if r[2]-r[0]>4 and r[3]-r[1]>4]; P['free']=[r for i,r in enumerate(n) if not any(j!=i and s[0]<=r[0] and s[1]<=r[1] and s[2]>=r[2] and s[3]>=r[3] and (s!=r or j<i) for j,s in enumerate(n))]
    for name,w,h in items:
        best=None
        for i,P in enumerate(plates+[None]):
            Q=P or fresh()
            for a,b,c,d in Q['free']:
                for rt in(0,1):
                    ww,hh=(h,w) if rt else (w,h)
                    if ww<=c-a+(GAPP if c>=BED-EDGE-.01 else 0) and hh<=d-b+(GAPP if d>=BED-EDGE-.01 else 0):      # the gap may stick out over the edge of the bed
                        s=(i,round(d if False else b+hh),round(min(c-a-ww,d-b-hh),1),a)
                        if best is None or s<best[0]: best=(s,i,a,b,ww,hh,rt)
            if best and best[1]==i: break
        assert best,name
        _,i,x,y,ww,hh,rt=best
        if i==len(plates): plates.append(fresh())
        plates[i]['put'].append((name,x,y,rt)); split(plates[i],x,y,ww,hh)
    return [p['put'] for p in plates]
BIG={'side_plate_power':'whole','side_plate_far':'whole'}
def layout():
    mc.build(); L_=[]; bb={k:p['solid'].bounding_box() for k,p in PARTS.items()}; by={}
    ft=fit_test()
    for k,s in ft.items(): PARTS[k]=dict(solid=s,place=[],color=COL['yellow'],n=1,note='fit test',infill=None,brim=False); bb[k]=s.bounding_box()
    t=[k for k in ft]+['bushing_plate','sleeve_6.8','lever','strip_1','link_I','link_O','link_O','test_1','write_1','wedge']
    L_.append(dict(name='Fit test',colour='any',put=rects([(k,bb[k][3]-bb[k][0]+GAPP,bb[k][4]-bb[k][1]+GAPP) for k in t])[0]))
    for k in BIG:
        b=bb[k]; w,h=b[3]-b[0],b[4]-b[1]; L_.append(dict(name=k.replace('_',' ').capitalize(),colour='cream',put=[(k,BED-.7-w,BED-.7-h,2)]))
    for k,p in PARTS.items():
        if k in BIG or k in ft: continue
        by.setdefault(colour(p),[]).extend([(k,bb[k][3]-bb[k][0]+GAPP,bb[k][4]-bb[k][1]+GAPP)]*p['n'])
    for c in('cream','yellow','blue','red','black'):
        pl=rects(by[c]); 
        for i,q in enumerate(pl): L_.append(dict(name='%s %d'%(c.capitalize(),i+1),colour=c,put=q))
    import programs; K=pb.all_keys(); e=programs.extra()[1]
    for k in K:
        if k not in PARTS: PARTS[k]=dict(solid=K[k],place=[],color=COL['blue' if k.startswith('test') else 'red' if k.startswith('write') else 'yellow'],n=0,note='',infill=None,brim=False)
        bb[k]=K[k].bounding_box()
    # optional: keys for the other example programs and at least two of every kind
    for nm,c,f in(('Extra test keys','blue',lambda k: k.startswith('test')),('Extra write keys','red',lambda k: not k.startswith('test'))):
        L_.append(dict(name=nm,colour=c,put=rects([(k,bb[k][3]-bb[k][0]+GAPP,bb[k][4]-bb[k][1]+GAPP) for k in K if f(k) for _ in range(max(2,e.get(k,0)+(e.get(k,0)<9)))])[0],optional=True))
    return L_
def placed(name,x,y,rt):
    s=PARTS[name]['solid']; s=s.rotate((0,0,{0:0,1:90,2:180}[rt])); b=s.bounding_box(); return s.translate((x-b[0],y-b[1],-b[2]))
def check(L_):
    from collections import Counter
    n=Counter(k for P in L_ if P['name']!='Fit test' and not P.get('optional') for k,*_ in P['put'])
    for k,p in PARTS.items():
        if not k.startswith('fit_') and n[k]!=p['n']: print('COUNT',k,n[k],p['n'])
    for P in L_:
        B=[]; ex=box3(0,0,-1,18,28,300)
        for q in P['put']:
            s=placed(*q); b=s.bounding_box()
            if b[0]<.3 or b[1]<.3 or b[3]>BED-.3 or b[4]>BED-.3: print('OUTSIDE',P['name'],q,[round(v,1) for v in b])
            if (s^ex).volume()>0: print('CORNER',P['name'],q)
            B.append((q[0],b))
        for i in range(len(B)):
            for j in range(i):
                a,b=B[i][1],B[j][1]
                if a[0]<b[3]+2 and b[0]<a[3]+2 and a[1]<b[4]+2 and b[1]<a[4]+2: print('CLOSE',P['name'],B[i][0],B[j][0])
SET=dict(wall_loops='3',sparse_infill_density='15%',sparse_infill_pattern='gyroid',top_shell_layers='4',bottom_shell_layers='4',enable_support='0',brim_type='no_brim',layer_height='0.2',elefant_foot_compensation='0.15')
STRONG=dict(SET,wall_loops='4',sparse_infill_density='25%')
SOLID=dict(SET,wall_loops='4',sparse_infill_density='100%',sparse_infill_pattern='zig-zag')          # the gates fall by their own weight, so they must be heavy          # small working parts: keys, links, levers, gears, shafts
def slug(n): return n.lower().replace(' ','_')
def stls(i,P,tag=''):
    """write the STLs of one plate, every piece at its place"""
    d=OUT+'/tmp/%s%02d'%(tag,i); shutil.rmtree(d,ignore_errors=True); os.makedirs(d); files=[]; cnt={}
    for q in P['put']:
        cnt[q[0]]=cnt.get(q[0],0)+1; f='%s/%s_%d.stl'%(d,q[0],cnt[q[0]]); save_stl(placed(*q),f); files.append(f)
    return d,files
def prep(i,P,sets,tag=''):
    """write the STLs of one plate and the settings; returns the job for one()"""
    d,files=stls(i,P,tag)
    c='yellow' if P['colour']=='any' else P['colour']; cfg=bambu.presets(d+'/cfg',sets,dict(filament_colour=[FIL[c]],default_filament_colour=[FIL[c]]))
    o='%s/plates/%02d_%s.3mf'%(OUT,i,slug(P['name'])) if not tag else d+'/plate.3mf'; os.makedirs(os.path.dirname(o),exist_ok=True); return i,files,o,cfg
def one(a):
    i,files,o,cfg=a
    if os.path.exists(o): os.remove(o)
    t=os.path.dirname(files[0])+'/slice'; os.makedirs(t,exist_ok=True); q=t+'/'+os.path.basename(o)          # every run needs its own folder, the slicer keeps its temporary gcode there
    r=bambu.slice_plate(files,q,cfg)
    if not os.path.exists(q): return i,None,(r.stdout+r.stderr)[-900:]
    if q!=o: shutil.move(q,o)
    return i,bambu.info(o),r.returncode
def settings(P): return SET if P['name'] in('Side plate power','Side plate far','Yellow 1') else SOLID if any(q[0]=='gate_power' for q in P['put']) else STRONG
if __name__=='__main__':
    L_=layout(); check(L_)
    if sys.argv[1]=='pack':
        from collections import Counter
        for i,P in enumerate(L_):
            m=sum(PARTS[k]['solid'].volume() for k,*_ in P['put'])*1.24e-3; print('%2d %-18s %-7s %3d parts, %4.0f g if solid, height %.0f: %s'%(i,P['name'],P['colour'],len(P['put']),m,max(PARTS[k]['solid'].bounding_box()[5] for k,*_ in P['put']),', '.join('%s x%d'%z for z in Counter(k for k,*_ in P['put']).items())))
        json.dump(L_,open(OUT+'/layout.json','w'))
    if sys.argv[1]=='slice':
        from multiprocessing import Pool
        w=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(L_)); J=[prep(i,L_[i],settings(L_[i])) for i in w]; R={}
        with Pool(3) as p:
            for i,inf,rc in p.imap_unordered(one,J):
                if inf is None: print(i,'FAILED',rc); continue
                t=float(inf['time'][0]) if inf['time'] else 0; g=float(inf['weight'][0]) if inf['weight'] else 0; R[i]=dict(name=L_[i]['name'],colour=L_[i]['colour'],time=t,weight=g,warn=inf['warn']); print('%2d %-18s %2dh%02d  %5.0f g'%(i,L_[i]['name'],t//3600,t%3600//60,g),inf['warn'],flush=True)
        f=OUT+'/plates.json'; old={int(k):v for k,v in json.load(open(f)).items()} if os.path.exists(f) else {}; old.update(R); json.dump(old,open(f,'w'),indent=1)
        print('total %.1f h, %.0f g'%(sum(v['time'] for v in old.values())/3600,sum(v['weight'] for v in old.values())))
    if sys.argv[1]=='stl':
        os.makedirs(OUT+'/parts',exist_ok=True)
        for k,p in PARTS.items(): save_stl(p['solid'],OUT+'/parts/%s_x%d.stl'%(k,p['n'] or 1))
