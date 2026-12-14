/* ---------- arènes de combat à l'échelle des personnages (09/12/2026) ----------
   Demande de l'utilisateur : un environnement à part pour les combats, dans la DA des planches de personnages, qui corresponde à l'île du
   combat, à la taille des personnages, avec une caméra qui suit bien sans gêner.
   Avant : la bataille se jouait sur le modèle de l'île à l'échelle de la CARTE (maisons et arbres plus petits que les soldats agrandis).
   Ici, pendant un combat en temps réel (81-tactique-rt.js, y compris les combats rejoués de 8f) :
   - l'île du combat n'est plus dessinée ; à sa place, un sol peint de l'ambiance de l'île (12 ambiances, art/scripts/arene_kit.py),
     qui suit le relief de la zone de combat (les soldats restent posés dessus) et laisse voir la mer là où l'île s'arrête ;
   - des décors rendus dans Blender au style des planches (maisons, arbres, rochers, caisses…) sont posés exactement sur les cases que le
     combat traite déjà comme bloquées (grands décors) ou couvertes (petits décors) : ce qu'on voit est ce qui gêne ; rien ne change dans
     les règles ni dans la carte du combat ; tout autour de la zone, un pourtour de décors (bas du côté de la caméra) ;
   - les décors qui passent devant des troupes deviennent transparents ; la caméra reste bornée à la zone et suit les combats plus tôt.
   localStorage rk-arene=0 : ancien rendu (l'île à l'échelle de la carte). Choix des ambiances et tailles : [I]. */
const ARE={on:(()=>{try{return localStorage.getItem('rk-arene')!=='0';}catch(_){return true;}})(),cur:null,prog:null,tex:{},st:{props:0,ms:0},
  fadeK:.35,marge:11,pas:.5};
/* île → ambiance (le reste : selon le type de terrain de l'île) [I] */
const ARE_ILE={'Île de Dawn':'village','Syrup':'village','Cocoyasi':'village','Shells Town':'village','Baratie':'village','Baterilla':'village','Archipel des Gecko':'village','Archipel des Konomi':'village',
  'Cap des Jumeaux':'village','Long Ring Long Land':'village','Île de Winner':'village','Karai Bari':'village','Royaume de Sorbet':'village',
  'Little Garden':'jungle','Jaya':'jungle','Amazon Lily':'jungle','Archipel des Boin':'jungle','Rusukaina':'jungle','Laugh Tale':'jungle','Lodestar':'jungle',
  'Alabasta':'desert','Île de Sphinx':'desert','Île de Drum':'neige','Punk Hazard':'volcan',
  'Dressrosa':'ville','Royaume de Germa':'ville','Loguetown':'ville','Tequila Wolf':'ville','Whisky Peak':'ville','Water 7':'ville','Lulusia':'ville','Royaume de Kamabakka':'ville','Mary Geoise':'ville',
  'Flevance':'ville','Egghead':'ville','Île de Karakuri':'ville','Île des Hommes-Poissons':'ville','Archipel des Sabaody':'foret',
  'Marineford':'forteresse','Nouveau Marineford':'forteresse','Enies Lobby':'forteresse','Impel Down':'forteresse',
  'Whole Cake Island':'bonbon','Skypiea':'ciel','Weatheria':'ciel','Zou':'foret','Elbaph':'foret','Ohara':'foret','Green Bit':'foret','God Valley':'foret',
  'Île de Kuraigana':'marais','Thriller Bark':'marais','La Ruche':'marais','Pays des Wa':'japon','Wano':'japon','Onigashima':'japon'};
function areTheme(t){const n=ARE_ILE[t.name];if(n&&ARE_DATA[n])return n;const ty={plaine:'village',foret:'jungle',montagne:'volcan'}[t.type]||'village';return ARE_DATA[ty]?ty:Object.keys(ARE_DATA)[0];}
const ARE_BATI=/maison|hutte|chalet|tour|mur|labo|gateau|cabane/;
/* planches de décors : enregistrées comme des planches de personnages (même affichage, même tri en profondeur) */
function areAsset(th){const k='arene_'+th;if(TRP_DATA[k])return k;const D=ARE_DATA[th];if(!D)return null;
  const img={},anim={};for(const [n,p] of Object.entries(D.props)){img[n]={a:p.a,c:p.c};anim[n]={i:[n]};}
  const first=Object.keys(D.props)[0];anim.garde={i:[first]};
  TRP_DATA[k]={atlas:D.atlas,conv:{hauteur_ref_px:D.ref,hauteur_ref_u:TRP_H},img,anim,ombre:first};return k;}

