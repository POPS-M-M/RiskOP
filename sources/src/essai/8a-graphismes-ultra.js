/* ================= GRAPHISMES « ULTRA » (version test, pilote Alabasta, 06/12/2026) =================
   Une île qui a une texture « sol Ultra » dans son manifeste (art/scripts/ultra_sol_jeu.py : vue de dessus Cycles de sa scène
   Ultra, sans la mer, éclairée par le soleil du jeu) est dessinée en 3D avec cette texture sur ses faces tournées vers le haut
   (sol, toits, terrasses) : grain du sable, ondulations, strates, cailloux, herbe, roseaux, ombres de contact et occlusion de
   Cycles. Les murs gardent l'éclairage cuit par le jeu. Teinte du propriétaire, niveau de ville, niveaux de détail, brouillard :
   mêmes règles que blxDraw3 (73-iles-blender.js), dont ce module reprend la boucle pour les seules îles Ultra.
   Sans texture, sans WebGL suffisant ou interrupteur sur « standard » : rendu d'avant, inchangé. Rien n'est modifié dans la partie. */
const ULT={on:(()=>{try{return localStorage.getItem('rk-ultra')!=='0';}catch(_){return true;}})(),tex:{},prog:null,err:''};
const ULT_VS='attribute vec3 p;attribute vec4 c;uniform vec3 eye,cr,cu,cf,off;uniform vec4 P;varying vec4 vc;varying float vz,gw;varying vec3 lp;'
 +'void main(){vec3 q=p+off,d=q-eye;float x=dot(d,cr),y=dot(d,cu),z=dot(d,cf);gl_Position=vec4(x*P.x,y*P.y,(z*(P.w+P.z)-2.*P.w*P.z)/(P.w-P.z),z);'
 +'vc=vec4(c.rgb,1.);vz=z;lp=p;gw=c.a;}';
/* la teinte du propriétaire est appliquée APRÈS le choix de la couleur (texture ou sommet), avec la formule de BLX_VS */
/* canal alpha de la texture = hauteur du sol du jeu (entre h0 et h1) : la texture ne s'applique qu'aux faces posées sur le sol,
   jamais aux toits, terrasses, ponts ou à l'eau, qui gardent leurs couleurs (et le niveau de ville reste exact) */
const ULT_FS='precision mediump float;varying vec4 vc;varying float vz,gw;varying vec3 lp;uniform vec3 fogc,oc;uniform float fogd,ext,us,os,olo,h0,h1;uniform sampler2D SOL;'
 +'void main(){vec4 t=texture2D(SOL,(lp.xy+ext)/(2.*ext));float gz=mix(h0,h1,t.a),sol=1.-smoothstep(.12,.3,abs(lp.z-gz));'
 +'float k=smoothstep(.35,.75,gw)*sol*us;\n'
 +'#ifdef PENTE\n vec3 nn=normalize(cross(dFdx(lp),dFdy(lp)));k*=smoothstep(.55,.85,abs(nn.z));\n#endif\n'
 +'vec3 col=mix(vc.rgb,t.rgb,k);'
 +'float kk=os*gw;if(kk>0.){float lm=dot(col,vec3(.3,.59,.11));col+=(oc*(lm/olo)-col)*kk;}'
 +'float f=clamp((vz-fogd)/(fogd*1.6),0.,.7);gl_FragColor=vec4(mix(col,fogc,f),1.);}';
function ultProg(){
  const P0=blxProg(),gl=P0.gl;if(ULT.prog&&ULT.prog.gl===gl)return ULT.prog;
  const sh=(ty,src)=>{const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,ULT_VS));const dv=gl.getExtension('OES_standard_derivatives');   /* pente : la texture vue de dessus ne s'étire plus sur les falaises */
  gl.attachShader(p,sh(gl.FRAGMENT_SHADER,(dv?'#extension GL_OES_standard_derivatives : enable\n#define PENTE 1\n':'')+ULT_FS));
  gl.bindAttribLocation(p,P0.lp,'p');gl.bindAttribLocation(p,P0.lc,'c');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const U={};for(const n of ['eye','cr','cu','cf','off','oc','P','os','olo','fogc','fogd','ext','us','SOL','h0','h1'])U[n]=gl.getUniformLocation(p,n);
  ULT.tex={};   /* contexte neuf : les textures de l'ancien n'existent plus */
  return ULT.prog={gl,p,U,lp:P0.lp,lc:P0.lc};}
