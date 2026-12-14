/* RISK OP — rendu d'eau (version test, 08/12/2026), carte 3D seulement. Remplace la mer peinte, sans rien changer au jeu.
   Techniques reprises des références classiques du temps réel :
   - vagues de Gerstner sur une grille qui suit la caméra (déplacement réel de la surface, crêtes pointues) et leurs normales
     analytiques (NVIDIA GPU Gems, ch. 1 « Effective Water Simulation from Physical Models ») ;
   - détail de surface par normales de bruit qui défilent, reflet du ciel par la normale (Fresnel de Schlick), reflet du soleil ;
   - transparence selon la profondeur : le fond de sable se voit dans les hauts-fonds, absorbé d'abord dans le rouge, avec
     caustiques animées (même idée que la démo « WebGL Water » d'Evan Wallace) ;
   - écume sur les crêtes et le long des côtes, ressac (distance à la côte : texture DF de 61-monde3d.js).
   Zones du canon conservées (61) : Calm Belts en mer d'huile, Grand Line plus forte, Nouveau Monde plus encore, grains.
   [I] toutes les valeurs (couleurs, hauteurs, longueurs d'onde). Temps W3.T, figé si mouvement réduit. */
const EAU={on:true,prog:null,gl:null,N:160,ib:null,vb:null,fb:null,ni:0,fail:''};
try{if(localStorage.getItem('rk-eau')==='0')EAU.on=false;}catch(_){}
const EAU_COMMUN='float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}'
 +'float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y);}'
 +'float yb(vec2 m){return m.y+(vn(m*.018)-.5)*26.+(vn(m*.07)-.5)*7.;}'   /* bords des Calm Belts irréguliers (les zones du jeu restent droites) */
 +'float belt(vec2 m){float y=yb(m);return max(smoothstep(278.,300.,y)*(1.-smoothstep(325.,347.,y)),smoothstep(538.,560.,y)*(1.-smoothstep(585.,607.,y)));}'
 +'float gline(vec2 m){float y=yb(m);return smoothstep(328.,350.,y)*(1.-smoothstep(535.,557.,y));}'
 +'float grain(vec2 m,float t){return smoothstep(.62,.8,vn(m/95.+vec2(t*.05,-t*.03))*.7+vn(m/40.-vec2(t*.09,t*.02))*.3)*gline(m);}'
 +'float force(vec2 m,float t){float g=gline(m),w=1.-smoothstep(690.,710.,m.x);return (mix(.7,1.,g)+.35*g*w+.9*grain(m,t))*(1.-belt(m)*.96);}';
const EAU_VS='precision highp float;attribute vec3 p;uniform vec3 eye,cr,cu,cf;uniform vec4 P;uniform vec2 gc;uniform float gh,cel,amp,T;uniform vec3 IS[24];uniform float NI;'
 +'varying vec3 wp,nG;varying float vz,hz,ht;'+EAU_COMMUN
 +'void main(){vec2 m=gc+p.xy*gh;float a=amp*force(m,T);'
 +'float e=1.-smoothstep(.45,.95,length(p.xy));a*=e;'
 +'float o=1.;for(int i=0;i<24;i++){if(float(i)>=NI)break;float d=distance(m,IS[i].xy);o*=smoothstep(IS[i].z*.92,IS[i].z*1.45,d);}a*=o;'
 /* vagues de Gerstner : direction, longueur d'onde, amplitude ; les ondes plus courtes que ~4 mailles s'effacent (pas de crénelage) */
 +'vec3 q=vec3(m,0.);vec3 n=vec3(0.,0.,1.);float H=0.;'
 +'vec2 D[5];D[0]=normalize(vec2(.8,.6));D[1]=normalize(vec2(.35,.94));D[2]=normalize(vec2(.97,-.24));D[3]=normalize(vec2(-.45,.89));D[4]=normalize(vec2(.6,-.8));'
 +'float L[5];L[0]=34.;L[1]=21.;L[2]=13.;L[3]=8.;L[4]=5.;float A[5];A[0]=.34;A[1]=.22;A[2]=.13;A[3]=.075;A[4]=.045;'
 +'for(int i=0;i<5;i++){float k=6.2832/L[i],w=sqrt(4.*k),am=A[i]*a*smoothstep(3.*cel,5.*cel,L[i]);float Q=.55/(k*A[i]*5.+.001);float ph=k*dot(D[i],m)-w*T+float(i)*1.7;float S=sin(ph),C=cos(ph);'
 +'q.xy+=Q*am*D[i]*C;q.z+=am*S;H+=am*S;n.xy-=D[i]*k*am*C;n.z-=Q*k*am*S;}'
 +'wp=q;nG=n;hz=H;ht=a*.6;vec3 d=q-eye;float x=dot(d,cr),y=dot(d,cu),z=dot(d,cf);gl_Position=vec4(x*P.x,y*P.y,(z*(P.w+P.z)-2.*P.w*P.z)/(P.w-P.z),z);vz=z;}';
