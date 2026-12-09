/* ================= STYLE ANIMÉ (« toon ») des îles Blender en 3D (version test, 08/12/2026) =================
   Équivalent, dans le moteur WebGL du jeu, des outils de la bibliothèque Blender RISK OP du PC (groupe RO_Toon, matériau RO_Contour) :
   1. ombrage en aplats : la lumière du soleil passe en deux tons nets (éclairé / ombre) au lieu d'un dégradé ; l'ombre est teintée
      violet-bleu (OMBRE, même teinte que toon_lib.py) et les ombres portées gardent le même ton ; couleurs un peu plus saturées ;
   2. trait d'encre par coque inversée (comme le Solidify « RO_Trait » de toon_lib.py) : chaque modèle est redessiné légèrement gonflé
      le long de ses normales lissées, faces avant masquées, en encre sombre ; l'épaisseur est fixée en pixels à l'écran et le trait
      n'est dessiné que pour les îles vues de près.
   Les réglages (seuils, teintes, épaisseur) sont une interprétation [I] du style de l'anime One Piece, pas une valeur tirée de l'œuvre.
   Interrupteur : bouton « Style : animé / classique » (localStorage rk-toon = 0 pour le style d'avant). Sans effet sur la partie. */
const TOON=(()=>{let on=true;try{on=localStorage.getItem('rk-toon')!=='0';}catch(_){}
  return {on,trait:true,px:1.35,omax:.22,cull:'FRONT',ombre:[.62,.55,.82],fail:false,err:''};})();
/* éclairage cuit d'un sommet, même signature que w3Lit (61-monde3d.js) */
function toonLit(hAt,x,y,z,nx,ny,nz,cr,cg,cb,two,o,k){
  const L=R3_SUN;let df=nx*L[0]+ny*L[1]+nz*L[2];if(two){if(df<0){nx=-nx;ny=-ny;nz=-nz;df=-df;}}else df=Math.max(df,0);
  let sh=1;const qx=x+nx*.38,qy=y+ny*.38,qz=z+nz*.38;for(let i=1;i<34;i++){const kk=i*.28;if(hAt(qx+L[0]*kk,qy+L[1]*kk)>qz+L[2]*kk+.12){sh=0;break;}}
  let ao=0;for(let i=0;i<8;i++){const a=i*.785;ao+=Math.max(0,Math.min(1,(hAt(x+Math.cos(a)*1.1,y+Math.sin(a)*1.1)-z)/1.4));}ao=1-ao/8*.30*Math.max(0,Math.min(1,nz));
  /* saturation ×1,15 sur la couleur peinte */
  const lm0=cr*.3+cg*.59+cb*.11,S=1.15;cr=Math.max(0,lm0+(cr-lm0)*S);cg=Math.max(0,lm0+(cg-lm0)*S);cb=Math.max(0,lm0+(cb-lm0)*S);
  /* deux tons : éclairé si la face regarde le soleil et n'est pas dans une ombre portée ; transition courte (pas de dégradé) */
  const e=df*sh,t=Math.max(0,Math.min(1,(e-.16)/.10)),tt=t*t*(3-2*t);
  const O=TOON.ombre,hi=1.02+.05*Math.max(0,nz),a=.88+.12*ao;
  o[k]=cr*(O[0]+(hi*1.03-O[0])*tt)*a;o[k+1]=cg*(O[1]+(hi-O[1])*tt)*a;o[k+2]=cb*(O[2]+(hi*.95-O[2])*tt)*a;o[k+3]=nz;}
/* normales lissées par position (les modèles sont en facettes : sans ce lissage, la coque s'ouvrirait aux arêtes) */
function toonHull(mesh){
  const {P,N,nv}=mesh,key=new Map(),idx=new Int32Array(nv),acc=[];
  for(let v=0;v<nv;v++){const o=v*3,kk=Math.round(P[o]*500)+','+Math.round(P[o+1]*500)+','+Math.round(P[o+2]*500);let j=key.get(kk);
    if(j===undefined){j=acc.length/3;key.set(kk,j);acc.push(0,0,0);}idx[v]=j;acc[j*3]+=N[o];acc[j*3+1]+=N[o+1];acc[j*3+2]+=N[o+2];}
  const H=new Float32Array(nv*6);
  for(let v=0;v<nv;v++){const o=v*3,j=idx[v]*3;let x=acc[j],y=acc[j+1],z=acc[j+2];const l=Math.hypot(x,y,z)||1;H[v*6]=P[o];H[v*6+1]=P[o+1];H[v*6+2]=P[o+2];H[v*6+3]=x/l;H[v*6+4]=y/l;H[v*6+5]=z/l;}
  return H;}
{const c0=blxCuire;blxCuire=async function(name,lod,mesh){const B=await c0(name,lod,mesh);
  if(TOON.on&&TOON.trait&&!TOON.fail){try{B.hull=toonHull(mesh);}catch(err){console.warn('trait d\'encre',err);}}return B;};}