/* ---------- construction d'une arène pour un combat ---------- */
function areBuild(R){
  const M=R.M,t=M.t,G=M.G,th=areTheme(t),D=ARE_DATA[th],asset=areAsset(th),S=M.S,mg=ARE.marge/S;
  let h=((t.id+1)*2654435761^((R.seed||7)*40503))>>>0;const rnd=()=>((h=(h*1664525+1013904223)>>>0)/4294967296);
  const Hs=(x,y)=>G.Hs(x-t.x,y-t.y);
  /* sol : grille régulière dans le repère du combat (cases i, j), zone + marge */
  const st=ARE.pas/S,i0=-.5-mg,i1=M.W-.5+mg,j0=-.5-mg,j1=M.H-.5+mg,ni=Math.ceil((i1-i0)/st)+1,nj=Math.ceil((j1-j0)/st)+1;
  const P=new Float32Array(ni*nj*3),Hr=new Float32Array(ni*nj);
  for(let a=0;a<ni;a++)for(let b=0;b<nj;b++){const fi=i0+a*st,fj=j0+b*st,[x,y]=M.xy(fi,fj),hh=Hs(x,y),k=a*nj+b;Hr[k]=hh;
    const z=hh-.3*Math.min(1,Math.max(0,(.07-hh)/.07));P[k*3]=x;P[k*3+1]=y;P[k*3+2]=Math.max(-.6,z);}
  const V=[];const nrm=(a,b)=>{const k=(x,y)=>Math.min(ni-1,Math.max(0,x))*nj+Math.min(nj-1,Math.max(0,y));const A=k(a+1,b),B=k(a-1,b),C=k(a,b+1),E=k(a,b-1);
    const ux=[P[A*3]-P[B*3],P[A*3+1]-P[B*3+1],P[A*3+2]-P[B*3+2]],uy=[P[C*3]-P[E*3],P[C*3+1]-P[E*3+1],P[C*3+2]-P[E*3+2]];
    let n=[ux[1]*uy[2]-ux[2]*uy[1],ux[2]*uy[0]-ux[0]*uy[2],ux[0]*uy[1]-ux[1]*uy[0]];if(n[2]<0)n=n.map(v=>-v);const l=Math.hypot(...n)||1;return n.map(v=>v/l);};
  const vert=(a,b)=>{const k=a*nj+b,n=nrm(a,b),hh=Hr[k],sab=Math.min(1,Math.max(0,(.42-hh)/.3));V.push(P[k*3],P[k*3+1],P[k*3+2],n[0],n[1],n[2],1,sab);};
  for(let a=0;a<ni-1;a++)for(let b=0;b<nj-1;b++){const k=[a*nj+b,(a+1)*nj+b,(a+1)*nj+b+1,a*nj+b+1];if(k.every(q=>Hr[q]<-.05))continue;
    vert(a,b);vert(a+1,b);vert(a+1,b+1);vert(a,b);vert(a+1,b+1);vert(a,b+1);}
  /* décors */
  const props=[],used=new Set(),T=M.T,names=Object.keys(D.props),cls=c=>names.filter(n=>D.props[n].classe===c);
  const grands=cls('grand'),bati=grands.filter(n=>ARE_BATI.test(n)),nature=grands.filter(n=>!ARE_BATI.test(n)),petits=cls('petit');
  const pick=L=>L[Math.floor(rnd()*L.length)%L.length];
  const add=(n,x,y,fl)=>{if(!n)return;const p=D.props[n],z=Math.max(0,Hs(x,y));props.push({n,x,y,z,hs:p.upp/(TRP_H/D.ref),h:p.h,w:p.w,fl:!!fl&&!ARE_BATI.test(n),al:1,big:p.classe==='grand'});};
  const land=c=>c&&c.k==='bloque'&&c.z>.06;
  for(let i=0;i<M.W-1;i++)for(let j=0;j<M.H-1;j++){const q=[T[i][j],T[i+1][j],T[i][j+1],T[i+1][j+1]];if(!q.every(land)||q.some(c=>used.has(c)))continue;
    if(bati.length&&rnd()<.75){q.forEach(c=>{used.add(c);c.grand=1;});const x=(q[0].x+q[3].x)/2,y=(q[0].y+q[3].y)/2;add(pick(bati),x,y);}}
  for(const r of T)for(const c of r){if(used.has(c))continue;
    if(land(c)){used.add(c);   /* grands décors espacés : pas deux voisins, une case bloquée sur deux environ (le reste : sol et petits décors) */
      let voisin=false;for(let di=-1;di<=1;di++)for(let dj=-1;dj<=1;dj++){const o=T[c.i+di]&&T[c.i+di][c.j+dj];if(o&&o!==c&&o.grand)voisin=true;}
      if(!voisin&&rnd()<.55){c.grand=1;add(pick(nature.length?nature:grands),c.x+(rnd()-.5)*.3,c.y+(rnd()-.5)*.3,rnd()<.5);}
      else if(petits.length&&rnd()<.35)add(pick(petits),c.x+(rnd()-.5)*.6,c.y+(rnd()-.5)*.6,rnd()<.5);}
    else if(c.k==='couvert'&&petits.length&&rnd()<.6){   /* un petit décor, poussé vers ce qui couvre la case (case voisine bloquée ou eau) : il reste au bord, les troupes passent à côté */
      let bx=0,by=0,nb=0;for(const [di,dj] of [[1,0],[-1,0],[0,1],[0,-1]]){const o=T[c.i+di]&&T[c.i+di][c.j+dj];if(o&&(o.k==='bloque'||o.k==='eau')){bx+=o.x-c.x;by+=o.y-c.y;nb++;}}
      const l=Math.hypot(bx,by);if(l>.01){bx=bx/l*.42*S;by=by/l*.42*S;}else{bx=(rnd()-.5)*.5;by=(rnd()-.5)*.5;}
      add(pick(petits),c.x+bx,c.y+by,rnd()<.5);}}
  /* pourtour : décors hors de la zone ; du côté de la caméra de départ, seulement des petits (ils ne cachent pas la bataille) */
  const C=R.camP,cd=[Math.sin(C.yaw),-Math.cos(C.yaw)];   /* vers la caméra, au sol */
  const fc=M.xy((M.W-1)/2,(M.H-1)/2);
  for(let a=i0;a<=i1;a+=1.4/S)for(let b=j0;b<=j1;b+=1.4/S){const fi=a+(rnd()-.5)*.9/S,fj=b+(rnd()-.5)*.9/S;
    const out=Math.max(-.5-fi,fi-(M.W-.5),-.5-fj,fj-(M.H-.5));if(out<.35)continue;const [x,y]=M.xy(fi,fj);if(Hs(x,y)<.15)continue;
    const dx=x-fc[0],dy=y-fc[1],dl=Math.hypot(dx,dy)||1,face=(dx*(-cd[0])+dy*(-cd[1]))/dl;   /* > 0 : derrière la zone vue depuis la caméra */
    if(face<-.25){if(rnd()<.45)add(pick(petits.length?petits:nature),x,y,rnd()<.5);continue;}
    if(rnd()<.18)continue;add(rnd()<(/village|ville|forteresse|japon|bonbon|ciel/.test(th)?.4:.15)&&bati.length?pick(bati):pick(nature.length?nature:grands),x,y,rnd()<.5);}
  return {R,th,D,asset,v:new Float32Array(V),props,buf:null,n:V.length/8,t};
}