/* texture d'une île : téléchargée et vérifiée par le gestionnaire des îles Blender (taille + SHA-256), décodée hors du fil principal */
ULT.max=8;
/* libère les textures des îles qui ne sont plus vues de près (les plus anciennes d'abord) */
function ultGC(now){const L=Object.entries(ULT.tex).filter(([,T])=>T.st==='pret').sort((a,b)=>a[1].u-b[1].u);
  let n=L.length;for(const [nm,T] of L){if(n<=ULT.max)break;if(now-T.u<1500)continue;try{W3.gl.deleteTexture(T.t);}catch(_){}delete ULT.tex[nm];n--;}}
function ultTex(name){
  const I=BLX.isl[name],S=I&&I.m&&I.m.ultra&&I.m.ultra.sol;if(!S||!W3.gl)return null;
  const T=ULT.tex[name];if(T)return T.st==='pret'?T:null;
  const E=ULT.tex[name]={st:'en cours'},gl0=W3.gl;
  (async()=>{try{const buf=await blxFetch(name,S.fichier);const bmp=await createImageBitmap(new Blob([buf],{type:'image/webp'}),{premultiplyAlpha:'none'});
      if(W3.gl!==gl0||ULT.tex[name]!==E)return;const gl=W3.gl;ultProg();
      const t=gl.createTexture();gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,t);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bmp);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      const pot=x=>(x&(x-1))===0;
      if(pot(bmp.width)&&pot(bmp.height)){gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);}
      else gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameterf(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
      gl.activeTexture(gl.TEXTURE0);if(bmp.close)bmp.close();
      Object.assign(E,{st:'pret',t0:performance.now(),u:performance.now(),t,ext:S.ext,px:S.px,h:S.h||[0,1],octets:4*bmp.width*bmp.height*4/3});dirty=true;}
    catch(err){E.st='echec';ULT.err=String(err&&err.message||err);console.warn('sol Ultra indisponible',name,ULT.err);}})();
  return null;}
{const d0=blxDraw3;blxDraw3=function(c,list,PK,near,far,fog,fd){
  if(!ULT.on||ULT.fail)return d0(c,list,PK,near,far,fog,fd);
  const ul=[],std=[];
  /* textures chargées à la demande : seulement les îles vues de près (2048 px = 21 Mo de mémoire graphique chacune), au plus ULT.max à la fois */
  const nowU=performance.now();
  for(const t of list){const m=W3.models.get(t.id),k=PK.get(t.id)||0,T=m&&BLX.isl[m.bx]&&k>=R3_LOD.p1*.8?ultTex(m.bx):null;if(T)T.u=nowU;(T?ul:std).push([t,T]);}
  ultGC(nowU);
  let tris=std.length?d0(c,std.map(a=>a[0]),PK,near,far,fog,fd):0;if(!ul.length)return tris;
  try{const P=ultProg(),gl=P.gl,U=P.U,now=blxNow();
    gl.useProgram(P.p);gl.uniform3fv(U.eye,c.eye);gl.uniform3fv(U.cr,c.r);gl.uniform3fv(U.cu,c.u);gl.uniform3fv(U.cf,c.f);gl.uniform4f(U.P,1/c.tx,1/c.ty,near,far);gl.uniform3fv(U.fogc,fog);gl.uniform1f(U.fogd,fd);
    gl.uniform1f(U.us,1);gl.uniform1i(U.SOL,2);
    for(const [t,T] of ul){const m=W3.models.get(t.id),I=BLX.isl[m.bx];m.ys=Math.max(m.ysd||0,blxYs(m.bx,t));const k=PK.get(t.id)||9,L=R3_LOD;
      const want=!L.on?'lod0':k<L.p1?'lod2':k<L.p2?'lod1':'lod0';blxWant3(m.bx,want);
      if(L.on){if(k>=.8*L.p1)blxWant3(m.bx,'lod1');if(k>=.8*L.p2)blxWant3(m.bx,'lod0');}
      const order=want==='lod0'?['lod0','lod1','lod2']:want==='lod1'?['lod1','lod2','lod0']:['lod2','lod1','lod0'];
      let G=null;for(const l of order){const g=I.g3[l];if(g&&g.st==='pret'){G=g;I.u3[l]=now;I.vu3=l;break;}}I.u3[want]=now;
      if(!G)continue;
      const n=G.fin[Math.max(1,Math.min(4,blxLvl(t)||1))],own=t.owner>=0?r3c(COLORS[t.owner]):null;
      if(own){gl.uniform3f(U.oc,own[0],own[1],own[2]);gl.uniform1f(U.olo,Math.max(.15,own[0]*.3+own[1]*.59+own[2]*.11));gl.uniform1f(U.os,t.owner===ME?.30:.15);}else gl.uniform1f(U.os,0);
      const fa=Math.min(1,(nowU-T.t0)/450);if(fa<1)dirty=true;gl.uniform1f(U.us,fa*fa*(3-2*fa));   /* apparition en fondu */
      gl.uniform3f(U.off,t.x,t.y,blxMonte(I));gl.uniform1f(U.ext,T.ext);gl.uniform1f(U.h0,T.h[0]);gl.uniform1f(U.h1,T.h[1]);gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,T.t);gl.activeTexture(gl.TEXTURE0);
      gl.bindBuffer(gl.ARRAY_BUFFER,G.vb);gl.enableVertexAttribArray(P.lp);gl.vertexAttribPointer(P.lp,3,gl.FLOAT,false,28,0);gl.enableVertexAttribArray(P.lc);gl.vertexAttribPointer(P.lc,4,gl.FLOAT,false,28,12);
      if(G.draw==='el'){gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,G.ib);gl.drawElements(gl.TRIANGLES,n,G.type,0);}else gl.drawArrays(gl.TRIANGLES,0,n);
      tris+=n/3;}}
  catch(e){ULT.fail=true;ULT.err=String(e&&e.message||e);console.warn('graphismes Ultra désactivés :',ULT.err);}
  return tris;};}
