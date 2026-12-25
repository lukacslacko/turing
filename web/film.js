'use strict';
/* Storyboards of the two films. film.mjs opens the page, loads this file and takes one picture after the other. */
{
const V=Object.fromEntries(APP.VIEWS.map(v=>[v.id,v])),mix=(a,b,u)=>a+(b-a)*u,ease=u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)};
const cam=(a,b,u)=>{let d=b.az-a.az;while(d>180)d-=360;while(d<-180)d+=360;return{az:a.az+d*u,el:mix(a.el,b.el,u),d:mix(a.d,b.d,u),t:a.t.map((v,i)=>mix(v,b.t[i],u))}};
const near=(id,k=1,da=0,de=0)=>({az:V[id].az+da,el:V[id].el+de,d:V[id].d*k,t:V[id].t});
document.head.insertAdjacentHTML('beforeend',`<style>header,aside,.bar,.tabs,#views,#zoom,#cap,#tag,.band{display:none!important}#app{display:block}#stage{width:100vw;height:100vh!important}body{overflow:hidden}
#fc{position:absolute;left:80px;bottom:64px;max-width:1290px;padding:20px 30px;border-radius:18px;background:var(--ink);color:var(--bg);font-size:42px;font-weight:500;line-height:1.3;text-wrap:pretty}#fc b{color:#ffc91f}
#ft{position:absolute;left:100px;top:210px;right:80px}#ft h1{font-size:100px;line-height:1.02;max-width:880px}#ft p{font-size:40px;line-height:1.4;margin:34px 0 0;max-width:640px}
#fs{position:absolute;right:80px;top:64px;display:flex;gap:8px;align-items:center;font-size:44px;font-weight:700}#fs span{width:78px;height:78px;border-radius:12px;background:var(--body);display:grid;place-items:center}#fs span.v{background:var(--test);color:#fff}#fs span.h{box-shadow:0 0 0 8px #ffc91f}
#fi{position:absolute;left:0;bottom:0;height:10px;background:#ffc91f}</style>`);
document.getElementById('stage').insertAdjacentHTML('beforeend','<div id="ft"><h1></h1><p></p></div><div id="fs"></div><div id="fc"></div><div id="fi"></div>');const $=i=>document.getElementById(i);
/* shots of the first film: s seconds, a = crank angle over the shot (turn*360+degrees, or a list of [part of the shot, angle]) */
const A=(n,p)=>n*360+p,SH=[
 {s:6.5,sight:'all',shift:[-.4,-.02],from:{az:252,el:17,d:1200,t:[-34,24,24]},to:{az:216,el:20,d:1080,t:[-34,24,24]},a:[A(0,0),A(2,300)],title:['Hand-cranked Turing machine','337 printed parts, 30 pieces of steel rod, 20 steel balls']},
 {s:5,sight:'read',from:near('read',1.08),to:near('read'),a:[A(19,0),A(19,0)],c:'Every bar of the belt is one rule. <b style="color:#94afff">Blue keys test</b> the levers, <b style="color:#ff8a68">red keys write</b>.'},
 {s:3.6,sight:'read',from:near('read'),to:near('read',.94),a:[[0,A(19,0)],[.8,A(19,36)],[1,A(19,37)]],c:'The bar drops. The blue keys feel how the levers stand.'},
 {s:4.6,sight:'hook',from:near('hook',.86,4),to:near('hook',.8,-6),a:[[0,A(19,20)],[.85,A(19,64)],[1,A(19,66)]],c:'All of them fit, so the bar sinks deeper and the red hook grips the yellow slider.'},
 {s:5.4,sight:'read',from:near('read',.94),to:near('read',.9),a:[[0,A(19,60)],[.85,A(19,119)],[1,A(19,122)]],c:'Now the crank pulls the bar down. The red keys push the levers: write 1, next state.'},
 {s:5.4,sight:'bell',from:near('bell',1.04,-6),to:near('bell',.94,6),a:[[0,A(19,72)],[.4,A(19,121)],[.5,A(19,126)],[1,A(19,222)]],c:'A yellow key lifts the hammer. When the bar goes up again, the hammer falls on a steel rod: the bell.'},
 {s:3.4,sight:'read',from:near('read'),to:near('read',.96),a:[[0,A(10,0)],[.8,A(10,38)],[1,A(10,40)]],c:'The next rule wants state 1, but the lever stands on 0. The bar stops on the lever.'},
 {s:3.8,sight:'read',from:near('read',.96),to:near('read',.94),a:[A(10,40),A(10,216)],c:'The slider goes down and up alone. Nothing is written.'},
 {s:4.4,sight:'tape',from:near('tape',1.1,8),to:near('tape',1),a:[[0,A(14,58)],[.85,A(14,120)],[1,A(14,122)]],c:'To move the tape, a key tips the red M lever. The fork slides the star to one of two drums.'},
 {s:6,sight:'tape',from:near('tape',1),to:near('tape',.92,-8),a:[[0,A(14,232)],[1,A(14,345)]],c:'A pin on the turning drum takes the star along by a quarter turn: the tape moves one cell.'},
 {s:5,sight:'belt',from:near('belt',1.06,6),to:near('belt',.96,-4),a:[A(14,205),A(15,5)],c:'The blue wheel brings the next bar and then holds the belt still.'},
 {s:17,sight:'all',shift:[0,-.02],from:{az:236,el:22,d:1330,t:[-34,24,24]},to:{az:203,el:17,d:1290,t:[-34,24,24]},a:[[0,A(0,0)],[.02,A(0,0)],[.95,A(20,0)],[1,A(20,0)]],c:'It adds one to a binary number: 1011 becomes 1100.',tape:1},
 {s:3.5,sight:'all',shift:[0,-.02],from:{az:203,el:17,d:1290,t:[-34,24,24]},to:{az:200,el:17,d:1270,t:[-34,24,24]},a:[A(20,0),A(20,0)],c:'Computer model, made from the print files.',tape:1}];
