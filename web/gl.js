'use strict';
/* Small WebGL2 renderer for the machine: instanced parts, soft shadows, ambient shading, outlines, cut faces, see-through parts. */
(function(root){
const CREASE=Math.cos(33*Math.PI/180);
/* triangles -> vertices with normals (split at sharp edges) and the list of sharp edges */
function build(q,t,k){
 const nt=t.length/3,nv=q.length/3,fn=new Float32Array(nt*3),ang=new Float32Array(nt*3),cnt=new Uint32Array(nv+1);
 for(let f=0;f<nt;f++){const P=[0,1,2].map(i=>{const v=t[f*3+i]*3;return[q[v]*k,q[v+1]*k,q[v+2]*k]}),e=[0,1,2].map(i=>{const a=P[i],b=P[(i+1)%3];return[b[0]-a[0],b[1]-a[1],b[2]-a[2]]});
  let x=e[0][1]*e[1][2]-e[0][2]*e[1][1],y=e[0][2]*e[1][0]-e[0][0]*e[1][2],z=e[0][0]*e[1][1]-e[0][1]*e[1][0],l=Math.hypot(x,y,z)||1;fn[f*3]=x/l;fn[f*3+1]=y/l;fn[f*3+2]=z/l;
  for(let i=0;i<3;i++){const a=e[i],b=e[(i+2)%3],d=-(a[0]*b[0]+a[1]*b[1]+a[2]*b[2])/((Math.hypot(...a)*Math.hypot(...b))||1);ang[f*3+i]=Math.acos(Math.max(-1,Math.min(1,d)));cnt[t[f*3+i]+1]++}}
 for(let i=0;i<nv;i++)cnt[i+1]+=cnt[i];const fill=cnt.slice(),adj=new Uint32Array(nt*3);for(let c=0;c<nt*3;c++)adj[fill[t[c]]++]=c;
 const pos=[],nor=[],idx=new Uint32Array(nt*3),seen=Array(nv);let n=0;
 for(let c=0;c<nt*3;c++){const v=t[c],f=(c/3|0)*3,a=fn[f],b=fn[f+1],d=fn[f+2];let x=0,y=0,z=0;for(let j=cnt[v];j<cnt[v+1];j++){const o=adj[j],g=(o/3|0)*3;if(fn[g]*a+fn[g+1]*b+fn[g+2]*d>CREASE){const w=ang[o];x+=fn[g]*w;y+=fn[g+1]*w;z+=fn[g+2]*w}}
  const l=127/(Math.hypot(x,y,z)||1),X=Math.round(x*l),Y=Math.round(y*l),Z=Math.round(z*l),key=(X+128)*65536+(Y+128)*256+Z+128,s=seen[v]||(seen[v]=[]);let i=-1;for(let j=0;j<s.length;j+=2)if(s[j]===key){i=s[j+1];break}
  if(i<0){i=n++;s.push(key,i);pos.push(q[v*3],q[v*3+1],q[v*3+2]);nor.push(X,Y,Z)}idx[c]=i}
 const E=new Map(),ln=[];for(let c=0;c<nt*3;c++){const f=c/3|0,a=t[c],b=t[f*3+(c+1)%3],key=a<b?a*nv+b:b*nv+a,o=E.get(key);if(o===undefined)E.set(key,c);else{const g=(o/3|0)*3,h=f*3;if(fn[g]*fn[h]+fn[g+1]*fn[h+1]+fn[g+2]*fn[h+2]<CREASE)ln.push(idx[c],idx[f*3+(c+1)%3]);E.delete(key)}}
 const buf=new ArrayBuffer(n*12),I=new Int16Array(buf),J=new Int8Array(buf);for(let i=0;i<n;i++){I[i*6]=pos[i*3];I[i*6+1]=pos[i*3+1];I[i*6+2]=pos[i*3+2];J[i*12+8]=nor[i*3];J[i*12+9]=nor[i*3+1];J[i*12+10]=nor[i*3+2]}
 const big=n>65535;return{buf,idx:big?idx:Uint16Array.from(idx),ln:big?Uint32Array.from(ln):Uint16Array.from(ln),big,n}}
/* round bar with small bevels, axis z from 0 to len; len=0: ball */
function rodMesh(d,len){const r=d/2,n=d<4.5?18:24,P=[],T=[],k=Math.max(r,len/2)/32000;let R;
 if(len)R=[[0,0],[r-.35,0],[r,.35],[r,len-.35],[r-.35,len],[0,len]];else{R=[];for(let i=0;i<=8;i++){const a=-Math.PI/2+Math.PI*i/8;R.push([r*Math.cos(a),r*Math.sin(a)])}}
 const c=len/2;R.forEach(([a,z],i)=>{if(a<1e-6)P.push([0,0,z-c]);else for(let j=0;j<n;j++){const w=2*Math.PI*j/n;P.push([a*Math.cos(w),a*Math.sin(w),z-c])}});const m=R.length,b=i=>i===0?0:1+(i-1)*n;
 for(let j=0;j<n;j++){const u=(j+1)%n;T.push(0,b(1)+u,b(1)+j);for(let i=1;i<m-2;i++)T.push(b(i)+j,b(i)+u,b(i+1)+u,b(i)+j,b(i+1)+u,b(i+1)+j);T.push(b(m-2)+j,b(m-2)+u,b(m-1))}
 return{q:Int16Array.from(P.flat().map(v=>Math.round(v/k))),t:Uint16Array.from(T),k,o:[0,0,c]}}
const HEAD='#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DShadow;\n';
const VS=HEAD+`layout(location=0) in vec3 aP;layout(location=1) in vec3 aN;uniform sampler2D uI;uniform int uBase;uniform vec4 uQ;uniform mat4 uVP,uW;uniform vec4 uClip;uniform float uPull;
out vec3 vN,vW;flat out vec4 vC,vF;out float vK;
void main(){int i=uBase+gl_InstanceID;vec4 a=texelFetch(uI,ivec2(0,i),0),b=texelFetch(uI,ivec2(1,i),0),c=texelFetch(uI,ivec2(2,i),0);vC=texelFetch(uI,ivec2(3,i),0);vF=texelFetch(uI,ivec2(4,i),0);
vec4 h=vec4(aP*uQ.w+uQ.xyz,1.);vec4 m=vec4(dot(a,h),dot(b,h),dot(c,h),1.);vK=dot(m,uClip);vec4 w=uW*m;vW=w.xyz;vN=mat3(uW)*vec3(dot(a.xyz,aN),dot(b.xyz,aN),dot(c.xyz,aN));gl_Position=uVP*w;gl_Position.z-=uPull*gl_Position.w;}`;
/* cut faces: if the first surface behind the plane is a back side, the plane runs through that part: draw it flat. FS_FIX then moves its depth to the plane */
const CUT=`uniform vec4 uCw;uniform vec3 uEye;uniform mat4 uVP;
#ifdef CLIP
void cut(inout vec3 N,inout vec3 W){if(vK<0.)discard;if(!gl_FrontFacing){vec3 d=W-uEye;float t=-(dot(uCw,vec4(uEye,1.)))/dot(uCw.xyz,d);W=uEye+d*t;N=-uCw.xyz;}}
#else
void cut(inout vec3 N,inout vec3 W){if(!gl_FrontFacing)N=-N;}
#endif
`;
const IN='in vec3 vN,vW;flat in vec4 vC,vF;in float vK;\n';
const FS_PRE=HEAD+'#DEF\n'+IN+CUT+'out vec4 o;void main(){vec3 N=normalize(vN),W=vW;cut(N,W);o=vec4(N*.5+.5,1.);\n#ifdef CLIP\nif(!gl_FrontFacing)o.a=0.;\n#endif\n}';
const FS_FIX=HEAD+`uniform sampler2D uN;uniform mat4 uIVP,uVP;uniform vec4 uCw;uniform vec3 uEye;uniform vec2 uR;out vec4 o;void main(){o=vec4(0.);if(texelFetch(uN,ivec2(gl_FragCoord.xy),0).a>.5)discard;vec4 h=uIVP*vec4(gl_FragCoord.xy/uR*2.-1.,1.,1.);vec3 d=h.xyz/h.w-uEye;float t=-dot(uCw,vec4(uEye,1.))/dot(uCw.xyz,d);vec4 q=uVP*vec4(uEye+d*t,1.);gl_FragDepth=clamp(q.z/q.w*.5+.5,0.,1.);}`;
const FS_SH=HEAD+'#DEF\n'+IN+'void main(){\n#ifdef CLIP\nif(vK<0.)discard;\n#endif\n}';
const FS_ID=HEAD+'#DEF\n'+IN+CUT+'out vec4 o;void main(){vec3 N=normalize(vN),W=vW;cut(N,W);float i=vF.x;o=vec4(mod(i,256.)/255.,floor(i/256.)/255.,0.,1.);}';
const LIGHT=`uniform sampler2D uVis;uniform vec3 uL,uL2,uSky,uGnd,uKey;uniform float uFx;uniform vec3 uBg;
vec2 vis(){return uFx>0.?texelFetch(uVis,ivec2(gl_FragCoord.xy),0).rg:vec2(1.);}
vec3 shade(vec3 alb,vec3 N,vec3 W,vec2 v){vec3 V=normalize(uEye-W),H=normalize(uL+V);float nl=max(dot(N,uL),0.),ao=v.r,sh=v.g;vec3 am=mix(uGnd,uSky,N.z*.5+.5);vec3 bounce=mix(vec3(ao),vec3(1.),alb*(1.-ao)*.45);
vec3 c=alb*(am*bounce+uKey*nl*sh*mix(1.,ao,.35)+.26*max(dot(N,uL2),0.)*(.35+.65*ao));float sp=pow(max(dot(N,H),0.),46.)*.2*sh*smoothstep(0.,.2,nl);float fr=pow(1.-max(dot(N,V),0.),4.);return c+sp+fr*.05*uSky*ao;}
vec3 tone(vec3 c){c=c*(1.+c*.12)/(1.+c*.22);return pow(clamp(c,0.,1.),vec3(1./2.2));}
`;
const FS=HEAD+'#DEF\n'+IN+CUT+LIGHT+`out vec4 o;void main(){vec3 N=normalize(vN),W=vW;bool back=!gl_FrontFacing;cut(N,W);vec3 a=vC.rgb;
#ifdef CLIP
if(back){float s=step(.5,fract((gl_FragCoord.x+gl_FragCoord.y)*.09));a=mix(a*.55,a*.72,s);}
#endif
vec3 c=tone(shade(a,N,W,vC.a<.99?vec2(1.):vis()));c=mix(mix(c,uBg,vF.w),vec3(1.,.48,0.),vF.z);o=vec4(c,vC.a);}`;
const FS_LINE=HEAD+'#DEF\n'+IN+`uniform float uInk;uniform vec3 uBg;out vec4 o;void main(){
#ifdef CLIP
if(vK<0.)discard;
#endif
vec3 c=pow(vC.rgb,vec3(1./2.2));float l=dot(c,vec3(.3,.6,.1));vec3 d=l<.3?c+.34:c*.3;d=mix(mix(d,uBg,vF.w),vec3(1.,.42,0.),step(.01,vF.z));o=vec4(d,uInk*vC.a*(l<.3?.55:1.)+step(.01,vF.z)*.5);}`;
const VQ='#version 300 es\nout vec2 u;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;u=p;gl_Position=vec4(p*2.-1.,0.,1.);}';
/* ambient shading and shadow in one screen pass */
const FS_VIS=HEAD+`in vec2 u;out vec4 o;uniform sampler2D uD,uN;uniform sampler2DShadow uS;uniform mat4 uIVP,uVP,uLP;uniform vec3 uEye,uL;uniform vec2 uR;uniform float uPx,uSeed,uSoft,uRad;
vec3 at(vec2 q){q=clamp(q,vec2(0.),uR-1.);float z=texelFetch(uD,ivec2(q),0).r;vec4 h=uIVP*vec4((q+.5)/uR*2.-1.,z*2.-1.,1.);return h.xyz/h.w;}
void main(){vec2 f=floor(gl_FragCoord.xy);float z=texelFetch(uD,ivec2(f),0).r;if(z>=1.){o=vec4(1.);return;}vec3 P=at(f),N=normalize(texelFetch(uN,ivec2(f),0).xyz*2.-1.);float d=length(P-uEye),px=uPx/d;
float rn=fract(52.9829189*fract(dot(f+uSeed*5.588238,vec2(.06711056,.00583715)))),oc=0.,wt=0.;const int K=14;
for(int i=0;i<K;i++){float a=(float(i)+rn)/float(K),r=uRad*(.02+.98*a*a);float w=(float(i)*2.39996323+rn*6.2831853);vec2 q=f+vec2(cos(w),sin(w))*max(r*px,1.5+float(i)*.4);vec3 v=at(floor(q))-P;float vv=dot(v,v),vn=dot(v,N);float R=r*1.6+1.;oc+=max(0.,vn-.012*sqrt(vv)-.04)/(sqrt(vv)+.15)*max(0.,1.-vv/(R*R*2.2));wt+=1.;}
float ao=clamp(1.-1.75*oc/wt,0.,1.);ao=ao*ao*(1.6-.6*ao);
float nl=dot(N,uL),sh=0.;if(nl>0.){vec4 s=uLP*vec4(P+N*(.35+.9*(1.-nl)),1.);vec3 c=s.xyz*.5+.5;bool off=any(lessThan(c,vec3(.004)))||any(greaterThan(c,vec3(.996)));const int M=10;for(int i=0;i<M;i++){float r=sqrt((float(i)+rn)/float(M))*uSoft,w=float(i)*2.39996323+rn*6.2831853*3.;sh+=texture(uS,vec3(c.xy+vec2(cos(w),sin(w))*r,c.z-.0006));}sh=off?1.:sh/float(M);}
o=vec4(ao,sh,0.,1.);}`;
const FS_BLUR=HEAD+`in vec2 u;out vec4 o;uniform sampler2D uV,uD,uN;uniform vec2 uDir,uNF;float lin(float z){return uNF.x*uNF.y/(uNF.y-z*(uNF.y-uNF.x));}
void main(){ivec2 f=ivec2(gl_FragCoord.xy),m=textureSize(uD,0)-1;float z=texelFetch(uD,f,0).r;if(z>=1.){o=vec4(1.);return;}float l=lin(z);vec3 n=texelFetch(uN,f,0).xyz*2.-1.;vec2 s=texelFetch(uV,f,0).rg*1.2;float w=1.2;
for(int i=-4;i<=4;i++){if(i==0)continue;ivec2 g=clamp(f+ivec2(uDir)*i,ivec2(0),m);float k=max(0.,1.-abs(lin(texelFetch(uD,g,0).r)-l)/(.0035*l))*max(0.,dot(n,texelFetch(uN,g,0).xyz*2.-1.)*3.-2.)*(1.-abs(float(i))*.16);s+=texelFetch(uV,g,0).rg*k;w+=k;}o=vec4(s/w,0.,1.);}`;
const FS_MIX=HEAD+'uniform sampler2D uA,uB;uniform float uK;out vec4 o;void main(){ivec2 f=ivec2(gl_FragCoord.xy);o=mix(texelFetch(uA,f,0),texelFetch(uB,f,0),uK);}';
const VG=HEAD+'uniform mat4 uVP;uniform vec4 uG;out vec3 vW;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;vW=vec3(uG.xy+p*uG.w,uG.z);gl_Position=uVP*vec4(vW,1.);}';
const FG_PRE=HEAD+'in vec3 vW;out vec4 o;void main(){o=vec4(.5,.5,1.,1.);}';
const FG=HEAD+'in vec3 vW;out vec4 o;uniform sampler2D uVis;uniform vec4 uG;uniform vec3 uBg;uniform vec2 uDk;void main(){vec2 v=texelFetch(uVis,ivec2(gl_FragCoord.xy),0).rg;float f=1.-smoothstep(.45,1.,length(vW.xy-uG.xy)/uG.w);o=vec4(uBg*(1.-f*(uDk.x*(1.-v.g)+uDk.y*(1.-v.r))),1.);}';
const lin=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));
/* 4x4 column major */
const m4=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
function look(e,t,up=[0,0,1]){const n=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)},x=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],f=n([0,1,2].map(i=>t[i]-e[i])),s=n(x(f,up)),u=x(s,f);return new Float32Array([s[0],u[0],-f[0],0,s[1],u[1],-f[1],0,s[2],u[2],-f[2],0,-d(s,e),-d(u,e),d(f,e),1])}
function inv(m){const a=Array.from({length:4},(_,r)=>[0,1,2,3].map(c=>m[c*4+r]).concat([0,1,2,3].map(c=>+(c===r))));for(let i=0;i<4;i++){let p=i;for(let r=i;r<4;r++)if(Math.abs(a[r][i])>Math.abs(a[p][i]))p=r;[a[i],a[p]]=[a[p],a[i]];const d=a[i][i];for(let c=0;c<8;c++)a[i][c]/=d;for(let r=0;r<4;r++)if(r!==i){const f=a[r][i];for(let c=0;c<8;c++)a[r][c]-=f*a[i][c]}}const o=new Float32Array(16);for(let r=0;r<4;r++)for(let c=0;c<4;c++)o[c*4+r]=a[r][4+c];return o}
class View{
 constructor(cv){const gl=this.gl=cv.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'high-performance'});if(!gl)throw Error('no WebGL2');this.cv=cv;this.meshes=[];this.max=900;this.data=new Float32Array(this.max*20);this.q=1;this.bg='#ffffff';this.still=0;
  this.pre=[this.prog(VS,FS_PRE),this.prog(VS,FS_PRE,1)];this.sh=[this.prog(VS,FS_SH),this.prog(VS,FS_SH,1)];this.id=[this.prog(VS,FS_ID),this.prog(VS,FS_ID,1)];this.main=[this.prog(VS,FS),this.prog(VS,FS,1)];this.line=[this.prog(VS,FS_LINE),this.prog(VS,FS_LINE,1)];
  this.pv=this.prog(VQ,FS_VIS);this.pb=this.prog(VQ,FS_BLUR);this.pm=this.prog(VQ,FS_MIX);this.px=this.prog(VQ,FS_FIX);this.gp=this.prog(VG,FG_PRE);this.gm=this.prog(VG,FG);this.none=gl.createVertexArray();
  this.ti=this.tex(gl.RGBA32F,5,this.max,gl.RGBA,gl.FLOAT,gl.NEAREST);const S=this.SM=Math.min(2048,gl.getParameter(gl.MAX_TEXTURE_SIZE));this.ts=this.tex(gl.DEPTH_COMPONENT24,S,S,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);this.fs=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.fs);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,this.ts,0);gl.drawBuffers([gl.NONE]);
  this.fi=gl.createFramebuffer();this.tid=this.tex(gl.RGBA8,1,1,gl.RGBA,gl.UNSIGNED_BYTE,gl.NEAREST);gl.bindFramebuffer(gl.FRAMEBUFFER,this.fi);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.tid,0);const rb=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,rb);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,1,1);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,rb);this.w=this.h=0}
 prog(v,f,clip){const gl=this.gl,p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f.replace('#DEF',clip?'#define CLIP':'')]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const u={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i);u[a.name]=[gl.getUniformLocation(p,a.name),a.type]}return{p,u}}
 set(P,o){const gl=this.gl;for(const k in o){const u=P.u[k];if(!u)continue;const[l,t]=u,v=o[k];t===gl.FLOAT?gl.uniform1f(l,v):t===gl.FLOAT_VEC2?gl.uniform2fv(l,v):t===gl.FLOAT_VEC3?gl.uniform3fv(l,v):t===gl.FLOAT_VEC4?gl.uniform4fv(l,v):t===gl.FLOAT_MAT4?gl.uniformMatrix4fv(l,false,v):gl.uniform1i(l,v)}}
 tex(i,w,h,f,t,m){const gl=this.gl,x=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,x);gl.texStorage2D(gl.TEXTURE_2D,1,i,w,h);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,m],[gl.TEXTURE_MAG_FILTER,m],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);return x}
 bind(n,t){const gl=this.gl;gl.activeTexture(gl.TEXTURE0+n);gl.bindTexture(gl.TEXTURE_2D,t)}
 addMesh(q,t,k,o){const gl=this.gl,b=build(q,t,k),va=gl.createVertexArray(),vb=gl.createBuffer(),mk=(ix)=>{const v=gl.createVertexArray();gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,12,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.BYTE,true,12,8);const e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);gl.bindVertexArray(null);return v};
  gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b.buf,gl.STATIC_DRAW);const m={f:mk(b.idx),l:mk(b.ln),nf:b.idx.length,nl:b.ln.length,ty:b.big?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT,q:[...o,k],inst:[]};this.meshes.push(m);return m}
 size(w,h){if(w===this.w&&h===this.h)return;const gl=this.gl;for(const x of this.fbt||[])gl.deleteTexture(x);for(const x of this.fbo||[])gl.deleteFramebuffer(x);this.w=w;this.h=h;this.cv.width=w;this.cv.height=h;const N=gl.NEAREST,r8=()=>this.tex(gl.RG8,w,h,gl.RG,gl.UNSIGNED_BYTE,N);this.tn=this.tex(gl.RGBA8,w,h,gl.RGBA,gl.UNSIGNED_BYTE,N);this.td=this.tex(gl.DEPTH_COMPONENT24,w,h,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,N);this.v=[r8(),r8(),r8(),r8()];this.fbt=[this.tn,this.td,...this.v];
  const fb=(t,d)=>{const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);if(d)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,d,0);return f};this.fp=fb(this.tn,this.td);this.fz=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.fz);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,this.td,0);gl.drawBuffers([gl.NONE]);this.fv=this.v.map(t=>fb(t));this.fbo=[this.fp,this.fz,...this.fv];this.still=0}
 /* cam {eye,target,fov}; list per mesh: inst=[{m:3x4,c:[r,g,b],a,id,clip,hl}] */
 upload(){const gl=this.gl,D=this.data;let i=0;for(const m of this.meshes){m.r=[];const L=m.inst.filter(q=>q.a>.02);for(const want of[[0,0],[0,1],[1,0],[1,1]]){const s=i;for(const q of L){if((q.a<.985?1:0)!==want[0]||(q.clip?1:0)!==want[1]||i>=this.max)continue;const o=i*20;D.set(q.m,o);D[o+12]=q.c[0];D[o+13]=q.c[1];D[o+14]=q.c[2];D[o+15]=want[0]?q.a:1;D[o+16]=q.id;D[o+17]=want[1];D[o+18]=q.hl||0;D[o+19]=q.dim||0;i++}m.r.push([s,i-s])}}this.count=i;gl.bindTexture(gl.TEXTURE_2D,this.ti);if(i)gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,5,i,gl.RGBA,gl.FLOAT,D,0)}
 draw(P,sets,o,lines){const gl=this.gl;for(const k of sets){const p=P[k&1];let on=false;for(const m of this.meshes){const[s,n]=m.r[k];if(!n)continue;if(!on){gl.useProgram(p.p);this.set(p,o);on=true}gl.uniform1i(p.u.uBase[0],s);gl.uniform4fv(p.u.uQ[0],m.q);gl.bindVertexArray(lines?m.l:m.f);lines?gl.drawElementsInstanced(gl.LINES,m.nl,m.ty,0,n):gl.drawElementsInstanced(gl.TRIANGLES,m.nf,m.ty,0,n)}}}
 quad(P,o,f,n=3){const gl=this.gl;gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.useProgram(P.p);this.set(P,o);gl.bindVertexArray(this.none);gl.drawArrays(n===4?gl.TRIANGLE_STRIP:gl.TRIANGLES,0,n)}
 matrices(cam){const a=this.w/this.h,f=1/Math.tan(cam.fov*Math.PI/360),d=Math.hypot(...[0,1,2].map(i=>cam.eye[i]-cam.target[i])),n=Math.max(20,d-900),r=d+2200,V=look(cam.eye,cam.target),k=cam.shift||[0,0],P=new Float32Array([f/a,0,0,0,0,f,0,0,k[0],k[1],-(r+n)/(r-n),-1,0,0,-2*r*n/(r-n),0]);return{VP:m4(P,V),V,P,n,r,f,d}}
 render(cam,S){const gl=this.gl,X=this.matrices(cam),W=S.stage,L=S.light,fx=S.fx!==false;this.X=X;this.upload();gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(true);gl.colorMask(true,true,true,true);
  const c=S.center,e=S.radius,el=[0,1,2].map(i=>c[i]+L[i]*e*2),LV=look(el,c,Math.abs(L[2])>.98?[0,1,0]:[0,0,1]),LP=new Float32Array([1/e,0,0,0,0,1/e,0,0,0,0,-1/(1.6*e),0,0,0,-2/1.6,1]);LP[10]=-2/(3.2*e);LP[14]=-(3.6*e+.4*e)/(3.2*e);const LVP=m4(LP,LV);
  this.bind(0,this.ti);const cw=S.clipW||[0,0,0,1],base={uI:0,uVP:X.VP,uW:W,uClip:S.clip||[0,0,0,1],uCw:cw,uEye:cam.eye,uPull:0};
  if(fx){gl.bindFramebuffer(gl.FRAMEBUFFER,this.fs);gl.viewport(0,0,this.SM,this.SM);gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.2,2);this.draw(this.sh,[0,1],{...base,uVP:LVP});gl.disable(gl.POLYGON_OFFSET_FILL);
   gl.viewport(0,0,this.w,this.h);gl.bindFramebuffer(gl.FRAMEBUFFER,this.fp);gl.clearColor(.5,.5,1,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);this.draw(this.pre,[0,1],base);if(S.ground)this.quad(this.gp,{uVP:X.VP,uG:S.ground},this.fp,4);const IV=inv(X.VP),fix={uN:2,uIVP:IV,uVP:X.VP,uCw:cw,uEye:cam.eye,uR:[this.w,this.h]};if(S.clip){this.bind(1,this.ti);this.bind(2,this.tn);gl.depthFunc(gl.ALWAYS);this.quad(this.px,fix,this.fz);gl.depthFunc(gl.LEQUAL)}S.fix=fix;
   gl.disable(gl.DEPTH_TEST);this.bind(1,this.td);this.bind(2,this.tn);this.bind(3,this.ts);const seed=this.still%64;this.quad(this.pv,{uD:1,uN:2,uS:3,uIVP:IV,uVP:X.VP,uLP:LVP,uEye:cam.eye,uL:L,uR:[this.w,this.h],uPx:this.h*X.f/2,uSeed:seed,uSoft:(S.soft||3)/(2*e),uRad:S.rad||42},this.fv[0]);
   const nf=[X.n,X.r],bl=(a,b,x,y)=>{this.bind(4,this.v[a]);this.quad(this.pb,{uV:4,uD:1,uN:2,uDir:[x,y],uNF:nf},this.fv[b])};bl(0,1,1,0);bl(1,0,0,1);
   let out=0;if(this.still>0){const o=this.acc,n=5-o;this.bind(4,this.v[o]);this.bind(5,this.v[0]);this.quad(this.pm,{uA:4,uB:5,uK:1/(this.still+1)},this.fv[n]);out=this.acc=n}else{this.bind(4,this.v[0]);this.bind(5,this.v[0]);this.quad(this.pm,{uA:4,uB:5,uK:1},this.fv[2]);out=this.acc=2}
   this.bind(6,this.v[out]);gl.enable(gl.DEPTH_TEST)}
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,this.w,this.h);const bg=[1,3,5].map(i=>parseInt(S.bg.slice(i,i+2),16)/255);gl.clearColor(...bg,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const lt={...base,uBg:bg,uVis:6,uFx:fx?1:0,uL:L,uL2:S.light2,uSky:S.sky,uGnd:S.gnd,uKey:S.key};this.draw(this.main,[0,1],lt);if(S.ground&&fx)this.quad(this.gm,{uVP:X.VP,uVis:6,uG:S.ground,uBg:bg,uDk:S.dark},null,4);
  if(S.clip&&fx){this.bind(2,this.tn);gl.colorMask(false,false,false,false);gl.depthFunc(gl.ALWAYS);this.quad(this.px,S.fix,null);gl.depthFunc(gl.LEQUAL);gl.colorMask(true,true,true,true)}
  gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);gl.depthMask(false);this.draw(this.line,[0,1],{...base,uBg:bg,uPull:.00012,uInk:S.ink},true);
  if(this.meshes.some(m=>m.r[2][1]||m.r[3][1])){gl.depthMask(true);gl.colorMask(false,false,false,false);this.draw(this.main,[2,3],lt);gl.colorMask(true,true,true,true);gl.depthMask(false);this.draw(this.main,[2,3],lt);this.draw(this.line,[2,3],{...base,uBg:bg,uPull:.00012,uInk:S.ink},true)}gl.depthMask(true);gl.disable(gl.BLEND);this.still++}
 /* part under a pixel (canvas pixels, origin top left) */
 pick(x,y,cam,S){const gl=this.gl,X=this.matrices(cam),w=this.w,h=this.h,px=(2*x/w-1),py=1-2*y/h,Z=new Float32Array([w,0,0,0,0,h,0,0,0,0,1,0,-px*w,-py*h,0,1]);gl.bindFramebuffer(gl.FRAMEBUFFER,this.fi);gl.viewport(0,0,1,1);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.clearColor(1,1,1,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);this.bind(0,this.ti);this.draw(this.id,[0,1],{uI:0,uVP:m4(Z,X.VP),uW:S.stage,uClip:S.clip||[0,0,0,1],uCw:S.clipW||[0,0,0,1],uEye:cam.eye,uPull:0});const b=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,b);const i=b[0]+256*b[1];return i===65535?-1:i}
 /* world point -> css pixels */
 project(p){const m=this.X.VP,w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15],x=(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w,y=(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w;return[(x+1)/2,(1-y)/2,w]}
}
root.GLV={View,rodMesh,lin,look};
})(window);