/* ---------- sol : programme WebGL dédié (texture peinte tuilée, deux tons de lumière, brouillard du combat) ---------- */
const ARE_VS='attribute vec3 p;attribute vec3 n;attribute vec2 w;uniform vec3 eye,cr,cu,cf;uniform vec4 P;varying vec3 vp;varying vec3 vn;varying vec2 vw;varying float vz;'
 +'void main(){vec3 d=p-eye;float x=dot(d,cr),y=dot(d,cu),z=dot(d,cf);float nd=(z*(P.w+P.z)-2.*P.w*P.z)/(P.w-P.z)/z;gl_Position=vec4(x*P.x,y*P.y,nd*z,z);vp=p;vn=n;vw=w;vz=z;}';
const ARE_FS='precision mediump float;varying vec3 vp;varying vec3 vn;varying vec2 vw;varying float vz;uniform sampler2D A,B;uniform vec3 sab,fogc,sun;uniform float fogd;'
 +'float hs(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}'
 +'float vn2(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}'
 +'void main(){vec2 uv=vp.xy/6.;vec3 a=texture2D(A,uv).rgb,b=texture2D(B,uv*.83+.37).rgb;'
 +'float nz=vn2(vp.xy*.16)*.65+vn2(vp.xy*.5)*.35;float wb=smoothstep(.58,.64,nz)*vw.x;vec3 c=mix(a,b,wb);'
 /* détail (14 déc.) : la même peinture 3,3× plus fine, réduite à son écart à la teinte moyenne (dernier niveau de mip), pour que le sol ne paraisse plus flou de près */
 +'vec3 dt=texture2D(A,uv*3.3+.21).rgb-texture2D(A,vec2(.5),12.).rgb;c+=dt*.35*(1.-smoothstep(.05,.6,vw.y));c=mix(c,sab,smoothstep(.05,.6,vw.y));'
 +'float l=dot(normalize(vn),sun);c*=mix(.88,1.,smoothstep(.12,.3,l));c=mix(c,c*vec3(.93,.9,1.),1.-smoothstep(.12,.3,l));'
 +'float f=clamp((vz-fogd)/(fogd*1.6),0.,.7);gl_FragColor=vec4(mix(c,fogc,f),1.);}';
