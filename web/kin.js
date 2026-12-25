'use strict';
/* Motion of the machine: the same formulas and tables as cad/kin.py (checked against it with web/test.sh), and the logic of a program run.
   Matrices are 3x4, row by row, in millimetres. x: away from the crank, y: to the left of the person at the crank, z: up. */
(function(root){
const M=root.MODEL,C=M.C,T=C.T,TAB=M.tab,NB=C.NBAR,R=Math.PI/180,TH=C.TH;
const ID=()=>[1,0,0,0,0,1,0,0,0,0,1,0], tr=(x,y,z)=>[1,0,0,x,0,1,0,y,0,0,1,z];
function mul(a,b){const o=new Array(12);for(let r=0;r<3;r++){const i=r*4,a0=a[i],a1=a[i+1],a2=a[i+2];o[i]=a0*b[0]+a1*b[4]+a2*b[8];o[i+1]=a0*b[1]+a1*b[5]+a2*b[9];o[i+2]=a0*b[2]+a1*b[6]+a2*b[10];o[i+3]=a0*b[3]+a1*b[7]+a2*b[11]+a[i+3]}return o}
const rotx=(d,y=0,z=0)=>{const c=Math.cos(d*R),s=Math.sin(d*R);return[1,0,0,0,0,c,-s,y-c*y+s*z,0,s,c,z-s*y-c*z]};
const roty=(d,x=0,z=0)=>{const c=Math.cos(d*R),s=Math.sin(d*R);return[c,0,s,x-c*x-s*z,0,1,0,0,-s,0,c,z+s*x-c*z]};
const wrap=a=>((a%360)+360)%360,clamp=(v,a,b)=>v<a?a:v>b?b:v;
const look=(t,u)=>{u=clamp(u,0,t.length-1);const i=Math.min(t.length-2,Math.floor(u)),f=u-i;return t[i]*(1-f)+t[i+1]*f};
const slider=a=>look(TAB.slider,wrap(a)*2);
const gateMatch=a=>{a=wrap(a);const s=slider(a);return a<(T.f1+T.l0)/2?(s<12.8?s:Math.max(12.8,s-C.LOST)):Math.min(s,C.DIP)};
const adv=a=>look(TAB.adv,wrap(a));
function hookAngle(d,r=.3){const u=clamp((d-C.D_OUT)/(C.D_IN-C.D_OUT),0,1),v=1/(1-r),s=u<r?v*u*u/2/r:u<1-r?v*(u-r/2):1-v*(1-u)**2/2/r;return C.KOUT*(1-s)}
function hammer(d,bell){if(!bell)return 0;const[z0,,pz,ax,az,rt]=C.HM,ra=Math.hypot(ax,az),a0=Math.atan2(az,ax)/R,s=(z0-d-pz-rt)/ra;return s>=Math.sin(a0*R)?0:Math.asin(clamp(s,-1,1))/R-a0}
const starAngle=d=>{d=clamp(d,-45,45)*R;return Math.atan2(C.RPIN*Math.sin(d),C.CT-C.RPIN*Math.cos(d))/R};
function ballDrop(th){let s=1e9;for(const k of[-1,0,1])s=Math.min(s,Math.abs(th-k*TH)*R*C.R2);const f=s*Math.tan(C.NOTCH_A*R),N=C.NOTCH;return Math.abs(th)<TH&&f>=N*.75?N-N*.25*Math.exp(-(f-N*.75)/(N*.25)):f}
const lever=(p,t,d)=>t==null||p===t?p*TH:look(TAB.follow[p+','+t],d/.2);
const mlim=(th,phi)=>{const a=wrap(phi),i=Math.min(359,Math.floor(a)),f=a-i,q=TAB.ml;return clamp(th,q[i][0]*(1-f)+q[i+1][0]*f,q[i][1]*(1-f)+q[i+1][1]*f)};
/* pose of place m of the belt (0 = reading station) at phase f (0..1) */
function pose(m,f){m=((m%NB)+NB)%NB;const u=clamp(f,0,1)*40,i=Math.min(39,Math.floor(u)),g=u-i,b=TAB.belt,p=(i*NB+m)*3,q=p+NB*3;return[b[p]*(1-g)+b[q]*g,b[p+1]*(1-g)+b[q+1]*g,b[p+2]*(1-g)+b[q+2]*g]}
const link=(m,f)=>{const[y,z,a]=pose(m,f);return mul(tr(0,y,C.ZD+z),rotx(a))};
/* turn: {match, stop, S1:[before,after|null], S2, tape:[[before,after|null] x16], M, Mprev, bell, n, off (tape offset in mm)} */
function state(phi,t){
 const m=t.match,d=m?gateMatch(phi):Math.min(slider(phi),t.stop||3.9),down=phi<(T.f1+T.l0)/2,G={fix:ID(),slider:tr(0,0,-slider(phi)),gate:tr(0,0,-d)},A=C.AX,rx=(a,k)=>rotx(a,A[k][0],A[k][1]);
 G.depth=d;G.hook=mul(tr(0,0,-d),rotx(hookAngle(d),C.KP[0],C.KP[1]));G.EQ=rx(-d/(C.MG*C.ZPEQ/2)/R,'EQ');G.crank=rx(phi,'C');G.D1=rx(-phi,'D1');G.D2=rx(phi,'D2');G.G=rx(-phi,'G');
 G.HM=rotx(hammer(d,t.bell),C.HM[1],C.HM[2]);const a=t.f==null?adv(phi):t.f,n=t.n||0;G.DR=rx(45*(a+n%8)+C.DR0,'DR');G.ID=rx(45*(a+n%8)+C.ID0,'ID');
 const now=(p,q)=>!m?p*TH:down?lever(p,q,d):(q==null?p:q)*TH;
 for(const k of['S1','S2']){const[p,q]=t[k],th=now(p,q);G[k]=roty(th,C.LANE[k]);G['b'+k]=tr(0,0,-ballDrop(th))}
 const mk=m?t.M||0:0,pr=t.Mprev||0;let th=0;
 if(phi<60&&pr){th=mlim(pr*TH,phi);if(phi>T.re1-360+3)th=0}else if(mk)th=mlim(down?lever(0,mk,d):mk*TH,phi);
 G.M=roty(th,C.LANE.M);G.bM=tr(0,0,-ballDrop(th));const ix=mk?starAngle(phi-T.star)+45:0,st=-mk*ix,ty=-st*R*C.TGZ*5/Math.PI/2,y=(t.off||0)+ty;
 G.star=mul(tr(-C.FK*Math.sin(th*R),0,0),rx(st,'ST'));G.tgear=rx(st,'ST');G.tape=tr(0,y,0);G.ty=y;
 for(let i=0;i<16;i++){const[p,q]=t.tape?t.tape[i]:[0,null],h=now(p,q);G['T'+i]=mul(tr(0,y,0),roty(h,C.LANE.T));G['bT'+i]=tr(0,y,-ballDrop(h))}
 for(let i=0;i<NB;i++){const L=link(i+n,a);G['L'+i]=L;G['B'+i]=(i+n)%NB===0&&phi<T.belt-68?mul(tr(0,0,-d),L):L}
 return G}
/* ---- a program on the belt */
const VAL={'0':-1,'_':0,'1':1},SYM={'-1':'0','0':'_','1':'1'};
class Run{
 constructor(p){this.p=p;this.reset()}
 reset(){const p=this.p,k=Math.floor(NB/p.rules.length)*p.rules.length;this.order=Array.from({length:NB},(_,i)=>i<k?i%p.rules.length:null);this.n=0;this.S=[p.state[0],p.state[1]];this.cell=Array(16).fill('_');for(const c in p.tape)this.cell[11-c]=p.tape[c];this.k=p.start_head;this.Mprev=0;this.steps=0;this.rang=false;this.halt=false;this.t=this.plan()}
 fits(r){const v=[this.S[0],this.S[1],this.cell[11-this.k]];return[0,1,2].map(i=>r[i]==='.'?null:r[i].includes(v[i]))}
 /* everything this turn will do */
 plan(){const j=this.order[this.n%NB],r=j==null?null:this.p.rules[j],f=r?this.fits(r):[null,null,null],m=!f.includes(false),v=c=>c==='.'||!r||!m?null:VAL[c],h=11-this.k,mv=r&&m?{R:1,L:-1,'.':0}[r[6]]:0;
  return{n:this.n,rule:j,r,fit:f,match:m,stop:3.9,S1:[VAL[this.S[0]],r?v(r[3]):null],S2:[VAL[this.S[1]],r?v(r[4]):null],tape:this.cell.map((c,i)=>[VAL[c],i===h&&r?v(r[5]):null]),M:mv,Mprev:this.Mprev,bell:!!(r&&m&&r[7]),off:20*(this.k-5),head:h}}
 next(){const t=this.t,g=q=>SYM[String(q[1]==null?q[0]:q[1])];this.S=[g(t.S1),g(t.S2)];this.cell=t.tape.map(g);if(t.r&&t.match){this.steps++;this.rang=this.rang||t.bell}this.k=clamp(this.k+t.M,0,11);this.Mprev=t.M;this.n++;this.check();this.t=this.plan();return this.t}
 /* does any rule fit now? */
 check(){const v=[...this.S,this.cell[11-this.k]];this.halt=!this.p.rules.some(r=>[0,1,2].every(i=>r[i]==='.'||r[i].includes(v[i])))}
}
root.KIN={state,mul,tr,rotx,roty,link,pose,slider,adv,ID,Run,VAL,SYM,clamp,wrap};
if(typeof module!=='undefined')module.exports=root.KIN;
})(typeof window!=='undefined'?window:globalThis);
