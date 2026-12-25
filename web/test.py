"""web/kin.js against cad/kin.py on random turns; programs against cad/programs.py"""
import sys,os,json,subprocess; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/cad')
import numpy as np, kin, programs as pr
g=np.random.default_rng(5); J=[]; O=[]
for k in range(60):
    v=lambda: int(g.integers(-1,2)); w=lambda: None if g.random()<.4 else v(); m=bool(g.random()<.7); phi=round(float(g.choice([g.uniform(0,360),g.uniform(0,125),g.uniform(230,350)])),2); h=6; tp=[(v(),w() if i==h else None) for i in range(16)]
    t=dict(match=m,stop=3.9,S1=(v(),w()),S2=(v(),w()),M=v() if m else 0,Mprev=v(),bell=bool(g.random()<.3),n=int(g.integers(0,50)),tape=tp); G=kin.state(phi,t); J.append(dict(phi=phi,t=t)); O.append({q:np.asarray(a).ravel().tolist() for q,a in G.items()})
js='''const fs=require('fs');globalThis.window=globalThis;eval(fs.readFileSync(process.argv[1]+'/web/model.js','utf8').replace(/window\\./,'globalThis.'));globalThis.MODEL=globalThis.MODEL;require(process.argv[1]+'/web/kin.js');
const J=JSON.parse(fs.readFileSync(0,'utf8'));const P=MODEL.prog.map(p=>{const r=new KIN.Run(p);let b=null,n=0;while(n++<400&&!r.halt){const t=r.t;if(t.bell&&b==null)b=t.n+1;r.next()}return[p.id,r.n,r.steps,b,r.S.join(''),r.cell.slice(0,12).reverse().join(''),r.k]});
console.log(JSON.stringify({s:J.map(j=>KIN.state(j.phi,j.t)),P}))'''
o=json.loads(subprocess.run(['node','-e',js,R],input=json.dumps(J),capture_output=True,text=True,check=True).stdout); worst={}
for j,a,b in zip(J,O,o['s']):
    for q in a: e=float(np.abs(np.array(a[q])-np.array(b[q])).max()); worst[q[:2]]=max(worst.get(q[:2],(0,))[:1]+(0,)) if False else max(worst.get(q[:2],(0.,None)),(e,(j['phi'],j['t']['n'])),key=lambda z:z[0])
print('largest difference (mm or matrix entry):',{k:round(v[0],3) for k,v in sorted(worst.items(),key=lambda z:-z[1][0])})
for q in o['P']: r=pr.run(pr.P[q[0]]); print(q,'python:',r['turns'],r['steps'],r['bell'],r['state'],r['tape'][:12],r['head'])