function areProg(){if(ARE.prog)return ARE.prog;const gl=W3.gl;const sh=(ty,s)=>{const o=gl.createShader(ty);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;};
  const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,ARE_VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,ARE_FS));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));return ARE.prog=p;}
function areTex(key,src){const E=ARE.tex[key];if(E)return E.t;const gl=W3.gl,o=ARE.tex[key]={t:null};const im=new Image();
  im.onload=()=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.generateMipmap(gl.TEXTURE_2D);o.t=t;dirty=true;};
  im.src=src;return null;}
function areSol(c,A){
  const gl=W3.gl,ta=areTex(A.th+'_a',A.D.sa),tb=areTex(A.th+'_b',A.D.sb);if(!ta||!tb)return false;const pr=areProg();
  if(!A.buf){A.buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,A.buf);gl.bufferData(gl.ARRAY_BUFFER,A.v,gl.STATIC_DRAW);}
  gl.useProgram(pr);const u=n=>gl.getUniformLocation(pr,n);
  gl.uniform3fv(u('eye'),c.eye);gl.uniform3fv(u('cr'),c.r);gl.uniform3fv(u('cu'),c.u);gl.uniform3fv(u('cf'),c.f);gl.uniform4f(u('P'),1/c.tx,1/c.ty,c.near||20,c.far||Math.max(6000,c.D*6));
  gl.uniform3f(u('fogc'),.62,.86,.92);gl.uniform1f(u('fogd'),c.fogD||c.D*1.8);gl.uniform3fv(u('sab'),A.D.sable);gl.uniform3fv(u('sun'),R3_SUN);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,ta);gl.uniform1i(u('A'),0);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,tb);gl.uniform1i(u('B'),1);gl.activeTexture(gl.TEXTURE0);
  gl.bindBuffer(gl.ARRAY_BUFFER,A.buf);const L=[['p',3,0],['n',3,12],['w',2,24]];const locs=[];
  for(const [n,k,o] of L){const l=gl.getAttribLocation(pr,n);if(l<0)continue;locs.push(l);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,k,gl.FLOAT,false,32,o);}
  gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.disable(gl.BLEND);gl.drawArrays(gl.TRIANGLES,0,A.n);for(const l of locs)gl.disableVertexAttribArray(l);return true;}

/* ---------- branchements ---------- */
const areActive=()=>ARE.on&&typeof RT!=='undefined'&&RT.run&&RT.run.M&&typeof ARE_DATA!=='undefined'&&W3.gl&&!W3.fail;
function areCur(){const R=RT.run;if(!areActive()){if(ARE.cur)areFin();return null;}
  if(!ARE.cur||ARE.cur.R!==R){if(ARE.cur)areFin();try{ARE.cur=areBuild(R);areHide(ARE.cur);}catch(e){console.warn('arène :',e);ARE.on=false;return null;}}
  return ARE.cur;}