const EAU_FS='#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n'
 +'varying vec3 wp,nG;varying float vz,hz,ht;uniform sampler2D DF;uniform vec3 fogc,eye,sun;uniform float fogd,T,dfOk;'+EAU_COMMUN
 +'float ombre(vec3 q,float t){vec2 p=q.xy/150.+vec2(-t*.045,-t*.012);float n=vn(p)*.65+vn(p*2.3+7.1)*.35;return smoothstep(.56,.74,n)*.24;}'
 +'vec2 grad(vec2 p){float c=vn(p);return vec2(vn(p+vec2(.08,0.))-c,vn(p+vec2(0.,.08))-c)/.08;}'
 +'void main(){vec2 m=wp.xy;float bl=belt(m),gl0=gline(m),west=1.-smoothstep(690.,710.,m.x),st=grain(m,T),fo=force(m,T);'
 +'float d=40.;vec2 uv=m/vec2(1400.,860.);if(dfOk>.5&&uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.)d=texture2D(DF,uv).r*40.;'
 /* lagon : eau à l\'intérieur du contour d\'une île (DF nul) : calme, turquoise, sans écume ni ressac (avant : taches d\'écume « pixelisées ») */
 +'float lag=1.-smoothstep(.15,.9,d);'
 +'float lod=1.-smoothstep(120.,900.,vz);'
 /* normale : vagues + détail de bruit qui défile dans plusieurs directions (plus fort en mer forte, presque rien dans les Calm Belts) */
 +'float lg=1.-smoothstep(150.,600.,vz);vec3 n=normalize(mix(vec3(0.,0.,1.),nG,lg));vec2 g=grad(m*.33+vec2(T*.22,T*.09))*.55+grad(m*.75-vec2(T*.15,-T*.31))*.3+grad(m*1.7+vec2(-T*.4,T*.2))*.15*lod;'
 +'float ds=(.16+.2*fo)*(1.-bl*.85)*mix(.35,1.,lod)*smoothstep(0.,3.,d);n=normalize(n+vec3(-g*ds,0.));'
 +'vec3 v=normalize(eye-wp);float nv=max(dot(n,v),0.);float F=.02+.98*pow(1.-nv,5.);'
 /* reflet : ciel (horizon clair, zénith bleu), assombri dans les grains ; soleil */
 +'vec3 r=reflect(-v,n);r.z=abs(r.z);vec3 sky=mix(vec3(.80,.90,.97),vec3(.30,.56,.86),pow(r.z,.55));sky=mix(sky,vec3(.52,.58,.64),st*.7);'
 +'float sp=pow(max(dot(r,sun),0.),mix(220.,900.,bl))*mix(2.2,3.5,bl)+pow(max(dot(r,sun),0.),18.)*.12;'
 /* corps de l\'eau : couleur de diffusion par mer, transparence et fond de sable dans les hauts-fonds, caustiques */
 +'float east=1.-west,yy=yb(m),north=1.-smoothstep(278.,300.,yy),south=smoothstep(585.,607.,yy);'
 +'vec3 deep=vec3(.04,.38,.62)*east*north+vec3(.035,.32,.56)*west*north+vec3(.035,.35,.58)*west*south+vec3(.04,.37,.60)*east*south;'
 +'deep+=gl0*mix(vec3(.03,.29,.55),vec3(.02,.21,.45),west);deep=mix(deep,vec3(.04,.22,.28),bl);deep=mix(deep,vec3(.03,.15,.26),st*.55);deep=mix(deep,vec3(.05,.50,.60),lag);'
 +'float dep=mix(max(d*.42,.05)+hz,.75,lag);vec3 tr=exp(-dep*vec3(.62,.2,.11));'
 +'vec2 cq=m*.55;float ca=1.-smoothstep(.0,.06,abs(vn(cq+vec2(T*.25,0.))-vn(cq*1.25+vec2(5.,-T*.2))));'
 +'vec3 bed=vec3(.86,.79,.60)*(.8+.55*ca*exp(-dep*.35)*(1.-lag*.7))*(.75+.25*mix(vn(m*.4),.6,lag));'
 +'vec3 body=deep*(1.-tr)+bed*tr;body+=vec3(.03,.32,.30)*clamp(hz*1.6,0.,1.)*(.4+.6*max(dot(v,-sun),0.));body=mix(body,vec3(.24,.74,.78)*(.92+.08*vn(m*.15+T*.05)),lag*.8);'
 /* ombres des Rois des mers sous les Calm Belts */
 +'float sk=vn(vec2(m.x/38.-T*.04,m.y/9.)+17.)*vn(vec2(m.x/70.+T*.02,m.y/14.)+3.);body*=1.-smoothstep(.42,.52,sk)*bl*.6;'
 /* très près (combats, D 7-30 u ; carte zoomée ≈ 130 u) : ombres de nuages et écume de côte (distance DF grossière) agrandies en taches floues à bord net : on les efface */
 +'float pres=smoothstep(15.,60.,vz);'
 +'float cs=ombre(wp,T)*pres;body*=1.-cs;sky*=1.-cs*.5;'
 +'vec3 c=mix(body,sky,F)+vec3(1.,.96,.86)*sp*(1.-cs*2.);'
 /* écume : crêtes (mer forte), bord de côte et rouleaux du ressac */
 +'float fn=vn(m*.6+vec2(T*.3,0.))*.6+vn(m*1.5-vec2(0.,T*.45))*.4;'   /* écume plus douce (motif plus large, bords fondus) */
 +'float crest=smoothstep(.5,.95,hz/(ht+.001))*smoothstep(.85,1.3,fo)*smoothstep(.45,.7,fn);'
 +'float rive=(1.-smoothstep(.2,2.4+.8*sin(T*1.3+m.x*.2),d))*smoothstep(.2,.75,fn)*.85;'
 +'float rou=smoothstep(.82,1.,sin(d*1.05-T*1.7+vn(m*.07)*5.))*(1.-smoothstep(1.,8.,d))*smoothstep(.25,.7,fn);'
 +'float fm=clamp(crest*.85+(rive+rou*.7)*pres,0.,1.)*(1.-bl*.9)*(1.-lag);c=mix(c,vec3(.95,.97,.98)*(.82+.18*n.z),fm);'
 /* courants des Blues vers Reverse Mountain */
 +'float rlx=abs(m.x-700.);float cu=(1.-gl0)*(1.-bl)*smoothstep(17.,24.,rlx)*(1.-smoothstep(40.,70.,rlx));'
 +'float fl=sin(abs(m.y-445.)*.3+T*2.2+vn(m*.08)*4.);c+=vec3(.6,.85,.95)*smoothstep(.9,1.,fl)*smoothstep(.45,.7,vn(vec2(m.x*.2,m.y*.03-T*.1)))*cu*.18;'
 +'float f=clamp((vz-fogd)/(fogd*1.9),0.,.8);c=mix(c,fogc,f);gl_FragColor=vec4(c,1.);}';
