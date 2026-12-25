'use strict';
{
const $=i=>document.getElementById(i),K=KIN,C=MODEL.C,NB=C.NBAR,mul=K.mul,ease=u=>{u=K.clamp(u,0,1);return u*u*(3-2*u)},many=(n,w)=>`${n} ${w}${n===1?'':'s'}`;
const HEX=['#efe6cf','#ffc91f','#2456e6','#e63b16','#33312d'],STEEL='#aab2bd',LBL={S1:'S1',S2:'S2',T:'tape',M:'M',B:'bell'};
const cv=$('cv');let view,INST=[],KEYS=[],ALL=[],PM={},SM={};
/* ------------------------------------------------ parts */
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
function* load(){const V=new Int16Array(bytes(MODEL.V)),T=new Uint16Array(bytes(MODEL.T));let v=0,t=0,n=0;delete MODEL.V;delete MODEL.T;
 for(const p of MODEL.parts){const m=view.addMesh(V.subarray(v,v+p.nv*3),T.subarray(t,t+p.nt*3),p.k,p.o);m.p=p;v+=p.nv*3;t+=p.nt*3;PM[p.n]=m;m.q0=p.at.map((a,i)=>add(m,a[0],a.slice(1),HEX[p.c],p.n,i,p));if(++n%8===0)yield n/MODEL.parts.length}
 for(const s of MODEL.steel){const r=GLV.rodMesh(s.d,s.len),m=view.addMesh(r.q,r.t,r.k,r.o),p={n:s.n,l:s.len?`Steel rod ${s.d} × ${s.len} mm`:`Steel ball ${s.d} mm`,o:r.o,m:s.at.length,steel:1};SM[s.n]=m;m.p=p;m.q0=s.at.map((a,i)=>add(m,a[0],a.slice(1),STEEL,s.n,i,p))}}
function add(m,g,F,col,n,k,p){const o=p.o,q={g,F,c:GLV.lin(col),a:1,ta:1,hl:0,dim:0,clip:0,n,k,p,m:null,off:null,id:0,cx:F[0]*o[0]+F[1]*o[1]+F[2]*o[2]+F[3],cy:F[4]*o[0]+F[5]*o[1]+F[6]*o[2]+F[7]};m.inst.push(q);INST.push(q);return q}
const key=(k,bar,lane)=>{const[at,ix]=MODEL.keys[k],m=view.meshes[ix],L=['S1','S2','T','M','B'].indexOf(lane),q={g:'B'+bar,F:at[L],c:GLV.lin(HEX[m.p.c]),a:1,ta:1,hl:0,dim:0,clip:0,n:k,k:bar,p:m.p,lane,off:null,id:0,cx:0,cy:0};m.inst.push(q);KEYS.push(q)};
/* keys of a program: rule number j is read j turns from the start, it hangs on bar -j */
function dress(run){KEYS=[];for(const k in MODEL.keys)view.meshes[MODEL.keys[k][1]].inst=[];run.order.forEach((j,i)=>{if(j==null)return;const r=run.p.rules[j],b=(NB-i)%NB;['S1','S2','T'].forEach((l,x)=>{if(r[x]!=='.')key('test_'+r[x],b,l)});['S1','S2','T','M'].forEach((l,x)=>{const v={L:'0',R:'1'}[r[3+x]]||r[3+x];if(v!=='.')key('write_'+v,b,l)});if(r[7])key('bell_key',b,'B')});ALL=[...INST,...KEYS];ALL.forEach((q,i)=>q.id=i);wake()}
/* ------------------------------------------------ views */
const set=(...a)=>{const s=new Set(a);return q=>s.has(q.n)};
/* the pieces around the reading station stay whole when the machine is cut open */
const HOT=q=>{const n=run.n%NB,b=(NB-n)%NB,h='T'+run.t.head;return q.g==='B'+b||q.g==='L'+b||q.g===h||q.g==='b'+h||LEV.has(q.g)||GATE(q)},LEV=new Set(['S1','S2','M','bS1','bS2','bM']),GATE=set('gate_power','gate_far','hook','slider','lift_pin','hook_pivot','hook_guide_pin','cam_roller','cam_roller_axle'),
 STAR=set('move_lever','fork','recentre_arm','star','tape_gear','carrier_D1','carrier_D2','mid_lock','recentre_disc','move_tie','star_drive_pin','tape_segment'),BELL=set('bell_stand','bell_hammer','chime','bell_pivot','bell_weight','ball_5','bell_key');
/* cut: plane [normal, offset]; what lies on its negative side is taken away */
const VIEWS=[
 {id:'all',l:'Whole machine',az:219,el:20,d:1090,t:[-34,24,30]},
 {id:'read',l:'Test and write',az:-103,el:9,d:520,t:[-14,0,32],cut:[0,1,0,3],keep:HOT,dim:q=>HOT(q)?0:.42},
 {id:'hook',l:'Hook and gate',az:218,el:10,d:520,t:[-104,2,32],cut:[1,0,0,122.6],ghost:q=>q.n==='cam_disc'?.2:0},
 {id:'tape',l:'Tape drive',az:196,el:17,d:430,t:[-34,58,-20],cut:[1,0,0,86.2],ghost:q=>q.n==='recentre_disc'?.25:0,dim:q=>STAR(q)||q.g[0]==='T'?0:.5},
 {id:'belt',l:'Belt drive',az:212,el:12,d:600,t:[-120,60,86],ghost:q=>q.n==='outer_plate'?.2:0},
 {id:'bell',l:'Bell',az:236,el:20,d:330,t:[-72,-36,8],cut:[1,0,0,86.2],dim:q=>BELL(q)?0:.5}];
let sight=VIEWS[0],cam={az:231,el:28,d:1700,t:[-34,22,30]},goal={...VIEWS[0]},stageM=K.ID();
function go(v,keep){sight=v;tapped=null;if(!keep)goal={az:v.az,el:v.el,d:v.d,t:v.t.slice()};document.querySelectorAll('#views button').forEach(b=>b.setAttribute('aria-pressed',b.id==='v-'+v.id));wake()}
/* ------------------------------------------------ run */
const BP=(()=>{for(let p=125;p<260;p+=.5)if(K.state(p,{match:true,S1:[0,null],S2:[0,null],tape:null}).depth<26.7)return p})();
let mode='run',run,phi=0,playing=false,one=false,phase='';const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const TXT={'0':'0','1':'1','_':'blank'},w=v=>v.split('').map(c=>TXT[c]).join(' or '),speed=()=>.04*Math.pow(37.5,$('speed').value/100);
const TESTS=['S1','S2','T'],SETS=['S1','S2','T','M'];
function chips(r,f){const a=TESTS.map((l,i)=>r[i]==='.'?'':`<span class="k${f&&f[i]===false?' no':''}">${LBL[l]} ${w(r[i])}</span> `).join(''),b=(r[5]!=='.'?`<span class="k w">write ${w(r[5])}</span> `:'')+[3,4].map(i=>r[i]==='.'?'':`<span class="k w">S${i-2} ${w(r[i])}</span> `).join('')+(r[6]!=='.'?`<span class="k w">head ${r[6]==='R'?'right':'left'}</span> `:'')+(r[7]?'<span class="k b">ring</span>':'');return a+' → '+b}
function want(t){const v=[t.S1[0],t.S2[0],t.tape[t.head][0]].map(x=>TXT[K.SYM[x]]),i=t.fit.indexOf(false);return i<0?'':`${['S1','S2','the tape'][i]} is ${v[i]}, the key wants ${w(t.r[i])}`}
function caption(t,p){const keys=t.r?TESTS.filter((l,i)=>t.r[i]!=='.').map(l=>l==='T'?'the tape':l):[],list=keys.length>1?keys.slice(0,-1).join(', ')+' and '+keys.at(-1):keys[0];
 if(run.halt&&p<1)return run.rang?'The bell rang: finished. No rule fits any more.':'No rule fits any more: the machine has stopped.';
 if(!t.r)return p<216?'This bar has no keys. It goes down and up without doing anything.':'The belt brings the next bar.';
 if(p<1&&!playing)return 'At rest. A bar hangs over the levers. Press Play or turn the crank.';
 if(p<(t.match?40:36))return `The gates fall. The blue keys feel ${list}.`;
 if(!t.match&&p<216)return p<120?`No match: ${want(t)}. The bar stops on the lever, the hook stays out.`:'The slider went down alone. Nothing was written.';
 if(p<58)return 'It fits: every lever stands in a gap of its blue key, so the bar sinks deeper.';
 if(p<122){const r=t.r,a=[];if(r[5]!=='.')a.push('write '+w(r[5]));if(r[3]!=='.')a.push('set S1 to '+w(r[3]));if(r[4]!=='.')a.push('set S2 to '+w(r[4]));if(t.M)a.push('tip the M lever');if(t.bell)a.push('lift the bell hammer');return 'The hook has gripped. The crank now pulls the bar down: '+(a.length>1?a.slice(0,-1).join(', ')+' and '+a.at(-1):a[0])+'.'}
 if(p<219)return t.bell?'Up again. The hammer falls on the steel rod: the bell rings.':'Up again. The levers keep what was written.';
 return t.M?`The belt brings the next bar. The star turns a quarter and pulls the tape one cell to the ${t.M>0?'left':'right'}.`:'The belt brings the next bar. The tape stays.'}
function panel(){const t=run.t,p=run.p,wr=t.match&&phi>110;$('tape').querySelectorAll('button').forEach((b,c)=>{const q=t.tape[11-c],v=K.SYM[wr&&q[1]!=null?q[1]:q[0]];b.dataset.v=v;b.textContent=v==='_'?'':v;b.toggleAttribute('data-h',c===run.k);b.setAttribute('aria-label',`Cell ${c}: ${TXT[v]}`)});
 for(const[i,k]of[[1,'S1'],[2,'S2']]){const q=t[k];$('s'+i).innerHTML=`State ${k}<b>${TXT[K.SYM[wr&&q[1]!=null?q[1]:q[0]]]}</b>`}
 $('pn').textContent=p.name;$('pt').textContent=p.text;const show=phi>40;if($('rules').childElementCount!==p.rules.length||$('rules').dataset.p!==p.id){$('rules').dataset.p=p.id;$('rules').innerHTML=p.rules.map((r,i)=>`<li><b>${i+1}</b><span>${chips(r)}</span></li>`).join('')}
 [...$('rules').children].forEach((li,i)=>{const on=i===t.rule;li.toggleAttribute('aria-current',on);if(on)li.setAttribute('aria-current','true');li.dataset.r=on&&show?(t.match?'y':'n'):'';const s=chips(p.rules[i],on&&show?t.fit:null);if(li._s!==s){li._s=s;li.lastChild.innerHTML=s}});
 $('res').textContent=run.halt&&phi<1?(run.rang?'Finished: the bell rang. ':'Stopped. ')+`${many(run.steps,'step')} in ${many(run.n,'turn')}.`:`Turn ${run.n+1}, ${many(run.steps,'step')} so far.`}
let lastCap='';
function hud(){if(mode==='run'){const c=caption(run.t,phi);if(c!==lastCap)$('now').textContent=lastCap=c;const P=[[0,118],[118,216],[216,360]];document.querySelectorAll('#phase i').forEach((e,i)=>{const u=K.clamp((phi-P[i][0])/(P[i][1]-P[i][0]),0,1);e.style.width=u*100+'%';e.toggleAttribute('data-on',u>.25)});const f=phi>40?1:0,g=phi>110?1:0,k=run.n+'/'+f+g+(phi<1);if(k!==phase){phase=k;panel()}}
 $('dial').setAttribute('aria-valuenow',Math.round(phi));$('arm').setAttribute('transform',`rotate(${phi})`)}
function pick(id){run=new K.Run(MODEL.prog.find(p=>p.id===id));phi=0;play(false);dress(run);phase='';hud()}
function play(on){playing=on;$('play').textContent=on?'Pause':'Play';wake()}
/* the 5 mm steel rod, 90 mm long, held at its nodes: 2.8 kHz and its overtones */
let ac=null;const sound=()=>{try{ac=ac||new(window.AudioContext||window.webkitAudioContext)();ac.resume()}catch{}},ring=()=>{if(!ac||!$('snd').checked)return;const t=ac.currentTime;for(const[f,g,d]of[[2783,.16,1.3],[7670,.05,.5],[15040,.015,.2]]){const o=ac.createOscillator(),a=ac.createGain();o.frequency.value=f;a.gain.setValueAtTime(g,t);a.gain.exponentialRampToValueAtTime(1e-4,t+d);o.connect(a).connect(ac.destination);o.start(t);o.stop(t+d)}};
function turnBy(d){const p0=phi;phi+=d;if(phi<0)phi=0;if(run.t.bell&&p0<BP&&phi>=BP)ring();while(phi>=360){phi-=360;run.next();if(one||run.halt){one=false;phi=0;play(false);break}}}
/* ------------------------------------------------ build: every piece gets a list of moves on the time line (1 unit = 1 step) */
const STEPS=MODEL.steps,NS=STEPS.length,GZ=-95,HT=[0,-352,0],HP=[-150,0,0],HF=[160,0,0];let bt=0,bplay=false,addRun,BM=null,DUR=[],turnT=[];
const BC=[[-72,40,960,[-90,20,30]],[-70,38,900,[-90,40,20]],[-70,36,860,[-60,50,0]],[-74,34,980,[-20,20,30]],[-74,32,1080,[-10,10,30]],[-62,30,960,[-10,10,-10]],[128,40,620,[-55,45,-10]],[-72,34,1180,[0,10,30]],[208,18,1240,[-20,10,30]],[-60,26,620,[-50,10,20]],[219,14,1180,[0,0,30]],[222,16,900,[-60,0,30]],[222,14,640,[-105,10,30]],[218,13,900,[-120,40,30]],[218,13,900,[-120,50,50]],[181,2,760,[-120,50,30]],[218,15,1000,[-130,40,30]],[220,18,900,[-150,20,50]],[219,20,1000,[-60,20,30]],[-48,26,1080,[-20,-300,20]],[232,20,1200,[-30,-60,10]],[226,30,1000,[-330,-20,-60]],[222,34,980,[-60,0,90]],[219,30,1200,[-60,10,60]]];
function plan(){const sel=(n,k,s)=>(s?SM:PM)[n].q0[k];BM=new Map();const put=(q,t0,t1,from,to,fade)=>{let l=BM.get(q);if(!l)BM.set(q,l=[]);l.push({t0,t1,from,to,s:Math.floor(t0+1e-6)})},Z=[0,0,0],sum=(a,b)=>a.map((v,i)=>v+b[i]);
 STEPS.forEach((st,s)=>{const wt=m=>m[0]?.[0]?.[0]==='wedge'?.4:1;let W=0;for(const m of st.m)W+=typeof m==='string'?1.2:wt(m);W=Math.max(W,1);let u=.04;const du=.86/W;DUR[s]=2.2+W*.95;
  for(const m of st.m){const a=s+u,k=du*(typeof m==='string'?1.2:wt(m)),b=a+k*.86;u+=k;if(typeof m==='string'){turnT.push([m,a,b]);if(m==='tapein')for(const[q,l]of BM)if(l.at(-1).to===HT)put(q,a,b,HT,Z);continue}
   if(m[0]==='go'){for(const[n,i,x]of m[1])put(sel(n,i,x),a,b,BM.get(sel(n,i,x)).at(-1).to,Z);continue}
   const o=m[1];for(const[n,i,x]of m[0]){const q=sel(n,i,x),h={P:[HP,HP],Pp:[sum(HP,[-70,0,0]),HP],F:[HF,HF],Fp:[sum(HF,[70,0,0]),HF],tape0:[sum(HT,[0,0,30]),HT],tapeS:[sum(HT,[0,-190,0]),HT],tapeB:[sum(HT,[0,0,60]),HT],tapeL:[sum(HT,[0,0,80]),HT],tapeR:[sum(HT,[0,-350,0]),HT],tapeC:[sum(HT,n==='bowtie'?[0,0,-40]:n==='tape_cap_start'?[0,-60,0]:[0,60,0]),HT]}[o]||[o,Z];put(q,a,b,h[0],h[1])}}});
 DUR[18]=6;DUR[20]=5;DUR[21]=5;DUR[22]=11;DUR[23]=34;DUR[15]=3.5}
const el=i=>(13-i+NB*2)%NB;/* i-th link pair that goes in -> bar number */
const TAB=k=>[-355-(k%2)*150,(Math.floor(k/2)-5.5)*31,GZ+37];
/* chain time: 0..24; whole part = links pushed on, the rest: first adding, then moving */
const chainT=()=>bt<22?-1:bt<23?(bt-22)/.96*4:K.clamp(4+(bt-23)/.97*20,0,24);
function stageAt(){let a=0,x=bt<8?-87:95;const T=n=>turnT.find(v=>v[0]===n);const[,f0,f1]=T('flip'),[,g0,g1]=T('stand');a=bt<f0?90:bt<f1?90-180*ease((bt-f0)/(f1-f0)):bt<g0?-90:bt<g1?-90+90*ease((bt-g0)/(g1-g0)):0;
 const r=a*Math.PI/180,s=Math.sin(r),c=Math.cos(r);let lo=1e9;for(const X of[bt<.05?-96:-158,x])for(const Z of[-95,172])lo=Math.min(lo,-s*X+c*Z);const m=K.roty(a);m[11]=GZ-lo+(bt<f1?14*(1-ease((bt-f0)/(f1-f0))):0);return m}
function buildPose(){const s=Math.min(NS-1,Math.floor(bt)),u=bt-s,base={match:true,stop:3.9,S1:[0,null],S2:[0,null],M:0,Mprev:0,n:0,tape:null,off:0};let p=0,t=base;const ct=chainT();
 if(s===18){p=360*ease(u/.9);if(p>=360)p=0}
 let hand=0;if(ct>=0){const i=Math.min(23,Math.floor(ct)),f=K.clamp((ct-i-.55)/.45,0,1);if(ct>=24)t={...base,n:0};else if(i<14)t={...base,n:i,f:ease(f)};else{p=f*359.99;t={...base,n:i,match:false}}hand=i<14||ct>=24}
 const G=K.state(p,t);if(ct>=0&&ct<14)G.DR=K.state(0,base).DR;
 for(const q of ALL){q.off=null;q.hl=0;const l=BM.get(q);if(l){let c=null;for(const m of l)if(bt>=m.t0)c=m;if(!c){q.a=0;continue}const z=ease((bt-c.t0)/(c.t1-c.t0));q.off=c.from.map((v,i)=>v+(c.to[i]-v)*z);q.a=K.clamp((bt-l[0].t0)/((l[0].t1-l[0].t0)*.25),0,1);q.hl=c.s===s&&bt<s+.995?.012:0;continue}
  const b=q.g[0]==='B'||q.g[0]==='L'?+q.g.slice(1):NaN;if(isNaN(b)){q.a=bt>=20.5||q.n!=='x'?1:0;continue}
  const k=(13-b+NB)%NB,isL=q.g[0]==='L',i=Math.floor(ct),d=ct-i;q.a=0;
  if(isL){const at=k<3?0:k%2?k-1:k-2,v=ct-at;if(ct>=0&&v>=0){const z=ease(v/.22),x=(q.F[3]>0?-1:1)*(q.n==='link_I'?46:30)*(1-z);q.a=K.clamp(v/.08,0,1);q.off=[x,0,0];q.hl=v<.5?.012:0}}
  else{const at=k===0?24-.55:k,j=k===0?23:k-1,v=k===0?(ct-23.45)/.5:(ct-k-.24)/.3,P=TAB(j),L=K.link(13,0),home=[P[0],P[1]-L[7],P[2]-L[11]],on=K.clamp((bt-21.03-j*.012)/.1,0,1);if(on<=0)continue;q.a=on;
   if(v<0||ct<0){q.table=home;const y=q.lane?(1-ease((bt-21.32-j*.016)/.2))*(q.n.startsWith('test')?-46:46):0;q.a=q.lane?K.clamp((bt-21.3-j*.016)/.05,0,1):on;q.off=[home[0],home[1]+y,home[2]];q.abs=1;continue}
   q.abs=k!==0&&v<1?1:0;if(v<1){const e=v<.6?ease(v/.6):1,z=v<.6?0:ease((v-.6)/.4),up=[0,0,64];q.abs=1;q.off=home.map((h,c)=>h*(1-e)+up[c]*(e*(1-z)));if(v<.6)q.off[2]+=90*Math.sin(Math.PI*v/.6)*.5}else q.abs=0}}
 return G}
/* ------------------------------------------------ one picture */
const A3=(m,v)=>[0,1,2].map(i=>m[i*4]*v[0]+m[i*4+1]*v[1]+m[i*4+2]*v[2]+m[i*4+3]);
const css=n=>{const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true});c.fillStyle=getComputedStyle($('app')).backgroundColor;c.fillRect(0,0,1,1);return'#'+[...c.getImageData(0,0,1,1).data].slice(0,3).map(v=>v.toString(16).padStart(2,'0')).join('')};
let bg='#ffffff',dark=false,tapped=null,last=0,awake=0,ticking=false,fast=0,dpr=1;
let seen=true;
function wake(n=26){awake=n;if(!ticking&&view&&seen){ticking=true;last=0;requestAnimationFrame(frame)}}
function theme(){bg=css();const v=parseInt(bg.slice(1,3),16);dark=v<128;wake()}
let still1=false,shift=null;
function frame(now){const dt=still1?9:last?Math.min(.05,(now-last)/1000):.016;last=now;let move=false;
 if(mode==='run'){if(playing){const t=run.t,slow=t.match&&t.r;let v=speed();if($('quick').checked&&!slow)v=Math.max(v,Math.min(1.1,v*5));turnBy(v*360*dt);move=true;if($('follow').checked)follow()}}
 else if(bplay){bt=Math.min(NS,bt+dt/DUR[Math.min(NS-1,Math.floor(bt))]);move=true;if(bt>=NS)bstop();syncBuild()}
 const e=1-Math.exp(-dt*(mode==='build'?3.2:4.2));let az=goal.az;while(az-cam.az>180)az-=360;while(az-cam.az<-180)az+=360;goal.az=az;let rest=0;for(const k of['az','el','d']){const d=goal[k]-cam[k];cam[k]+=d*e;rest+=Math.abs(d)}cam.t=cam.t.map((v,i)=>{const d=goal.t[i]-v;rest+=Math.abs(d);return v+d*e});if(rest<.02){Object.assign(cam,{az:goal.az,el:goal.el,d:goal.d,t:goal.t.slice()})}
 let G,fade=0;if(mode==='build'){stageM=stageAt();G=buildPose()}else{stageM=K.ID();G=K.state(phi,run.t);const g=sight.ghost;
  for(const q of ALL){const a=g&&g(q)||1;q.clip=sight.cut&&!(sight.keep&&sight.keep(q))?1:0;q.ta=a;const d=a-q.a;if(Math.abs(d)>.004){q.a+=d*(1-Math.exp(-dt*9));fade=1}else q.a=a;q.dim+=((sight.dim&&sight.dim(q)?sight.dim(q):0)-q.dim)*(1-Math.exp(-dt*9));q.off=null;q.abs=0;q.hl=q===tapped?.35:0}}
 for(const q of ALL){if(q.a<=.02){q.m=q.m||q.F;continue}let m;if(q.abs){const L=K.link(13,0);m=mul(L,q.F)}else m=mul(G[q.g],q.F);if(q.off){m[3]+=q.off[0];m[7]+=q.off[1];m[11]+=q.off[2]}q.m=m}
 const W=stageM,sm=new Float32Array([W[0],W[4],W[8],0,W[1],W[5],W[9],0,W[2],W[6],W[10],0,W[3],W[7],W[11],1]),t=A3(W,cam.t),asp=view.w/view.h,d=cam.d*Math.max(1,1.18/asp),ca=cam.az*Math.PI/180,ce=cam.el*Math.PI/180,eye=[t[0]+d*Math.cos(ce)*Math.cos(ca),t[1]+d*Math.cos(ce)*Math.sin(ca),t[2]+d*Math.sin(ce)];
 const la=ca-.75,L=[Math.cos(.92)*Math.cos(la),Math.cos(.92)*Math.sin(la),Math.sin(.92)],l2=ca+.8,P=mode==='run'?sight.cut:null;
 C3={eye,target:t,fov:24,shift:shift||[0,-.17]};SC={stage:sm,light:L,light2:[Math.cos(.3)*Math.cos(l2),Math.cos(.3)*Math.sin(l2),Math.sin(.3)],bg,sky:dark?[.46,.48,.52]:[.62,.64,.68],gnd:dark?[.2,.19,.17]:[.36,.34,.31],key:dark?[.78,.75,.7]:[.78,.76,.72],dark:dark?[.55,.6]:[.34,.42],ink:.62,center:mode==='build'?[t[0],t[1],t[2]]:[-20,20,30],radius:mode==='build'?620:330,ground:P&&P[1]?null:[t[0],t[1],GZ,mode==='build'?1300:900],clip:P||null,clipW:P||null,soft:3.2,rad:40,fx:fast<3};
 const q0=performance.now();if(move||rest>.02||fade||awake>24)view.still=0;view.render(C3,SC);tagAt();if(mode==='run')hud();else hudBuild();
 if(move){fast=dt>.045?fast+.12:Math.max(0,fast-.02);if(fast>2&&dpr>1){dpr=Math.max(1,dpr*.8);fast=0;fit()}}
 if(still1)return;awake=move||rest>.02||fade?26:awake-1;if(awake>0&&seen)requestAnimationFrame(frame);else ticking=false}
