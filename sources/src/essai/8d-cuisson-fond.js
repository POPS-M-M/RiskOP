/* ================= CUISSON DES ÎLES 3D HORS DU FIL PRINCIPAL (version test, 09/12/2026) =================
   Mesure (09/12, banc Playwright, 53 îles) : la première île Blender n'apparaissait qu'après ~35 s et la dernière après ~49 s ;
   le zoom sur Alabasta attendait ~32 s son niveau fin. Cause : lecture du glTF, éclairage de chaque sommet (ombre portée +
   occlusion : ~40 lectures de hauteur par sommet) et normales du trait d'encre étaient faits sur le fil principal, en tranches
   de 6 ms intercalées avec le dessin des images ; une île fine (130 000 sommets) demandait des centaines de tranches.
   Ici : le même travail (mêmes fonctions, recopiées dans le travailleur : blxGlb, blxMesh, w3Lit, toonLit, toonHull) est fait
   par 1 à 3 « Web Workers » en parallèle, sans bloquer l'affichage ; le fil principal ne fait plus que l'envoi à la carte
   graphique. Résultat identique (mêmes formules). En cas d'indisponibilité ou d'erreur, retour automatique à l'ancienne cuisson. */
const CF={on:true,fail:false,err:'',pool:[],id:0,att:new Map(),rr:0,n:0,faits:0};
function cfSource(){
  const fns=Object.entries({blxGlb:BLX_ORIG.blxGlb,blxMesh:BLX_ORIG.blxMesh,w3Lit:BLX_ORIG.w3Lit,toonLit,toonHull}).map(([n,f])=>'const '+n+'=('+f.toString()+');').join('\n');
  return 'const R3_SUN='+JSON.stringify(R3_SUN)+';let TOON={ombre:[.62,.55,.82]};\n'+fns+'\n'
   +'onmessage=e=>{const d=e.data;try{TOON.ombre=d.ombre;'
   +'const mesh=blxMesh(blxGlb(d.buf)),S=d.S,ext=d.ext,cell=2*ext/S,hf=d.hf;'
   +'const hAt=(x,y)=>{const i=Math.floor((x+ext)/cell),j=Math.floor((y+ext)/cell);if(i<0||j<0||i>=S||j>=S)return -9;return hf[j*S+i];};'
   +'const lit=d.toon?toonLit:w3Lit,O=new Float32Array(mesh.nv*7),q=[0,0,0,0],ysL=[0,0,0,0,0];'
   +'for(let v=0;v<mesh.nv;v++){const o=v*3,x=mesh.P[o],y=mesh.P[o+1],z=mesh.P[o+2];lit(hAt,x,y,z,mesh.N[o],mesh.N[o+1],mesh.N[o+2],mesh.C[o],mesh.C[o+1],mesh.C[o+2],false,q,0);'
   +'const k=v*7;O[k]=x;O[k+1]=y;O[k+2]=z;O[k+3]=q[0];O[k+4]=q[1];O[k+5]=q[2];O[k+6]=q[3]>.55?Math.min(1,(q[3]-.55)/.3):0;'
   +'if(z>.4){const g=mesh.vgrp[v];for(let L=g;L<=4;L++)if(y>ysL[L])ysL[L]=y;}}'
   +'const hull=d.hull?toonHull(mesh):null,tr=[O.buffer,mesh.I.buffer];if(hull)tr.push(hull.buffer);'
   +'postMessage({id:d.id,O,ysL,hull,I:mesh.I,nv:mesh.nv,ni:mesh.ni,fin:mesh.fin},tr);}'
   +'catch(err){postMessage({id:d.id,err:String(err&&err.message||err)});}};';}
function cfPool(){
  if(CF.pool.length||CF.fail)return CF.pool;
  try{const url=URL.createObjectURL(new Blob([cfSource()],{type:'text/javascript'}));
    const n=Math.max(1,Math.min(3,(navigator.hardwareConcurrency||2)-1));
    for(let i=0;i<n;i++){const w=new Worker(url);
      w.onmessage=e=>{const d=e.data,P=CF.att.get(d.id);w.occupe=false;cfServir();if(!P)return;CF.att.delete(d.id);d.err?P.ko(new Error(d.err)):P.ok(d);};
      w.onerror=e=>{CF.fail=true;CF.err=String(e&&e.message||'erreur du travailleur');for(const P of CF.att.values())P.ko(new Error(CF.err));CF.att.clear();};
      CF.pool.push(w);}
    CF.n=n;}
  catch(err){CF.fail=true;CF.err=String(err&&err.message||err);console.warn('cuisson hors du fil principal indisponible :',CF.err);}
  return CF.pool;}