function toonUpHull(G,H){if(G.draw!=='el'||!W3.gl)return;const gl=W3.gl;
  if(typeof MES!=='undefined')MES.tag={ile:'trait',role:'coque'};
  try{G.hvb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,G.hvb);gl.bufferData(gl.ARRAY_BUFFER,H,gl.STATIC_DRAW);G.octets+=H.byteLength;}
  finally{if(typeof MES!=='undefined')MES.tag=null;}}
{const d0=blxDrop3;blxDrop3=function(I,lod){const G=I.g3[lod];if(G&&G.hvb&&W3.gl){try{W3.gl.deleteBuffer(G.hvb);}catch(_){}G.hvb=null;}return d0(I,lod);};}
const TOON_VS='attribute vec3 p;attribute vec3 n;uniform vec3 eye,cr,cu,cf,off;uniform vec4 P;uniform float ow,omax;varying float vz;'
 +'void main(){vec3 q=p+off;float z0=dot(q-eye,cf);q+=n*min(ow*max(z0,0.),omax);vec3 d=q-eye;float x=dot(d,cr),y=dot(d,cu),z=dot(d,cf);'
 +'gl_Position=vec4(x*P.x,y*P.y,(z*(P.w+P.z)-2.*P.w*P.z)/(P.w-P.z),z);vz=z;}';
const TOON_FS='precision mediump float;varying float vz;uniform vec3 fogc,ink;uniform float fogd;'
 +'void main(){float f=clamp((vz-fogd)/(fogd*1.6),0.,.7);gl_FragColor=vec4(mix(ink,fogc,f),1.);}';
function toonProg(){const gl=W3.gl;if(TOON.gl&&TOON.gl.gl===gl)return TOON.gl;
  const sh=(ty,src)=>{const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,TOON_VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,TOON_FS));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const U={};for(const n of ['eye','cr','cu','cf','off','P','ow','omax','fogc','fogd','ink'])U[n]=gl.getUniformLocation(p,n);
  return TOON.gl={gl,p,U,lp:gl.getAttribLocation(p,'p'),ln:gl.getAttribLocation(p,'n')};}
{const d0=blxDraw3;blxDraw3=function(c,list,PK,near,far,fog,fd){
  const tris=d0(c,list,PK,near,far,fog,fd);if(!TOON.on||!TOON.trait||TOON.fail)return tris;
  let gl=null,P=null;
  try{for(const t of list){const m=W3.models.get(t.id),I=m&&BLX.isl[m.bx];if(!I)continue;const k=PK.get(t.id)||0;if(k<3)continue;   /* coque d'encre : îles vues de près seulement */
      const G=I.vu3&&I.g3[I.vu3];if(!G||G.st!=='pret'||!G.hvb||!G.ib)continue;
      if(!P){P=toonProg();gl=P.gl;const U=P.U;gl.useProgram(P.p);gl.uniform3fv(U.eye,c.eye);gl.uniform3fv(U.cr,c.r);gl.uniform3fv(U.cu,c.u);gl.uniform3fv(U.cf,c.f);
        gl.uniform4f(U.P,1/c.tx,1/c.ty,near,far);gl.uniform3fv(U.fogc,fog);gl.uniform1f(U.fogd,fd);gl.uniform3f(U.ink,.10,.065,.09);
        gl.uniform1f(U.ow,TOON.px*2*c.ty/(gl.drawingBufferHeight||800));gl.uniform1f(U.omax,TOON.omax);
        gl.enable(gl.CULL_FACE);gl.cullFace(TOON.cull==='BACK'?gl.BACK:gl.FRONT);}
      const n=G.fin[Math.max(1,Math.min(4,blxLvl(t)||1))];gl.uniform3f(P.U.off,t.x,t.y,blxMonte(I));
      gl.bindBuffer(gl.ARRAY_BUFFER,G.hvb);gl.enableVertexAttribArray(P.lp);gl.vertexAttribPointer(P.lp,3,gl.FLOAT,false,24,0);gl.enableVertexAttribArray(P.ln);gl.vertexAttribPointer(P.ln,3,gl.FLOAT,false,24,12);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,G.ib);gl.drawElements(gl.TRIANGLES,n,G.type,0);}}
  catch(e){TOON.fail=true;TOON.err=String(e&&e.message||e);console.warn('trait d\'encre désactivé :',TOON.err);}
  if(gl){gl.disable(gl.CULL_FACE);if(P.ln>=0)gl.disableVertexAttribArray(P.ln);}
  return tris;};}