const at=(a,u)=>{if(typeof a[0]==='number')return mix(a[0],a[1],u);for(let i=1;i<a.length;i++)if(u<=a[i][0])return mix(a[i-1][1],a[i][1],(u-a[i-1][0])/((a[i][0]-a[i-1][0])||1));return a.at(-1)[1]};
const T=[];let sum=0;for(const s of SH){T.push(sum);sum+=s.s}
const over=(cap,title,strip,bar)=>{$('fc').hidden=!cap;if(cap)$('fc').innerHTML=cap;$('ft').hidden=!title;if(title){$('ft').children[0].textContent=title[0];$('ft').children[1].textContent=title[1]}$('fs').hidden=!strip;if(strip)$('fs').innerHTML=strip;$('fi').style.width=bar*100+'%'};
function how(t){let i=SH.length-1;while(i&&t<T[i])i--;const S=SH[i],u=(t-T[i])/S.s,a=at(S.a,u),n=Math.min(20,Math.floor(a/360+1e-9)),r=APP.film({mode:'run',prog:'add',n,phi:n===20?0:a-n*360,sight:S.sight,shift:S.shift,cam:cam(S.from,S.to,ease(u))});let strip='';
 if(S.tape){const wr=r.t.match&&a-n*360>110,c=[...Array(12)].map((_,k)=>{const q=r.t.tape[11-k],v=wr&&q[1]!=null?q[1]:q[0];return v<0?'0':v>0?'1':''});strip=c.map((v,k)=>`<span class="${v?'v':''}${k===r.k?' h':''}">${v}</span>`).join('')}
 over(S.c,S.title,strip,t/sum)}
/* second film: the 24 building steps */
const B=APP.BC.map(b=>({az:b[0],el:b[1],d:b[2]*1.06,t:b[3]})),D=APP.DUR.map(d=>Math.max(3.4,d*.92)),TB=[];let sb=0;for(const d of D){TB.push(sb);sb+=d}
function build(t){let s=D.length-1;while(s&&t<TB[s])s--;const u=(t-TB[s])/D[s],f=Math.min(.32,1.6/D[s]),bt=Math.min(23.9999,s+Math.min(1,u*1.04)*.9999),c=s?cam(B[s-1],B[s],ease(u/f)):B[0];APP.film({mode:'build',bt,cam:c});over(`<b>${s+1}</b>&ensp;${APP.STEPS[s].t}`,s===0&&u<.9?['','']:null,'',t/sb)}
/* the end of the building film: the finished machine turns */
const END=7;function build2(t){if(t<sb)return build(t);const u=(t-sb)/END,a=u*360*4.2,n=Math.floor(a/360);APP.film({mode:'run',prog:'add',n,phi:a-n*360,sight:'all',cam:cam(B[23],{az:236,el:20,d:1180,t:[-34,24,20]},ease(u*1.6))});over('Ready to run',null,'',1)}
/* moments at which the hammer falls on the steel rod */
let BP=125;while(KIN.state(BP,{match:true,S1:[0,null],S2:[0,null],tape:null}).depth>26.7)BP+=.25;const dings=[];let last=null;for(let t=0;t<sum;t+=1/240){let i=SH.length-1;while(i&&t<T[i])i--;const a=at(SH[i].a,(t-T[i])/SH[i].s);if(last&&last.i===i&&last.a<A(19,BP)&&a>=A(19,BP))dings.push(t);last={i,a}}
window.FILM={'how-it-works':{len:sum,at:how,T,SH,dings},assembly:{len:sb+END,at:build2}};
}