/* l'île du combat ne dessine plus ses drapeaux et liserés à l'échelle de la carte ; rendu à la fin */
function areHide(A){const m=W3.models.get(A.t.id);if(m){A.sav={m,no:m.no,nt:m.nt,alt:m.alt};m.no=0;m.nt=0;m.alt=null;}}
function areFin(){const A=ARE.cur;ARE.cur=null;if(!A)return;if(A.sav&&W3.models.get(A.t.id)===A.sav.m){const m=A.sav.m;m.no=A.sav.no;m.nt=A.sav.nt;m.alt=A.sav.alt;}
  try{if(A.buf)W3.gl.deleteBuffer(A.buf);}catch(_){}dirty=true;}
/* la mer reste (78-eau.js) ; le sol de l'arène est dessiné juste après, avant les autres îles */
{const e0=typeof eauDraw==='function'?eauDraw:null;if(e0)eauDraw=function(c,near,far,fog,fd){const r=e0(c,near,far,fog,fd);const A=areCur();if(A){try{areSol(c,A);}catch(e){console.warn('arène (sol) :',e);ARE.on=false;}}return r;};}
{const d0=blxDraw3;blxDraw3=function(c,list,PK,near,far,fog,fd){const A=areCur();if(A)list=list.filter(t=>t!==A.t);if(!list.length)return 0;return d0(c,list,PK,near,far,fog,fd);};}
{const pd0=typeof portsDraw==='function'?portsDraw:null;if(pd0)portsDraw=function(c){if(areCur())return;return pd0(c);};}
/* décors : poussés avec les figurines ; ceux qui cachent des troupes s'effacent */
function areProps(c){const A=areCur();if(!A)return;const t0=performance.now(),R=A.R,cv=W3.cv;
  const grp=[];for(const g of R.G){if(!rtAlive(g))continue;const p=w3Proj(g.cx,g.cy,R.M.z(g.cx,g.cy)+.4,c);if(p)grp.push(p);}
  let n=0;for(const q of A.props){const p=w3Proj(q.x,q.y,q.z,c);if(!p||p.sx<-400||p.sx>cv.width+400||p.sy<-100||p.sy>cv.height+800)continue;
    let want=1;const Dc=R.camP?R.camP.D:20,pres=Math.min(1,Math.max(0,(p.z-Dc*.55)/(Dc*.3)));if(pres<1&&q.big)want=Math.max(.0,pres);   /* trop près de la caméra : s'efface */
    if(want>ARE.fadeK&&q.big){const mg=1.3*p.k,hw=q.w*.5*p.k+mg,ht=q.h*p.k*Math.max(.3,c.u[2])+mg;for(const g of grp)if(g.z>p.z+.3&&Math.abs(g.sx-p.sx)<hw&&g.sy<p.sy+mg*.5&&g.sy>p.sy-ht)   /* marge : la taille d'un groupe autour de son centre */{want=ARE.fadeK;break;}}
    q.al+=(want-q.al)*.18;n++;
    if(q.al<.03)continue;trpPush({asset:A.asset,x:q.x,y:q.y,z:q.z,anim:q.n,t:0,flip:q.fl,al:q.al,hs:q.hs,dec:true,ow:Math.min(1.3,q.w*.36)});}
  ARE.st.props=n;ARE.st.ms=Math.round((performance.now()-t0)*10)/10;}
{const pf0=pxFlush;pxFlush=function(c,now,opt){try{areProps(c);}catch(e){console.warn('arène (décors) :',e);ARE.on=false;}return pf0(c,now,opt);};}
/* caméra : bornée à la zone de combat, suivi automatique plus tôt (3 s sans toucher la vue au lieu de 6) */
(function areCam(now){requestAnimationFrame(areCam);const R=typeof RT!=='undefined'?RT.run:null;if(!R||!R.camP||!ARE.on)return;const C=R.camP,M=R.M;
  const [a,b]=M.ij(C.tx,C.ty),ca=Math.max(-1,Math.min(M.W,a)),cb=Math.max(-1,Math.min(M.H,b));if(ca!==a||cb!==b){const [x,y]=M.xy(ca,cb);C.tx=x;C.ty=y;}
  C.tD=Math.max(7.5,Math.min(30,C.tD));
  if(RT.camAuto&&!R.end&&R.camUser&&now-R.camUser>3000&&now-R.camUser<6000)R.camUser=now-6001;})(0);
/* le décor de près de 82-aaa.js (cailloux, touffes, rochers gris des couverts) n'est plus posé dans une arène : les décors de l'arène le remplacent */
{const dd0=rtDecorDraw;rtDecorDraw=function(R){if(areCur())return;return dd0(R);};}
ARE.theme=areTheme;window.__ARE=ARE;