/* bascule : les modèles déjà cuits sont recuits avec l'autre éclairage */
TOON.set=function(v){TOON.on=!!v;try{localStorage.setItem('rk-toon',v?'1':'0');}catch(_){}
  for(const I of Object.values(BLX.isl)){for(const l of ['lod0','lod1','lod2'])blxDrop3(I,l);I.ready3=false;}
  blxRefresh();toonBtn();dirty=true;};
function toonBtn(){let b=document.getElementById('toon-btn');
  if(!b){b=document.createElement('button');b.id='toon-btn';b.type='button';b.addEventListener('click',e=>{e.stopPropagation();TOON.set(!TOON.on);});document.body.appendChild(b);
    const st=document.createElement('style');st.textContent='#toon-btn{position:fixed;right:14px;bottom:162px;z-index:9999;font:600 12px system-ui,sans-serif;padding:7px 11px;border-radius:9px;border:1px solid #f2c75c;background:#000c;color:#f2c75c;cursor:pointer}#toon-btn[aria-pressed="false"]{border-color:#8aa;color:#cde}body.rtrun #toon-btn,body.tacrun #toon-btn{bottom:auto;top:190px;right:14px}';document.head.appendChild(st);}
  b.textContent='Style : '+(TOON.on?'animé':'classique');b.title='Îles en 3D : ombres en aplats teintées et trait d\'encre (style anime), ou éclairage d\'avant. Sans effet sur la partie.';b.setAttribute('aria-pressed',TOON.on?'true':'false');}
toonBtn();
/* ---------- 3. post-process plein écran (« passe de style animé ») ----------
   La scène 3D (mer, îles, mouettes, Red Line) est dessinée dans une image hors écran avec sa profondeur, puis recopiée à l'écran
   par un shader qui : (a) trace un trait d'encre partout où la profondeur saute (silhouettes des îles sur la mer, bords des falaises,
   bâtiments les uns devant les autres) — détection de contours de Sobel sur la profondeur linéaire, épaisseur en pixels ;
   (b) étage légèrement les couleurs (saturation, contraste doux) pour le rendu d'anime ; (c) lisse les marches d'escalier (FXAA
   simplifié, car l'image hors écran n'a pas d'anticrénelage) ; (d) réécrit la profondeur, pour que les personnages et effets
   dessinés ensuite restent bien cachés derrière les îles.
   Il faut WEBGL_depth_texture et EXT_frag_depth ; sinon (ou en cas d'erreur) le jeu dessine comme avant. */
const TPP={on:true,fail:false,err:'',ep:1.0,seuil:.045,force:.85};
const TPP_VS='attribute vec2 a;varying vec2 uv;void main(){uv=a*.5+.5;gl_Position=vec4(a,0.,1.);}';
const TPP_FS='#extension GL_EXT_frag_depth : enable\nprecision highp float;varying vec2 uv;uniform sampler2D C,D;uniform vec2 px;uniform vec4 Z;uniform vec3 ink;uniform float ep,seuil,force;'
 +'float lz(vec2 q){float d=texture2D(D,q).r*2.-1.;return 2.*Z.x*Z.y/(Z.y+Z.x-d*(Z.y-Z.x));}'
 +'vec3 fx(vec2 q){vec3 c=texture2D(C,q).rgb;vec3 n=texture2D(C,q+vec2(0.,px.y)).rgb,s=texture2D(C,q-vec2(0.,px.y)).rgb,e=texture2D(C,q+vec2(px.x,0.)).rgb,w=texture2D(C,q-vec2(px.x,0.)).rgb;'
 +'vec3 L=vec3(.3,.59,.11);float l=dot(c,L),ln=dot(n,L),ls=dot(s,L),le=dot(e,L),lw=dot(w,L);float mx=max(l,max(max(ln,ls),max(le,lw))),mn=min(l,min(min(ln,ls),min(le,lw)));'
 +'if(mx-mn<max(.06,mx*.12))return c;vec2 dir=normalize(vec2(-(ln-ls),(le-lw))+1e-5)*px;return (texture2D(C,q+dir*.5).rgb+texture2D(C,q-dir*.5).rgb+c*2.)*.25;}'
 +'void main(){vec2 o=px*ep;float z=lz(uv);'
 +'float a=lz(uv+vec2(-o.x,o.y)),b=lz(uv+vec2(0.,o.y)),c=lz(uv+o),d=lz(uv+vec2(-o.x,0.)),e=lz(uv+vec2(o.x,0.)),f=lz(uv-o),g=lz(uv+vec2(0.,-o.y)),h=lz(uv+vec2(o.x,-o.y));'
 +'float gx=(c+2.*e+h)-(a+2.*d+f),gy=(a+2.*b+c)-(f+2.*g+h);float ed=length(vec2(gx,gy))/max(z,1e-3);'
 +'float k=smoothstep(seuil,seuil*2.2,ed)*force*(1.-smoothstep(Z.z*.55,Z.z*1.4,z))*step(z,Z.y*.98);'
 +'vec3 col=fx(uv);float lm=dot(col,vec3(.3,.59,.11));col=mix(vec3(lm),col,1.08);col=mix(col,col*col*(3.-2.*col),.18);'
 +'gl_FragColor=vec4(mix(col,ink,k),1.);gl_FragDepthEXT=texture2D(D,uv).r;}';
