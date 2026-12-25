"""where in the turn do the big forces happen: filtered (2 ms) slider force and drum torque per 5 deg bin, with the contact partners at the peaks"""
import sys,os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/sim')
from peak import *
def run1(a):
    kw,turns=a; c,L_,nxt=setup(kw); r=nxt(); c.rule(r); sw=False; k=c.phi; B=np.zeros((72,4)); who={}; al=c.dt/2.; fs=td=0.
    while c.turn<turns:
        c.step(); f=c.d.qfrc_constraint
        if c.phi<1: sw=False
        fs+=al*(f[c.adr['S'][1]]-fs); td+=al*(abs(f[c.adr['D1'][1]])+abs(f[c.adr['D2'][1]])-td); b=int(c.phi//5)%72
        if c.phi>3 or c.turn>0:
            for j,v in enumerate((fs,-fs,td,abs(fs*c.ds)+td)):
                if v>B[b,j]:
                    B[b,j]=v
                    if j<3 and v>(12,12,150)[j]: who[b,j]=(round(c.phi,1),c.turn,{k_:[round(float(x),1) for x in q] for k_,q in contacts(c).items() if set(k_)&({'S','K','GP','B'} if j<2 else {'star'})})
        if not sw and c.phi>=cams.T['belt']: sw=True; L_.step(r); r=nxt(); c.rule(r)
    return kw,B,who
if __name__=='__main__':
    J=[(dict(mu=m,rps=s,seed=sd,dy=0.,dx=0.),7) for m,s,sd in((.3,1.,3),(.45,1.,0),(.45,1.,5),(.45,.5,1),(.6,1.,2),(.6,1.,5),(.6,1.5,7),(.45,1.5,6),(.6,.5,5))]
    with Pool(9) as p: R=p.map(run1,J,chunksize=1)
    for kw,B,who in R:
        print(kw['mu'],kw['rps'],kw['seed'],'max push %.1f N at %d, max lift %.1f N at %d, drum %.0f Nmm at %d, crank torque %.0f Nmm at %d'%(B[:,0].max(),5*B[:,0].argmax(),B[:,1].max(),5*B[:,1].argmax(),B[:,2].max(),5*B[:,2].argmax(),B[:,3].max(),5*B[:,3].argmax()))
        for j in range(3):
            b=int(B[:,j].argmax())
            if (b,j) in who: print('    ',('push','lift','drum')[j],str(who[b,j])[:420])
