/* ---------- ports des îles (09/12/2026) ----------
   Chaque île reçoit un port : un ponton de bois qui part de la plage, ses pieux, quelques caisses et tonneaux, une lanterne
   au bout, et, si l'île est tenue, un navire du camp amarré le long du ponton (le navire générique du jeu, aux couleurs du
   camp : aucun navire identifiable). Le ponton est placé sur la côte la plus basse près de l'accostage déjà prévu (m.pa),
   et l'accostage des débarquements est recalé dessus : les troupes descendent au port.
   Visible seulement de près (zoom ≥ 5, fondu jusqu'à 7), île à l'écran ; géométrie mise en cache par île.
   Rien ne change dans les règles. localStorage rk-port=0 coupe l'effet. */
const PORT={sans:new Set(['Île de Dawn']),on:(()=>{try{return localStorage.getItem('rk-port')!=='0';}catch(_){return true;}})(),k0:5,k1:7,cache:new Map(),st:{bat:0,vus:0}};
function portHs(t,m){const I=m.bx&&typeof BLX!=='undefined'?BLX.isl[m.bx]:null;
  if(I&&I.Hs)return {f:(x,y)=>I.Hs(x,y),bl:1};return {f:(x,y)=>m.H(x,y),bl:0};}
/* angle du port : autour de l'accostage prévu, la côte la plus basse (plage) et la moins encombrée */
function portAngle(t,m,H){
  const a0=m.pa0!==undefined?m.pa0:(m.pa!==undefined?m.pa:Math.PI/2);let best=a0,bs=1e9;
  for(let i=-6;i<=6;i++){const a=a0+i*.15,rc=m.rc?m.rc(a):t.rad,c=Math.cos(a),s=Math.sin(a);
    const h1=Math.max(0,H(c*rc*.8,s*rc*.8)),h2=Math.max(0,H(c*rc*.9,s*rc*.9)),hw=H(c*rc*1.15,s*rc*1.15);
    const sc=h1*1.0+h2*1.6+(hw>.05?4:0)+Math.abs(i)*.06;if(sc<bs){bs=sc;best=a;}}
  return best;}