/* file des travaux : le plus récent d'abord (le niveau fin de l'île que l'on vient de zoomer passe devant les préchargements) */
CF.file=[];
function cfServir(){for(const w of CF.pool){if(w.occupe||!CF.file.length)continue;let k=-1;for(let q=CF.file.length-1;q>=0;q--)if(CF.file[q].lod==='lod2'){k=q;break;}const j=k<0?CF.file.pop():CF.file.splice(k,1)[0];   /* forme simple d'abord (aucune île vide), puis la demande la plus récente */w.occupe=true;w.postMessage(j.msg,[j.msg.buf]);}}
/* grille des hauteurs d'obstacles (200 × 200, comme w3HF) gardée par île : copiée à chaque envoi au travailleur */
function cfHF(I){if(I.cfHF)return I.cfHF;const ext=I.m.cadre.ext,S=200,cell=2*ext/S,hf=new Float32Array(S*S);
  for(let j=0;j<S;j++)for(let i=0;i<S;i++)hf[j*S+i]=I.Ho(-ext+(i+.5)*cell,-ext+(j+.5)*cell);return I.cfHF={hf,S,ext};}
{const p0=blxPrep;blxPrep=async function(name,lod,buf){
  if(!CF.on||CF.fail||typeof Worker==='undefined')return p0(name,lod,buf);
  const pool=cfPool();if(!pool.length)return p0(name,lod,buf);
  const I=BLX.isl[name],H=cfHF(I),id=++CF.id;
  const toon=typeof TOON!=='undefined'&&TOON.on,hull=toon&&TOON.trait&&!TOON.fail;
  try{const d=await new Promise((ok,ko)=>{CF.att.set(id,{ok,ko});
      CF.file.push({id,lod,msg:{id,buf,hf:H.hf.slice(),S:H.S,ext:H.ext,toon,hull,ombre:toon?TOON.ombre:[.62,.55,.82]}});cfServir();});
    CF.faits++;
    return {mesh:{nv:d.nv,ni:d.ni,I:d.I,fin:d.fin},B:{O:d.O,ysL:d.ysL,hull:d.hull}};}
  catch(err){CF.fail=true;CF.err=String(err&&err.message||err);console.warn('cuisson hors du fil principal abandonnée :',CF.err);
    /* le tampon a été transféré : on le relit depuis le cache des fichiers */
    return p0(name,lod,await blxFetch(name,I.m.glb[lod].fichier));}};}
/* ---------- ordre de chargement en 3D ----------
   Mesure : avant d'afficher le modèle Blender, le jeu construisait pour chaque île son ancien modèle généré (≈ 100 à 250 ms
   chacun, une île par image : ≈ 10 à 20 s de saccades au lancement), puis le remplaçait (changement brutal à l'écran), et ne
   demandait le modèle Blender d'une île qu'au moment de cette construction. Désormais :
   - dès que la 3D démarre, le niveau léger (lod2) de toutes les îles Blender est demandé d'un coup, les plus proches du centre
     de l'écran d'abord ;
   - une île dont le modèle Blender est en route n'est plus construite à l'ancienne : on attend son modèle (au plus CF.attente ms ;
     au-delà, ou en cas d'échec, l'ancien modèle sert de secours comme avant). */
CF.attente=60000;CF.dem={};
function cfLance(){if(!W3.gl||BLX.off||W3.cuOff)return;const c=W3.c||{},L=[];
  for(const t of terrs){const I=BLX.isl[t.name];if(I&&!I.fail3&&!I.ready3&&!CF.dem[t.name])L.push([Math.hypot(t.x-(c.cx||0),t.y-(c.cy||0)),t.name]);}
  if(!L.length)return;L.sort((a,b)=>a[0]-b[0]);const now=performance.now();
  for(const [,n] of L){CF.dem[n]=now;try{blxWant3(n,'lod2');}catch(_){}}}
{const u0=w3Upload;w3Upload=function(t,key){
  const I=typeof BLX!=='undefined'&&BLX.isl[t.name];
  if(I&&!BLX.off&&!W3.cuOff&&!I.fail3&&!I.ready3&&CF.dem[t.name]&&performance.now()-CF.dem[t.name]<CF.attente){dirty=true;return;}
  return u0(t,key);};}
{const q0=w3Queue;w3Queue=function(){try{cfLance();}catch(_){}return q0();};}
BLX.cfg.maxDl=6;
window.__CF=CF;   /* accès pour les tests automatisés */