let C3,SC;
function follow(){const t=run.t,odd=run.steps%2;let v;if(t.match&&t.r)v=phi<205?(t.bell&&phi>66?VIEWS[5]:VIEWS[odd?2:1]):t.M?VIEWS[3]:VIEWS[4];else v=phi<200?VIEWS[1]:VIEWS[4];if(v!==sight)go(v)}
function tagAt(){const e=$('tag');if(!tapped||tapped.a<.1){e.hidden=true;return}const o=tapped.p.o,m=tapped.m,c=A3(m,o),p=view.project(A3(stageM,c)),r=cv.getBoundingClientRect();e.hidden=false;const x=K.clamp(p[0]*r.width+12,6,r.width-e.offsetWidth-6),y=K.clamp(p[1]*r.height-e.offsetHeight-10,6,r.height-50);e.style.transform=`translate(${x}px,${y}px)`}
function tap(q){tapped=q&&q!==tapped?q:null;if(tapped){const p=q.p,b=document.createElement('b');b.textContent=p.l;$('tag').replaceChildren(b,document.createTextNode(p.steel?(p.m>1?p.m+' pieces':'1 piece'):`${p.m} piece${p.m>1?'s':''}, plate ${p.pl.filter(x=>x<16).join(' and ')}`))}wake()}
/* ------------------------------------------------ build mode texts */
let shown=-1;
function hudBuild(){const s=Math.min(NS-1,Math.floor(bt+1e-4));$('dial').setAttribute('aria-valuenow',0);if(s!==shown){shown=s;const t=STEPS[s];$('bt').textContent=`${s+1}. ${t.t}`;$('bs').textContent=t.s;$('bx').replaceChildren(...t.x.map(v=>{const li=document.createElement('li');li.textContent=v;return li}));$('bc').textContent=t.c;$('bno').textContent=s+1;$('now').textContent=`Step ${s+1} of ${NS}: ${t.t}`;const[az,e,d,tt]=BC[s];if(!still1)goal={az,el:e,d,t:tt.slice()};document.querySelector('aside').scrollTop=0}}
function syncBuild(){$('bstep').value=Math.round(bt/NS*1000)}
function bstop(){bplay=false;$('bplay').textContent='Play'}
function bgo(v){bt=K.clamp(v,0,NS);syncBuild();wake()}
function setMode(m){mode=m;tapped=null;const b=m==='build';$('mrun').setAttribute('aria-pressed',!b);$('mbuild').setAttribute('aria-pressed',b);$('run').hidden=b;$('build').hidden=!b;$('brun').hidden=b;$('bbuild').hidden=!b;$('views').hidden=b;$('phase').hidden=b;$('dial').hidden=b;lastCap='';phase='';shown=-1;
 if(b){play(false);run=new K.Run(MODEL.prog[0]);phi=0;$('prog').value='add';dress(run);for(const q of ALL){q.clip=0}if(bt>=NS)bt=0;bplay=!still;$('bplay').textContent=bplay?'Pause':'Play';syncBuild()}else{bstop();for(const q of ALL){q.off=null;q.abs=0;q.a=1}go(VIEWS[0]);hud()}wake()}