function portBuild(t,m){
  const Hz=portHs(t,m),H=Hz.f,a=portAngle(t,m,H),c=Math.cos(a),s=Math.sin(a),px=-s,py=c,rc=m.rc?m.rc(a):t.rad;
  const kS=t.rad/15,sc=.95*kS,ss=.55*sc,dB=rc*1.05+1.5*kS,r0=rc*.84,r1=rc+Math.max(dB-rc,10.6*ss),w=.62*sc,zd=.62*sc,G=r3Geo();
  const wood=r3c('#8a6238'),wood2=r3c('#74502c'),dark=r3c('#4a3220'),post=r3c('#3d2a1a'),rope=r3c('#c9b48a');
  const P=(r,l,z)=>[t.x+c*r+px*l,t.y+s*r+py*l,z];
  const hB=Math.max(0,H(c*r0,s*r0))+.04,rR=r0+(r1-r0)*.28;
  /* tablier : planches transversales, montée depuis la plage puis à plat au-dessus de l'eau */
  const n=Math.max(8,Math.round((r1-r0)/(.42*sc)));
  for(let i=0;i<n;i++){const ra=r0+(r1-r0)*i/n,rb=r0+(r1-r0)*(i+.86)/n,z=r=>{const g=Math.max(0,H(c*r,s*r))+.04;return r<rR?Math.max(g,hB+(zd-hB)*Math.min(1,(r-r0)/(rR-r0))):Math.max(g,zd);};
    G.quad(P(ra,-w,z(ra)),P(rb,-w,z(rb)),P(rb,w,z(rb)),P(ra,w,z(ra)),i%3?wood:wood2,[0,0,1]);}
  /* longerons sur les côtés et pieux tous les ~1,3 */
  for(const l of [-w,w]){G.quad(P(rR,l,zd),P(r1,l,zd),P(r1,l,zd-.16*sc),P(rR,l,zd-.16*sc),dark);}
  for(let r=rR;r<=r1+.01;r+=1.3*sc)for(const l of [-w*.92,w*.92]){const p=P(r,l,0);G.box(p[0]-.09*sc,p[1]-.09*sc,-.6,.18*sc,.18*sc,zd+.6+.22*sc,post);}
  /* bout du ponton : plate-forme plus large, bittes d'amarrage, lanterne */
  {const rE=r1-1.3*sc;for(let i=0;i<4;i++){const ra=rE+i*.33*sc,rb=ra+.29*sc;G.quad(P(ra,-w*2,zd+.01),P(rb,-w*2,zd+.01),P(rb,w*2,zd+.01),P(ra,w*2,zd+.01),i%2?wood:wood2,[0,0,1]);}
   for(const l of [-w*1.8,w*1.8]){const p=P(r1-.2*sc,l,zd);G.cyl(p[0],p[1],zd,.11*sc,.3*sc,post,8);}
   const q=P(r1-.15*sc,0,zd);G.box(q[0]-.06*sc,q[1]-.06*sc,zd,.12*sc,.12*sc,1.5*sc,post);G.ico(q[0],q[1],zd+1.62*sc,.17*sc,1,r3c('#ffd77a'),null,0);}
  /* caisses et tonneaux (hachage fixe par île) */
  let h=(t.id*2654435761)>>>0;const rnd=()=>((h=(h*1664525+1013904223)>>>0)/4294967296);
  for(let i=0;i<5;i++){const r=rR+(r1-rR)*(.15+rnd()*.6),l=(rnd()<.5?-1:1)*w*.55,p=P(r,l,zd);
    if(rnd()<.55){const b=(.28+rnd()*.12)*sc;G.box(p[0]-b/2,p[1]-b/2,zd,b,b,b,r3c(rnd()<.5?'#9c7442':'#86633a'),r3c('#b48a55'));}
    else G.cyl(p[0],p[1],zd,.16*sc,.38*sc,r3c('#6b4a2a'),8,r3c('#7d5a34'));}
  /* navire amarré le long du ponton (île tenue), si l'eau est assez libre */
  let ship=null;if(t.owner>=0){const rS=r1-4.2*ss,side=(t.id%2?1:-1),lS=side*(w+1.4*ss),q=P(rS,lS,0);
    const free=[-3.9,-1.5,1,4.5].every(u=>{const x=c*(rS-u*ss)+px*lS,y=s*(rS-u*ss)+py*lS;return H(x,y)<.02;});
    if(free){const col=r3c(COLORS[t.owner]||'#c9b48a'),fac=typeof pxCrewId==='function'?pxCrewId(t.owner):'pirate';
      b3Ship(G,q[0],q[1],a+Math.PI,col,fac,ss,0);ship=1;
      /* amarres */for(const u of [-2.6,2.8]){const A=P(rS-u*ss,side*(w+.3*ss),1.0*ss),B=P(rS-u*ss,side*w,zd+.25*sc);G.quad(A,B,[B[0],B[1],B[2]+.04],[A[0],A[1],A[2]+.04],rope);}}}
  m.pa0=m.pa0!==undefined?m.pa0:m.pa;m.pa=a;m.portX=r1-dB;   /* les débarquements accostent au bout du ponton */
  return {arr:w3Shade(G),a,ship,bl:Hz.bl};
}
function portB3Ship(){return typeof b3Ship==='function'&&typeof r3Geo==='function';}
function portsDraw(c){
  if(!PORT.on||typeof W3==='undefined'||!W3.act||!portB3Ship())return;const k=V.k||1;if(k<PORT.k0)return;
  const al=Math.min(1,(k-PORT.k0)/(PORT.k1-PORT.k0));let vus=0;
  for(const t of terrs){if(PORT.sans.has(t.name))continue;const m=W3.models.get(t.id);if(!m||!m.rc)continue;
    const p=w3Proj(t.x,t.y,0,c);if(!p||p.sx<-t.rad*p.k*1.6||p.sx>canvas.width+t.rad*p.k*1.6||p.sy<-t.rad*p.k*1.6||p.sy>canvas.height+t.rad*p.k*1.6)continue;
    const bl=m.bx&&typeof BLX!=='undefined'&&BLX.isl[m.bx]&&BLX.isl[m.bx].Hs?1:0,key=t.owner+'|'+m.key+'|'+m.no+'|'+bl;
    let e=PORT.cache.get(t.id);if(!e||e.key!==key){try{e=portBuild(t,m);e.key=key;PORT.cache.set(t.id,e);PORT.st.bat++;}catch(err){console.warn('port :',err);PORT.cache.set(t.id,{key,arr:new Float32Array(0)});continue;}}
    if(!e.arr.length)continue;vus++;
    if(al<.995){const A=e.arr.slice();for(let v=0;v<A.length;v+=7){A[v+3]*=al;A[v+4]*=al;A[v+5]*=al;A[v+6]=al;}w3DrawArr(c,A,true);}else w3DrawArr(c,e.arr,false);}
  PORT.st.vus=vus;}
/* accostage : si la traversée arrive par le port, le navire s'arrête au bout du ponton (plus loin que la plage) */
{const g0=pxGeom;pxGeom=function(f,t){const g=g0(f,t);try{const mt=PORT.on&&W3.models.get(t.id);if(mt&&mt.portX>0&&(-g.ix)*Math.cos(mt.pa)+(-g.iy)*Math.sin(mt.pa)>.99999){const x=mt.portX,ox=-g.ix,oy=-g.iy;g.dB+=x;g.ds+=x;g.P1=[g.P1[0]+ox*x,g.P1[1]+oy*x];}}catch(_){}return g;};}
{const ld0=pxLandings;pxLandings=function(c,now){try{portsDraw(c);}catch(e){console.warn('ports désactivés :',e);PORT.on=false;}return ld0(c,now);};}
PORT.build=portBuild;window.__PORT=PORT;
