/* ================= TOUS LES COMBATS AU RENDU DU COMBAT TEMPS RÉEL (version test) =================
   Demande : « rends tous les combats au même rendu » que le « Combat temps réel (essai) ».
   Les batailles du joueur contre un autre camp en guerre se jouaient déjà dans le moteur du combat temps réel (81-tactique-rt.js).
   Les autres batailles montrées au joueur gardaient l'ancienne scène 3D de 10 s (62-combat3d.js) : prise d'une île neutre, attaque d'un
   boss, bataille laissée en résolution automatique. Elles sont maintenant rejouées dans le moteur du combat temps réel : même terrain,
   mêmes figurines des planches, même interface, mêmes effets Blender.
   Le résultat ne change pas : il a été calculé par le jeu avant la scène (comme pour l'ancienne scène). Pour que l'image raconte la même
   chose que le calcul, on cherche (sans affichage) une graine de bataille dont l'issue est la même que celle du calcul ; si aucune ne
   convient, on affaiblit le camp battu de 20 % par essai (3 au plus), sinon l'ancienne scène est gardée. Le joueur regarde : pas d'ordres
   (le résultat est déjà écrit), pause, vitesse, caméra et bouton « Passer » restent. À la fin : le rapport de bataille habituel.
   Boss sans planche (Moria, Magellan) : ancienne scène. Défenseurs d'une île neutre : figurines des recrues pirates [I] (pas de planche
   d'habitants). Interrupteur : localStorage rk-rtrej=0 revient à l'ancienne scène. */
const RJ={on:(()=>{try{return localStorage.getItem('rk-rtrej')!=='0';}catch(_){return true;}})(),q:[],essais:12,spd:2,dit:0};
function rjSpec(r){
  const t=terrs[r.to];if(!t)return null;let f=terrs[r.from];if(!f||f===t||Math.hypot(f.x-t.x,f.y-t.y)<1)f=terrs[(t.nb||[])[0]];if(!f)return null;
  const arr=a=>Array.isArray(a)?a:[+a||0,0,0,0,0,0],u=a=>{const o={},v=arr(a);UK.forEach((k,i)=>o[k]=Math.max(0,+v[i]||0));return o;};
  const facA=rtFac(r.att),facD=r.def>=0?rtFac(r.def):'pirate';
  const hero=(nm,fac,lv)=>nm&&RT_H[nm]&&(fac===null||trpCmdIn(nm,fac))?[{name:nm,lv:lv||1,c:null,key:'rj:'+nm}]:[];
  let hD=hero(r.ld,facD);
  if(r.bs){const B=BOSSES[r.bs.i];if(!B||!RT_H[B.s])return null;hD=[{name:B.s,lv:1+2*(r.bs.h0/Math.max(1,r.bs.mx)),c:null,key:'rj:boss'}];}
  const uA=u(r.au),uD=u(r.du);if(sumU(uA)<.5)return null;
  if(r.bs&&sumU(uD)<.5)uD.guerrier=Math.max(4,Math.round((BOSSES[r.bs.i].gar||10)*.6));   /* gardes du boss [I] */
  if(sumU(uD)<.5&&!hD.length)for(const k of UK)uD[k]=k==='guerrier'?3:0;   /* île sans garnison : quelques habitants armés */
  return {t,f,replay:r,camps:[{pid:r.att,fac:facA,name:players[r.att].name,u:uA,heroes:hero(r.la,facA),champs:[]},
    {pid:r.def,fac:facD,name:r.bs?BOSSES[r.bs.i].n:r.def>=0?players[r.def].name:'Habitants',u:uD,heroes:hD,champs:[]}]};}
/* issue voulue : celle du calcul du jeu (attaque gagnante = côté 0) */
const rjWin=r=>r.bs?r.bs.end==='kill':!!r.win;
function rjCherche(sp){
  const want=rjWin(sp.replay)?0:1,base=sp.replay.id*7919>>>0;
  for(let aff=0;aff<4;aff++){
    if(aff){const L=sp.camps[1-want];for(const k of UK)L.u[k]*=.8;for(const h of L.heroes)h.lv=Math.max(.5,(h.lv||1)*.8);}
    for(let i=0;i<RJ.essais;i++){const seed=(base+i*104729)>>>0;let R=null;
      try{R=rtNew({side:0,seed,spec:sp});}catch(e){return null;}if(!R)return null;
      rtRunAuto(R);if(R.end&&R.end.w===want)return seed;}}
  return null;}
function rjSide(r){return players[r.att]&&players[r.att].human?0:1;}
function rjLance(r){
  const sp=rjSpec(r);if(!sp)return false;
  const t0=performance.now(),seed=rjCherche(sp);RJ.dernier={ms:Math.round(performance.now()-t0),seed,ile:sp.t.name};
  if(seed===null)return false;
  RJ.cur=r;
  rtStart({side:rjSide(r),seed,spec:sp,onApply:()=>rjFin(r),fail:()=>{RJ.cur=null;brShow_o(r);rjSuite();}});
  const R=RT.run;if(R&&R.spec===sp)rjPrep(R);else{const w=()=>{const R2=RT.run;if(R2&&R2.spec===sp){rjPrep(R2);return;}if(RJ.cur===r)setTimeout(w,200);};setTimeout(w,200);}
  return true;}