ULT.set=function(v){ULT.on=!!v;try{localStorage.setItem('rk-ultra',v?'1':'0');}catch(_){}ultBtn();dirty=true;};
function ultBtn(){let b=document.getElementById('ult-btn');
  if(!b){b=document.createElement('button');b.id='ult-btn';b.type='button';b.addEventListener('click',e=>{e.stopPropagation();ULT.set(!ULT.on);});document.body.appendChild(b);
    const st=document.createElement('style');st.textContent='#ult-btn{position:fixed;right:14px;bottom:90px;z-index:9999;font:600 12px system-ui,sans-serif;padding:7px 11px;border-radius:9px;border:1px solid #f2c75c;background:#000c;color:#f2c75c;cursor:pointer}#ult-btn[aria-pressed="false"]{border-color:#8aa;color:#cde}body.rtrun #ult-btn,body.tacrun #ult-btn{bottom:auto;top:118px;right:14px}';document.head.appendChild(st);}
  b.textContent='Graphismes : '+(ULT.on?(ULT.fail?'Ultra (indisponible)':'Ultra'):'standard');b.title='Îles Ultra : sol texturé par Cycles (Blender) sur les îles vues de près. Sans effet sur la partie.';b.setAttribute('aria-pressed',ULT.on?'true':'false');}
ultBtn();
window.__ULT=ULT;
