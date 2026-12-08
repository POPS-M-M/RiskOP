/* RISK OP — carte vivante (version test, 08/12/2026) : mouvement d'ambiance sur la carte 3D, sans effet sur le jeu.
   - mer : houle, risées de vent, reflets (shader de la mer, 61-monde3d.js) ;
   - ombres de nuages qui glissent sur la mer et sur les îles (shaders des îles, 61 et 73) ;
   - mouettes (oiseaux génériques) qui tournent au-dessus des îles proches de la caméra (ici).
   Tout suit W3.T, figé quand le système demande moins de mouvement (prefers-reduced-motion). Ni règle, ni sauvegarde, ni
   donnée de partie touchées ; rien n'est cliquable. Le build public n'inclut pas ce fichier. */
const VIV={on:true,oiseaux:0,iles:0};
try{if(localStorage.getItem('rk-viv')==='0')VIV.on=false;}catch(_){}
/* graine stable par île : chaque île garde son vol */
const vivH=(n)=>{const s=Math.sin(n*12.9898+78.233)*43758.5453;return s-Math.floor(s);};
function vivMouettes(c){
  if(!VIV.on||!W3.gl||(typeof B3!=='undefined'&&B3.run))return;
  const T=W3.T||0,cand=[];
  for(const t of terrs){const m=W3.models.get(t.id);if(!m)continue;const p=w3Proj(t.x,t.y,(m.top||8)+8,c);if(!p)continue;
    if(p.sx<-200||p.sx>canvas.width+200||p.sy<-200||p.sy>canvas.height+200)continue;
    if(p.k*4.6<3)continue;   /* envergure de moins de 3 pixels : invisible, pas dessinée */
    cand.push([Math.hypot(p.sx-canvas.width/2,p.sy-canvas.height/2),t,m]);}
  cand.sort((a,b)=>a[0]-b[0]);const L=cand.slice(0,10);if(!L.length){VIV.oiseaux=0;VIV.iles=0;return;}
  const n=L.length*4,A=new Float32Array(n*6*7);let o=0;
  const put=(x,y,z,r,g,b)=>{A[o++]=x;A[o++]=y;A[o++]=z;A[o++]=r;A[o++]=g;A[o++]=b;A[o++]=1;};
  for(const [,t,m] of L){const s0=vivH(t.id+1),R=t.rad*(.55+.35*s0),zb=(m.top||8)*.8+7+5*s0,sens=s0<.5?1:-1;
    for(let i=0;i<4;i++){const s=vivH(t.id*7+i+3),ph=s*6.2832,w=sens*(.16+.08*s),a=ph+T*w,rr=R*(.75+.35*s);
      const x=t.x+Math.cos(a)*rr,y=t.y+Math.sin(a)*rr*.85,z=zb+2.5*s+Math.sin(T*.7+ph)*1.2;
      /* direction du vol (tangente) et battement d'ailes ; plané une partie du temps */
      const hx=-Math.sin(a)*sens,hy=Math.cos(a)*sens*.85,hl=Math.hypot(hx,hy)||1,fx=hx/hl,fy=hy/hl,lx=-fy,ly=fx;
      const bat=Math.sin(T*9+ph*5)*(Math.sin(T*.9+ph)>.2?1:.15),span=1.8,up=bat*.9;
      const nx=x+fx*.8,ny=y+fy*.8,qx=x-fx*.6,qy=y-fy*.6;
      for(const sd of [-1,1]){const tx=x+lx*sd*span-fx*.6,ty=y+ly*sd*span-fy*.6,tz=z+up;
        put(nx,ny,z,.96,.97,.98);put(qx,qy,z,.86,.88,.9);put(tx,ty,tz,.32,.34,.38);}}}
  w3DrawArr(c,A.subarray(0,o),false);VIV.oiseaux=n;VIV.iles=L.length;}
{const w3Draw_viv=w3Draw;w3Draw=function(c,now){w3Draw_viv(c,now);try{vivMouettes(c);}catch(err){console.warn('mouettes',err);VIV.on=false;}};}
window.__VIV=VIV;   /* accès pour les tests automatisés */
/* bouton « Animations » (08/12/2026) : la carte bouge sur tous les PC (le réglage d'animations de Windows est ignoré, voir tools/build.js, point 29) ;
   le joueur peut la figer ici. Figée : la mer, la houle, les nuages et les mouettes s'arrêtent tout de suite ; le reste au lancement suivant. */
W3.fige=(()=>{try{return localStorage.getItem('rk-mvt')==='0';}catch(_){return false;}})();
function mvtBtn(){let b=document.getElementById('mvt-btn');
  if(!b){b=document.createElement('button');b.id='mvt-btn';b.type='button';
    b.addEventListener('click',e=>{e.stopPropagation();W3.fige=!W3.fige;try{localStorage.setItem('rk-mvt',W3.fige?'0':'1');}catch(_){}mvtBtn();if(typeof dirty!=='undefined')dirty=true;});
    document.body.appendChild(b);
    const st=document.createElement('style');st.textContent='#mvt-btn{position:fixed;right:14px;bottom:126px;z-index:9999;font:600 12px system-ui,sans-serif;padding:7px 11px;border-radius:9px;border:1px solid #f2c75c;background:#000c;color:#f2c75c;cursor:pointer}#mvt-btn[aria-pressed="false"]{border-color:#8aa;color:#cde}body.rtrun #mvt-btn,body.tacrun #mvt-btn{bottom:auto;top:154px;right:14px}';document.head.appendChild(st);}
  b.textContent='Animations : '+(W3.fige?'figées':'oui');b.title='Mer, nuages, mouettes et navires animés. Pour moins de mouvement, choisir « figées ». Sans effet sur la partie.';b.setAttribute('aria-pressed',W3.fige?'false':'true');}
mvtBtn();