function tppInit(){const gl=W3.gl;if(TPP.gl&&TPP.gl.gl===gl)return TPP.gl;
  const dt=gl.getExtension('WEBGL_depth_texture'),fd=gl.getExtension('EXT_frag_depth');if(!dt||!fd)throw new Error('extensions WebGL absentes (depth_texture / frag_depth)');
  const sh=(ty,src)=>{const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,TPP_VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,TPP_FS));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const U={};for(const n of ['C','D','px','Z','ink','ep','seuil','force'])U[n]=gl.getUniformLocation(p,n);
  const qb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,qb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1]),gl.STATIC_DRAW);
  return TPP.gl={gl,p,U,qb,la:gl.getAttribLocation(p,'a'),w:0,h:0,fb:null,ct:null,dt:null};}
function tppSize(G,w,h){const gl=G.gl;if(G.fb&&G.w===w&&G.h===h)return;
  if(G.fb){gl.deleteFramebuffer(G.fb);gl.deleteTexture(G.ct);gl.deleteTexture(G.dt);}
  const tex=(fmt,type)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,fmt,w,h,0,fmt,type,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t;};
  gl.activeTexture(gl.TEXTURE0);G.ct=tex(gl.RGBA,gl.UNSIGNED_BYTE);G.dt=tex(gl.DEPTH_COMPONENT,gl.UNSIGNED_INT);
  G.fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,G.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,G.ct,0);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,G.dt,0);
  const st=gl.checkFramebufferStatus(gl.FRAMEBUFFER);gl.bindFramebuffer(gl.FRAMEBUFFER,null);if(st!==gl.FRAMEBUFFER_COMPLETE)throw new Error('image hors écran incomplète ('+st+')');
  G.w=w;G.h=h;if(typeof MES!=='undefined'&&MES.tag===undefined){}}
{const d0=w3Draw;w3Draw=function(c,now){
  if(!TOON.on||!TPP.on||TPP.fail||!W3.gl)return d0(c,now);
  let G;try{G=tppInit();tppSize(G,W3.cv.width,W3.cv.height);}catch(e){TPP.fail=true;TPP.err=String(e&&e.message||e);console.warn('passe de style animé désactivée :',TPP.err);return d0(c,now);}
  const gl=G.gl;gl.bindFramebuffer(gl.FRAMEBUFFER,G.fb);
  try{d0(c,now);}finally{gl.bindFramebuffer(gl.FRAMEBUFFER,null);}
  try{const near=c.near||20,far=c.far||Math.max(6000,c.D*6),fd=c.fogD||c.D*1.8,U=G.U,dpr=Math.max(1,W3.cv.width/Math.max(1,W3.cv.clientWidth||W3.cv.width));
    gl.viewport(0,0,G.w,G.h);gl.useProgram(G.p);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.ALWAYS);gl.depthMask(true);
    gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,G.dt);gl.uniform1i(U.D,3);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,G.ct);gl.uniform1i(U.C,4);gl.activeTexture(gl.TEXTURE0);
    gl.uniform2f(U.px,1/G.w,1/G.h);gl.uniform4f(U.Z,near,far,fd,0);gl.uniform3f(U.ink,.10,.065,.09);gl.uniform1f(U.ep,TPP.ep*Math.min(2,dpr));gl.uniform1f(U.seuil,TPP.seuil);const ppu=G.h/(2*c.ty*Math.max(1,c.D||1)),fz=Math.max(0,Math.min(1,(ppu-2.2)/2.6));gl.uniform1f(U.force,TPP.force*fz*fz*(3-2*fz));   /* vue lointaine : pas de trait (les îles minuscules deviendraient des taches) */
    gl.bindBuffer(gl.ARRAY_BUFFER,G.qb);gl.enableVertexAttribArray(G.la);gl.vertexAttribPointer(G.la,2,gl.FLOAT,false,8,0);gl.drawArrays(gl.TRIANGLES,0,6);
    gl.depthFunc(gl.LEQUAL);}
  catch(e){TPP.fail=true;TPP.err=String(e&&e.message||e);console.warn('passe de style animé désactivée :',TPP.err);gl.depthFunc(gl.LEQUAL);d0(c,now);}};}
window.__TOON=TOON;window.__TPP=TPP;   /* accès pour les tests automatisés */