/* ------------------------------------------------ controls */
function fit(){const r=cv.getBoundingClientRect(),w=Math.max(2,Math.round(r.width*dpr)),h=Math.max(2,Math.round(r.height*dpr));if(w!==view.w||h!==view.h){view.size(w,h);wake()}}
function wire(){
 $('views').innerHTML=VIEWS.map((v,i)=>`<button id="v-${v.id}" aria-pressed="${!i}">${v.l}</button>`).join('');VIEWS.forEach(v=>$('v-'+v.id).onclick=()=>{$('follow').checked=false;go(v)});
 $('phase').innerHTML=['Test and write','Lift','Belt and tape'].map((t,i)=>`<button id="ph${i}"><i></i><span>${t}</span></button>`).join('');[0,118,220].forEach((p,i)=>$('ph'+i).onclick=()=>{phi=p;phase='';hud();wake()});
 $('tape').innerHTML=Array.from({length:12},(_,c)=>`<button id="c${c}"></button>`).join('');const ed=f=>()=>{if(phi>1||playing){play(false);$('now').textContent=lastCap='Finish the turn first: tape and state can be changed at rest.';return}if(run.halt){const c=run.cell;run.reset();run.cell=c}f();run.rang=run.halt=false;run.t=run.plan();phase='';hud();wake()},nx={'_':'0','0':'1','1':'_'};
 for(let c=0;c<12;c++)$('c'+c).onclick=ed(()=>{run.cell[11-c]=nx[run.cell[11-c]]});[0,1].forEach(i=>$('s'+(i+1)).onclick=ed(()=>{run.S[i]=nx[run.S[i]]}));
 $('prog').innerHTML=MODEL.prog.map(p=>`<option value="${p.id}">${p.name}</option>`).join('');$('prog').onchange=e=>pick(e.target.value);
 $('play').onclick=()=>{sound();if(run.halt&&phi===0)pick(run.p.id);one=false;play(!playing)};$('one').onclick=()=>{sound();if(run.halt&&phi===0)pick(run.p.id);one=true;play(true)};$('again').onclick=()=>pick(run.p.id);let v0=null;$('follow').onchange=e=>{const r=$('speed');if(e.target.checked){v0=r.value;r.value=Math.min(v0,16);if(!playing)play(true)}else{if(v0!=null)r.value=v0;v0=null;go(VIEWS[0])}wake()};
 $('mrun').onclick=()=>setMode('run');$('mbuild').onclick=()=>setMode('build');
 $('bplay').onclick=()=>{if(bt>=NS)bt=0;bplay=!bplay;$('bplay').textContent=bplay?'Pause':'Play';wake()};$('bnext').onclick=()=>{bstop();const s=Math.floor(bt+1e-4);bt-s<.9?(bgo(s+.0001),bto(s+1)):(bgo(Math.min(NS-.001,s+1)),bto(s+2))};$('bprev').onclick=()=>{bstop();const s=Math.floor(bt+1e-4);bgo(Math.max(0,bt-s>.3?s:s-1)+.0001)};$('bstep').oninput=e=>{bstop();bgo(e.target.value/1000*NS)};
 $('zin').onclick=()=>{goal.d=Math.max(130,goal.d*.8);wake()};$('zout').onclick=()=>{goal.d=Math.min(2600,goal.d*1.25);wake()};
 let P=new Map(),moved=0,pinch=0;cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);P.set(e.pointerId,[e.clientX,e.clientY]);moved=0;pinch=0};
 cv.onpointermove=e=>{const o=P.get(e.pointerId);if(!o)return;const dx=e.clientX-o[0],dy=e.clientY-o[1];P.set(e.pointerId,[e.clientX,e.clientY]);moved+=Math.abs(dx)+Math.abs(dy);if(moved<5)return;if(P.size===2){const[a,b]=[...P.values()],l=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)goal.d=K.clamp(goal.d*pinch/l,130,2600);pinch=l}else if(e.shiftKey||e.buttons===2||e.buttons===4){const s=goal.d*.0009,a=cam.az*Math.PI/180;goal.t[0]+=(Math.sin(a)*dx)*-s;goal.t[1]+=(-Math.cos(a)*dx)*-s;goal.t[2]+=dy*s}else{goal.az-=dx*.35;goal.el=K.clamp(goal.el+dy*.3,-60,88)}$('follow').checked=false;wake()};
 const up=e=>{if(P.delete(e.pointerId)&&moved<5&&e.type==='pointerup'){const r=cv.getBoundingClientRect(),i=view.pick((e.clientX-r.left)/r.width*view.w,(e.clientY-r.top)/r.height*view.h,C3,SC);tap(i>=0?ALL[i]:null)}pinch=0};cv.onpointerup=up;cv.onpointercancel=up;cv.oncontextmenu=e=>e.preventDefault();
 cv.addEventListener('wheel',e=>{if(!(e.ctrlKey||e.metaKey||document.activeElement===cv))return;e.preventDefault();goal.d=K.clamp(goal.d*Math.exp(e.deltaY*(e.ctrlKey?.008:.0012)),130,2600);wake()},{passive:false});
 cv.onkeydown=e=>{const s={ArrowLeft:[-8,0],ArrowRight:[8,0],ArrowUp:[0,6],ArrowDown:[0,-6]}[e.key];if(s){goal.az+=s[0];goal.el=K.clamp(goal.el+s[1],-60,88);e.preventDefault();wake()}else if(e.key==='+'||e.key==='=')$('zin').click();else if(e.key==='-')$('zout').click();else if(e.key===' '){(mode==='run'?$('play'):$('bplay')).click();e.preventDefault()}};
 /* crank dial */const D=$('dial'),arc=(a,b,c)=>{const p=t=>[26*Math.sin(t*Math.PI/180),-26*Math.cos(t*Math.PI/180)].map(v=>v.toFixed(1));return`<path d="M${p(a)}A26 26 0 ${b-a>180?1:0} 1 ${p(b)}" fill="none" stroke="${c}" stroke-width="6"/>`};
 D.firstElementChild.innerHTML=arc(3,115,'#e63b16')+arc(121,213,'#8c8471')+arc(219,357,'#ffc91f')+'<g id="arm"><path d="M0 4V-17" stroke="#fff" stroke-width="6" stroke-linecap="round"/><circle cy="-17" r="5.5" fill="#fff"/></g>';
 const ang=e=>{const r=D.getBoundingClientRect();return Math.atan2(e.clientX-r.left-r.width/2,-(e.clientY-r.top-r.height/2))*180/Math.PI};let a0=null;D.onpointerdown=e=>{sound();D.setPointerCapture(e.pointerId);a0=ang(e);one=false;play(false)};D.onpointermove=e=>{if(a0==null)return;const a=ang(e);let d=a-a0;while(d>180)d-=360;while(d<-180)d+=360;a0=a;if(!(run.halt&&phi===0&&d<0)){turnBy(d);hud();wake()}};D.onpointerup=D.onpointercancel=()=>a0=null;
 D.onkeydown=e=>{const d={ArrowRight:6,ArrowUp:6,ArrowLeft:-6,ArrowDown:-6}[e.key];if(d){turnBy(d);hud();wake();e.preventDefault()}};
 new IntersectionObserver(e=>{seen=e.at(-1).isIntersecting;if(seen)wake()}).observe(cv);cv.addEventListener('webglcontextlost',e=>{e.preventDefault();seen=false});cv.addEventListener('webglcontextrestored',()=>location.reload());
 new ResizeObserver(fit).observe(cv);matchMedia('(prefers-color-scheme:dark)').addEventListener('change',theme);new MutationObserver(theme).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']})}