function eauProg(gl){
  const sh=(ty,src)=>{const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,EAU_VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,EAU_FS));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const U={};for(const n of ['eye','cr','cu','cf','P','gc','gh','cel','amp','T','IS','NI','DF','fogc','fogd','sun','dfOk'])U[n]=gl.getUniformLocation(p,n);
  /* grille N×N en coordonnées [-1, 1] (positionnée et étirée par gc / gh) */
  const N=EAU.N,V=new Float32Array(N*N*3),I=new Uint16Array((N-1)*(N-1)*6);let k=0;
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){V[k++]=i/(N-1)*2-1;V[k++]=j/(N-1)*2-1;V[k++]=0;}
  k=0;for(let j=0;j<N-1;j++)for(let i=0;i<N-1;i++){const a=j*N+i;I[k++]=a;I[k++]=a+1;I[k++]=a+N+1;I[k++]=a;I[k++]=a+N+1;I[k++]=a+N;}
  const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,V,gl.STATIC_DRAW);
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,I,gl.STATIC_DRAW);
  return {p,U,vb,ib,ni:I.length,fb:gl.createBuffer(),lp:gl.getAttribLocation(p,'p')};}
/* dessin : grille animée autour du point visé, puis un cadre plat (sans vagues) jusqu'au bord du monde, sans recouvrement */
function eauDraw(c,near,far,fog,fd){
  if(!EAU.on||EAU.fail)return false;const gl=W3.gl;
  try{if(EAU.gl!==gl){EAU.gl=gl;EAU.prog=eauProg(gl);}}catch(err){EAU.fail=String(err&&err.message||err);console.warn('eau',EAU.fail);return false;}
  const P=EAU.prog,U=P.U;gl.useProgram(P.p);
  gl.uniform3fv(U.eye,c.eye);gl.uniform3fv(U.cr,c.r);gl.uniform3fv(U.cu,c.u);gl.uniform3fv(U.cf,c.f);gl.uniform4f(U.P,1/c.tx,1/c.ty,near,far);
  gl.uniform3fv(U.fogc,fog);gl.uniform1f(U.fogd,fd);gl.uniform1f(U.T,W3.T||0);gl.uniform3fv(U.sun,R3_SUN);
  gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,W3.dfTex||W3.seaTex);gl.uniform1i(U.DF,1);gl.uniform1f(U.dfOk,W3.dfTex?1:0);gl.activeTexture(gl.TEXTURE0);
  /* grille : centrée un peu en avant du point visé (la perspective montre plus de mer au loin), maille calée pour ne pas « nager » */
  const hx=c.f[0],hy=c.f[1],hl=Math.hypot(hx,hy)||1,gh=Math.max(70,c.D*c.tx*2.4),cel=2*gh/(EAU.N-1);
  let gx=c.cx+hx/hl*gh*.3,gy=c.cy+hy/hl*gh*.3;gx=Math.round(gx/(cel*2))*cel*2;gy=Math.round(gy/(cel*2))*cel*2;
  const IS=new Float32Array(72);let ni=0;const L=terrs.map(t=>[Math.hypot(t.x-gx,t.y-gy)-t.rad,t]).filter(a=>a[0]<gh*1.5).sort((a,b)=>a[0]-b[0]).slice(0,24);
  for(const [,t] of L){const m=W3.models.get(t.id);let r=t.rad;if(m&&m.rc){r=0;for(let i=0;i<16;i++){const v=m.rc((i+.5)/16*6.2832-3.1416);if(isFinite(v))r=Math.max(r,v);}if(!(r>0))r=t.rad;}   /* angle -3,1416 < -π : rc rendait NaN, et l'eau n'était plus aplanie sous les îles (vagues par-dessus les îles basses) */IS[ni*3]=t.x;IS[ni*3+1]=t.y;IS[ni*3+2]=r;ni++;}
  gl.uniform3fv(U.IS,IS);gl.uniform1f(U.NI,ni);
  gl.disable(gl.BLEND);gl.depthMask(true);
  for(let k=0;k<8;k++)gl.disableVertexAttribArray(k);gl.enableVertexAttribArray(P.lp);
  gl.uniform2f(U.gc,gx,gy);gl.uniform1f(U.gh,gh);gl.uniform1f(U.cel,cel);gl.uniform1f(U.amp,1);
  gl.bindBuffer(gl.ARRAY_BUFFER,P.vb);gl.vertexAttribPointer(P.lp,3,gl.FLOAT,false,12,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,P.ib);gl.drawElements(gl.TRIANGLES,P.ni,gl.UNSIGNED_SHORT,0);
  /* cadre plat autour de la grille (coordonnées monde : gc = 0, gh = 1, sans vagues) */
  const X0=-1800,X1=3200,Y0=-1400,Y1=2300,a=gx-gh,b=gx+gh,e=gy-gh,f=gy+gh,F=[];
  /* cadre découpé en dalles de 250 au plus : un seul très grand triangle qui passe derrière la caméra était mal découpé et recouvrait
   les îles basses (Whole Cake) d'une eau « pixelisée » */
  /* dalles qui passent derrière la caméra (ou trop près) : ignorées, elles sont hors de l'écran et leur découpage donnait une profondeur fausse */
  const vz=(x,y)=>(x-c.eye[0])*c.f[0]+(y-c.eye[1])*c.f[1]-c.eye[2]*c.f[2];
  const quad=(x0,y0,x1,y1)=>{if(x1<=x0||y1<=y0)return;const nx=Math.ceil((x1-x0)/250),ny=Math.ceil((y1-y0)/250);
    for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const u0=x0+(x1-x0)*i/nx,u1=x0+(x1-x0)*(i+1)/nx,v0=y0+(y1-y0)*j/ny,v1=y0+(y1-y0)*(j+1)/ny;if(Math.min(vz(u0,v0),vz(u1,v0),vz(u0,v1),vz(u1,v1))<near)continue;F.push(u0,v0,0,u1,v0,0,u1,v1,0,u0,v0,0,u1,v1,0,u0,v1,0);}};
  quad(X0,Y0,X1,e);quad(X0,f,X1,Y1);quad(X0,e,a,f);quad(b,e,X1,f);
  gl.uniform2f(U.gc,0,0);gl.uniform1f(U.gh,1);gl.uniform1f(U.amp,0);gl.uniform1f(U.cel,50);
  gl.bindBuffer(gl.ARRAY_BUFFER,P.fb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(F),gl.DYNAMIC_DRAW);gl.vertexAttribPointer(P.lp,3,gl.FLOAT,false,12,0);gl.drawArrays(gl.TRIANGLES,0,F.length/3);
  gl.disableVertexAttribArray(P.lp);EAU.gh=gh;EAU.cel=cel;
  return true;}
window.__EAU=EAU;
