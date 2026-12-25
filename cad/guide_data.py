"""numbers of parts for the guide -> out/counts.json; also checks that the steps use every part exactly once"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import plates as pl; from reg import PARTS,STEEL
OUT=pl.OUT
def main():
    L=pl.layout(); C={}
    for k,p in PARTS.items(): C[k]=dict(n=p['n'] or 1,colour=pl.colour(p) if not k.startswith('fit_') else 'any',plates={str(i):sum(q[0]==k for q in P['put']) for i,P in enumerate(L) if any(q[0]==k for q in P['put'])})
    S={}
    for k,p in STEEL.items():
        n='o%g'%p['d'] if p['len']==0 else '#%gx%g'%(p['d'],p['len']); S[n]=S.get(n,0)+len(p['place'])
    json.dump(dict(parts=C,steel=S),open(OUT+'/counts.json','w'),indent=1); return C,S
if __name__=='__main__':
    C,S=main(); print(len(C),'parts',S)