let btarget=null;function bto(v){btarget=Math.min(NS,v-.002);const s=()=>{if(btarget==null||mode!=='build'||bplay)return;const n=Math.min(btarget,bt+.016/DUR[Math.min(NS-1,Math.floor(bt))]*1.0);bgo(n);if(n<btarget)requestAnimationFrame(s);else btarget=null};requestAnimationFrame(s)}
/* ------------------------------------------------ start */
/* one picture of a film: everything set at once, k passes for soft shading */
function film(o,k=5){still1=true;shift=o.shift||null;ticking=true;if(o.mode!==mode)setMode(o.mode);ticking=true;if(o.mode==='run'){if(run.p.id!==o.prog||run.n>o.n)pick(o.prog);while(run.n<o.n)run.next();phi=o.phi;sight=VIEWS.find(v=>v.id===o.sight)}else{bplay=false;bt=o.bt}tapped=null;goal={...o.cam,t:o.cam.t.slice()};cam={...o.cam,t:o.cam.t.slice()};ticking=true;view.still=0;for(let i=0;i<k;i++){awake=1;frame(0)}return{S:run.S.join(''),k:run.k,cells:run.cell.slice(0,12).reverse().join(''),t:run.t}}
window.APP={film,VIEWS,BC,DUR,STEPS,setDpr:v=>{dpr=v;fit()},pose:(o)=>{if(o.mode&&o.mode!==mode)setMode(o.mode);if(o.prog)pick(o.prog);if(o.n!=null){while(run.n<o.n)run.next()}if(o.phi!=null){phi=o.phi;phase=''}if(o.view){go(VIEWS.find(v=>v.id===o.view));cam=JSON.parse(JSON.stringify({az:goal.az,el:goal.el,d:goal.d,t:goal.t}))}if(o.bt!=null){bstop();bt=o.bt;syncBuild();shown=-1;hudBuild();cam=JSON.parse(JSON.stringify(goal))}if(o.cam){Object.assign(goal,o.cam);cam=JSON.parse(JSON.stringify(goal))}wake(40)},get idle(){return!ticking},get info(){return{phi,n:run.n,bt,mode,dpr,w:view.w,h:view.h,count:view.count,S:run.S.join(''),k:run.k}}};
/* keeps the place of a viewer when a new version of the page is loaded */
const keep=()=>({v:1,mode,prog:run.p.id,phi,bt,view:sight.id,playing,run:{n:run.n,S:run.S,cell:run.cell,k:run.k,Mprev:run.Mprev,steps:run.steps,rang:run.rang},set:['speed','bstep'].map(i=>[i,$(i).value]),on:['quick','follow','snd'].map(i=>[i,$(i).checked])});
function back(d){pick(d.prog);$('prog').value=d.prog;Object.assign(run,d.run);run.check();run.t=run.plan();phi=d.phi;for(const[i,v]of d.set)$(i).value=v;for(const[i,v]of d.on)$(i).checked=v;go(VIEWS.find(v=>v.id===d.view)||VIEWS[0]);if(d.mode==='build'){bt=d.bt;setMode('build')}else if(d.playing)play(true);phase='';hud()}
try{view=new GLV.View(cv);dpr=Math.min(2,window.devicePixelRatio||1);const it=load();(function go1(){const r=it.next();if(!r.done){$('load').lastElementChild.style.backgroundSize=r.value*100+'% 100%';return setTimeout(go1)}
 $('load').remove();plan();wire();run=new K.Run(MODEL.prog[0]);dress(run);fit();theme();go(VIEWS[0]);hud();
 const start=d=>{if(d&&d.v===1)return back(d);if(!still)setTimeout(()=>{if(phi===0&&run.n===0&&mode==='run'&&!still1)play(true)},1400)},hot=window.claude?.hot;hot?.snapshot?.(keep);hot?.ready?hot.ready(start):start(hot?.data)})()}
catch(e){console.error(e);$('load').textContent='This browser cannot show the 3D model (WebGL2 is missing). '+e.message}
window.APP.keep=keep;window.APP.back=back;
}
