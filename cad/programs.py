"""Example programs. rule = tests (S1,S2,T), writes (S1,S2,T,M), bell. '.' = no key, two symbols = either one fits.
Runs them exactly like the machine does (one bar per turn, belt goes round) and counts the keys."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
NB=24
P={}
P['add']=dict(name='Add one',state=('0','_'),head=6,tape={3:'1',4:'0',5:'1',6:'1'},start_head=3,
  text='Adds one to a binary number. The head runs to the right end of the number, then carries to the left. Rings when done.',
  rules=[('0','.','01','.','.','.','R',0),('0','.','_','1','.','.','L',0),('1','.','1','.','.','0','L',0),('1','.','0_','_','.','1','.',1)])
P['beaver']=dict(name='Busy beaver, 2 states and 3 symbols',state=('0','_'),tape={},start_head=6,
  text='The longest running halting machine with two states and three symbols: 38 steps on an empty tape, nine cells filled at the end. Rings when it halts.',
  rules=[('0','.','_','1','.','0','R',0),('0','.','0','1','.','1','L',0),('0','.','1','_','.','0','R',1),('1','.','_','0','.','1','L',0),('1','.','0','.','.','1','R',0),('1','.','1','.','.','0','L',0)])
P['parity']=dict(name='Even or odd',state=('0','_'),tape={3:'1',4:'0',5:'1',6:'1',7:'0'},start_head=3,
  text='Counts the ones of a binary number while the head runs to the right, and writes 0 (even) or 1 (odd) behind it. S2 is the counter: 0 or blank = even, 1 = odd.',
  rules=[('0','0_','1','.','1','.','R',0),('0','1','1','.','0','.','R',0),('0','.','0','.','.','.','R',0),('0','0_','_','_','.','0','.',1),('0','1','_','_','.','1','.',1)])
P['sort']=dict(name='Sort: zeros first',state=('0','_'),tape={3:'1',4:'0',5:'1',6:'0',7:'0'},start_head=3,
  text='Sorts a row of zeros and ones by swapping neighbours until every 0 stands left of every 1. Rings when it is sorted.',
  rules=[('0','_','0','.','.','.','R',0),('0','_','1','1','.','.','R',0),('1','_','1','.','.','.','R',0),('1','_','0','.','0','1','L',0),
         ('1','0','1','0','1','0','L',0),('0','1','1','1','_','.','R',0),('0','1','0_','.','_','.','R',0),('01','_','_','_','.','.','.',1)])
def order(rules):
    r=NB//len(rules); return [i%len(rules) if i<r*len(rules) else None for i in range(NB)]
def fits(t,v): return t=='.' or v in t
def run(p,limit=4000,cells=16,trace=False):
    tape=['_']*cells; 
    for k,v in p['tape'].items(): tape[k]=v
    st=list(p['state']); h=p['start_head']; o=order(p['rules']); steps=0; seen=[h]; idle=0; first=None; amb=0
    for t in range(limit):
        k=o[t%NB]
        if k is None: continue
        r=p['rules'][k]; m=[i for i,q in enumerate(p['rules']) if all(fits(a,b) for a,b in zip(q[:3],(st[0],st[1],tape[h])))]; amb=max(amb,len(m))
        if not m: return dict(turns=t,steps=steps,tape=''.join(tape),state=''.join(st),head=h,span=(min(seen),max(seen)),amb=amb,bell=first)
        if k in m:
            for i in(0,1):
                if r[3+i]!='.': st[i]=r[3+i]
            if r[5]!='.': tape[h]=r[5]
            h+={'R':1,'L':-1,'.':0}[r[6]]; steps+=1; seen.append(h)
            if r[7]: first=t+1
            if trace: print(t+1,k,''.join(st),''.join(tape),h)
    return dict(turns=limit,steps=steps,tape=''.join(tape),state=''.join(st),head=h,span=(min(seen),max(seen)),amb=amb,bell=first,note='no halt')
def keys(p):
    c=Counter()
    for k in order(p['rules']):
        if k is None: continue
        r=p['rules'][k]
        for v in r[:3]:
            if v!='.': c['test_'+v]+=1
        for v in r[3:7]:
            if v!='.': c['write_'+{'L':'0','R':'1'}.get(v,v)]+=1
        c['bell_key']+=r[7]
    return c
def extra():
    """keys that are missing for the other programs when the add-one set is there"""
    b=keys(P['add']); e=Counter()
    for k,p in P.items():
        for n,v in keys(p).items(): e[n]=max(e[n],v-b[n])
    return b,Counter({k:v for k,v in e.items() if v>0})
if __name__=='__main__':
    for k,p in P.items(): print(k,len(p['rules']),run(p),dict(keys(p)))
    print('base',extra()[0]); print('extra',extra()[1])