function rjPrep(R){R.aiOn=[true,true];R.toutAuto=true;R.spd=RJ.spd;R.deploy=false;R.paused=false;R.why='';
  R.log=[];rtLog(R,'Combat rejoué d\'après le calcul de la partie : regardez, ou « Passer ».');R.uiDirty=true;}
function rjFin(r){RJ.cur=null;try{brShow_o(r);}catch(_){}rjSuite();}
function rjSuite(){if(RT.run||RJ.cur)return;while(RJ.q.length){const n=RJ.q.shift();if(rjLance(n))return;brShow_o(n);}}
/* boss : la bataille n'est finie qu'une fois le boss lui-même hors de combat (ses gardes en fuite ne suffisent pas) */
{const f0=rtFin;rtFin=function(R){if(rjRe(R)&&R.spec.replay.bs&&!R.end){const boss=R.G.find(g=>g.hero&&g.sd===1&&rtAlive(g));
    if(boss&&!R.G.some(g=>g.sd===1&&!g.hero&&rtAlive(g)&&g.state!=='deroute')){
      if(!R.G.some(g=>g.sd===0&&!g.hero&&rtAlive(g)&&g.state!=='deroute'))return rtEnd(R,1,'L\'attaque ('+R.names[0]+') est repoussée.');
      if(R.t>=RT.TMAX)return rtEnd(R,1,'Temps écoulé : '+boss.hero+' tient l\'île.');return;}}
  return f0.apply(this,arguments);};}
/* le joueur regarde : ordres, compétences et retraite générale sont sans effet pendant un combat rejoué */
const rjRe=R=>!!(R&&R.spec&&R.spec.replay);
{const g0=rtGive;rtGive=function(R,g,o,q){if(rjRe(R)){if(performance.now()-RJ.dit>4000){RJ.dit=performance.now();toast('Combat rejoué : le résultat est déjà calculé. « Passer » pour revenir à la carte.');}return false;}return g0.apply(this,arguments);};}
{const q0=rtQ;rtQ=function(R){if(rjRe(R))return;return q0.apply(this,arguments);};}
{const r0=rtRetGen;rtRetGen=function(R){if(rjRe(R)){const r=R.spec.replay;rtStop();rjFin(r);return;}return r0.apply(this,arguments);};}
/* interface : « Passer » au lieu d'« Abandonner », et la fin raconte le résultat du calcul */
{const u0=rtUI;rtUI=function(R){const out=u0.apply(this,arguments);if(!rjRe(R))return out;
  const q=document.getElementById('rt-quit');if(q&&!R.end)q.textContent='Passer';
  const en=document.getElementById('rt-end');
  if(R.end&&en&&en.dataset.on==='1'){en.dataset.on='2';const r=R.spec.replay,w=rjWin(r);
    const note=en.querySelector('.rt-note');if(note)note.textContent='Combat rejoué d\'après le calcul de la partie : '+(w?R.names[0]+' prend '+R.t0name:R.names[1]+' garde '+R.t0name)+'. Les pertes exactes sont dans le rapport de bataille.';
    const h=en.querySelector('h2');if(h){const mien=(rjSide(r)===0)===w;h.textContent=mien?'Victoire !':'Défaite…';en.className=mien?'gagne':'perdu';}}
  return out;};}
/* écrasement (09/12/2026) : un camp a au moins 6 fois plus de soldats et l'autre tiendrait en 2 figurines au plus,
   sans boss ni commandant en face : la scène finirait à 0:00. On montre directement le rapport (rien ne change au résultat). */
function rjEcrase(r){if(!r||r.bs||r.ld)return false;
  const s=a=>(Array.isArray(a)?a:[+a||0]).reduce((q,v)=>q+Math.max(0,+v||0),0),A=s(r.au),D=s(r.du),kf=Math.max(1,Math.ceil((A+D)/90)),lo=Math.min(A,D),hi=Math.max(A,D);
  if(D<.5&&A>=.5&&r.win)return true;   /* île vide prise */
  return lo>=.5&&hi>=6*lo&&Math.ceil(lo/kf-1e-6)<=2;}
/* branchement : avant l'ancienne scène 3D (62-combat3d.js) */
{const b0=brShow;brShow=function(r){
  try{
    if(RJ.on&&r&&!r.rt&&started&&!over&&MODE==='solo'&&typeof W3!=='undefined'&&W3.act&&!W3.fail&&!(typeof TAC!=='undefined'&&TAC.run)){
      if(RT.run||RJ.cur||RT.ask){if(RJ.q.length<3){RJ.q.push(r);return;}return brShow_o(r);}
      if(rjEcrase(r)){RJ.ecrases=(RJ.ecrases||0)+1;return brShow_o(r);}   /* écrasement : pas de bataille à regarder, seulement le rapport */
      if(rjLance(r))return;}
  }catch(e){console.warn('combat rejoué :',e);RJ.cur=null;}
  return b0(r);};}
RJ.RT=RT;RJ.B3=B3;window.__RJ=RJ;
