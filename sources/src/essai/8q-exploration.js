/* ===== RISK OP essai : prototype d'exploration d'île (14 déc.) =====
   Demande de chef (maquettes et OP_JEUX_OPENWORLD_semi.docx) : débarquer sur une île, la parcourir en 3D isométrique avec son capitaine,
   l'équipage suit, on peut donner un ordre à un membre, les capacités des personnages ouvrent des choses (Zoro tranche, Nami repère,
   Law déplace, Luffy s'agrippe), une rencontre hostile déclenche le combat.
   Prototype sur Jaya, sans toucher à la partie : on réutilise le moteur du combat temps réel (81) pour le terrain, les arènes (8j),
   les planches des personnages, la caméra et la recherche de chemin ; seul le mode change (pas de fin de bataille, pas d'IA,
   points d'intérêt, panneau d'actions, journal).
   Canon : Jaya et sa ville Mock Town [C] (onepiece.fandom.com/wiki/Jaya, consulté le 14/12/2026) ; ruines, éboulis, récif,
   chasseurs de primes et textes : [I].
   Menu > Essais > « Exploration de Jaya (prototype) ». */
const EXP={run:null,sel:'Luffy',ber:0,ind:0,poi:[],open:null,combat:null,W:34,H:24};
const EXP_EQ=[['Luffy','capitaine · s\'agripper'],['Zoro','trancher'],['Nami','repérer'],['Law','Room : échanger']];
/* points d'intérêt : position en fraction de la zone (fi vers la plage, fj en travers), actions ; « qui » = membre qui doit être tout près */
const EXP_POI=[
  {id:'taverne',fi:.80,fj:.18,ic:'🍺',t:'Taverne de Mock Town',txt:'La ville de Jaya, repaire de pirates. On boit, on se bat, on parle trop.',act:[
    {n:'Écouter les rumeurs',f:()=>{EXP.ind++;return 'Un marin ivre jure qu\'une cité d\'or est tombée du ciel. Tout le monde rit. Indice noté.';}},
    {n:'Engager un matelot (200 ฿)',ok:()=>EXP.ber>=200,f:()=>{EXP.ber-=200;return 'Un matelot rejoint le navire (prototype : il n\'a pas encore d\'effet).';}}]},
  {id:'ruines',fi:.32,fj:.22,ic:'🏛',t:'Ruines dans la forêt',txt:'Des pierres taillées couvertes de mousse. Quelque chose brille entre les racines… ou pas.',act:[
    {n:'Nami : repérer',qui:'Nami',f:()=>{EXP.ber+=300;EXP.ind++;return 'Nami suit le reflet : une cassette cachée (300 ฿) et une inscription à recopier (indice).';}}]},
  {id:'eboulis',fi:.48,fj:.86,ic:'🪨',t:'Grotte bouchée',txt:'Un éboulis ferme l\'entrée d\'une grotte. Trop lourd pour le pousser.',act:[
    {n:'Zoro : trancher',qui:'Zoro',f:()=>{EXP.ber+=500;return 'Trois coups de sabre, les blocs tombent en tranches. Un coffre de contrebandiers : 500 ฿.';}}]},
  {id:'recif',fi:.14,fj:.62,ic:'📦',t:'Cargaison sur un récif',txt:'Des caisses échouées de l\'autre côté d\'un bras de mer, hors d\'atteinte.',act:[
    {n:'Law : Room (échanger de place)',qui:'Law',f:()=>{EXP.ber+=400;EXP.ind++;return 'Les caisses apparaissent sur la plage à la place d\'un caillou : 400 ฿ et une carte marine (indice).';}}]},
  {id:'falaise',fi:.62,fj:.52,ic:'⛰',t:'Corniche',txt:'Une corniche haute d\'où l\'on verrait toute l\'île.',act:[
    {n:'Luffy : s\'agripper et grimper',qui:'Luffy',f:()=>{EXP.ind++;return 'D\'en haut, on voit un camp au centre de l\'île : des chasseurs de primes vous guettent (indice).';}}]}];
const expD=(g,x,y)=>Math.hypot(g.cx-x,g.cy-y);
const expCrew=R=>R.G.filter(g=>g.sd===0&&g.hero&&rtAlive(g));
const expG=(R,n)=>R.G.find(g=>g.sd===0&&g.hero===n&&rtAlive(g));
function expStart(){
  const t=terrs.find(q=>q.name==='Jaya');if(!t){toast('Jaya introuvable.');return;}
  const f=terrs[(t.nb||[]).find(n=>terrs[n].boss===undefined)]||terrs[(t.nb||[])[0]];if(!f)return;
  EXP.ber=0;EXP.ind=0;EXP.open=null;EXP.combat=null;EXP.sel='Luffy';
  const sp={demo:true,explo:true,t,f,stance:0,camps:[
    {pid:-1,fac:'pirate',name:'Votre équipage',u:{},heroes:EXP_EQ.map(([n])=>({name:n,lv:1}))},
    {pid:-1,fac:'pirate',name:'Chasseurs de primes',u:{guerrier:5,archer:3},heroes:[]}]};
  const W0=RT.W,H0=RT.H,b0=BD.actif,rest=()=>{RT.W=W0;RT.H=H0;BD.actif=b0;};
  RT.W=EXP.W;RT.H=EXP.H;BD.actif=false;   /* zone plus grande que pour une bataille, pas de base défendue */
  rtStart({side:0,spec:sp,prep:R=>{rest();expPrep(R);},fail:rest});}
function expPrep(R){
  EXP.run=R;R.aiOn=[false,false];R.toutAuto=false;R.why='';R.log=[];rtLog(R,'Jaya : explorez. Clic sur le sol : déplacer · clic sur un portrait : choisir qui part.');
  const M=R.M;EXP.poi=EXP_POI.map(p=>{const c=M.near(...M.xy(p.fi*(M.W-1),p.fj*(M.H-1)));return Object.assign({},p,{x:c.x,y:c.y,z:c.z,fait:false,msg:null,act:p.act.map(q=>Object.assign({},q))});});
  const cap=expG(R,'Luffy');if(cap){R.sel=[cap.id];const C=R.camP;C.tD=C.D=13;C.tx=C.cx=cap.cx;C.ty=C.cy=cap.cy;}
  document.body.classList.add('rtexplo');expHud();requestAnimationFrame(expLoop);}
function expStop(){const R=EXP.run;EXP.run=null;document.body.classList.remove('rtexplo');for(const id of ['exp-hud','exp-lab','exp-pan'])document.getElementById(id)?.remove();if(R&&RT.run===R)rtStop();}
/* ---------- interface ---------- */
function expHud(){
  let h=document.getElementById('exp-hud');if(!h){h=document.createElement('div');h.id='exp-hud';document.body.appendChild(h);
    const l=document.createElement('div');l.id='exp-lab';document.body.appendChild(l);
    const p=document.createElement('div');p.id='exp-pan';p.hidden=true;document.body.appendChild(p);
    h.addEventListener('click',e=>{const b=e.target.closest('[data-exp]');if(!b)return;e.stopPropagation();const v=b.dataset.exp;
      if(v==='quit')return expStop();EXP.sel=v;const g=EXP.run&&expG(EXP.run,v);if(g){EXP.run.sel=[g.id];rtFocus(EXP.run,g);}expHud();});
    p.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b||b.disabled)return;e.stopPropagation();const P=EXP.open;if(!P)return;
      const a=P.act[+b.dataset.act];const msg=a.f();a.fait=true;P.fait=P.act.every(x=>x.fait);P.msg=msg;rtLog(EXP.run,P.t+' : '+msg);expPan(P);expHud();});}
  const R=EXP.run;let por='';
  for(const [n,cap] of EXP_EQ){const H=RT_H[n];let im='';try{im=H?rtPor(H.asset,'garde',1,96):'';}catch(_){}
    por+='<button data-exp="'+n+'" class="'+(EXP.sel===n?'on':'')+'">'+(im?'<img src="'+im+'" alt="">':'')+'<b>'+n+'</b><small>'+cap+'</small></button>';}
  h.innerHTML='<div class="exp-top"><b>Jaya</b> · exploration (prototype)<span>฿ '+EXP.ber+' · indices '+EXP.ind+' · lieux '+EXP.poi.filter(p=>p.fait).length+'/'+EXP.poi.length+'</span>'
    +'<button data-exp="quit">Quitter</button></div><div class="exp-eq">'+por+'</div>'
    +'<div class="exp-aide">Clic sur le sol : <b>'+EXP.sel+'</b> y va'+(EXP.sel==='Luffy'?', l\'équipage suit':'')+' · clic sur un ennemi tout proche : embuscade · glisser : déplacer la vue</div>';}
function expPan(P){const p=document.getElementById('exp-pan');if(!p)return;EXP.open=P;if(!P){p.hidden=true;p._h='';return;}const R=EXP.run;
  let a='';P.act.forEach((x,k)=>{const g=x.qui&&expG(R,x.qui),pres=!x.qui||(g&&expD(g,P.x,P.y)<3.4),ok=!x.fait&&pres&&(!x.ok||x.ok());
    a+='<button data-act="'+k+'"'+(ok?'':' disabled')+'>'+x.n+(x.qui&&!pres&&!x.fait?'<small>'+x.qui+' doit être sur place</small>':'')+'</button>';});
  p.hidden=false;const h='<h3>'+P.ic+' '+P.t+'</h3><p>'+(P.msg||P.txt)+'</p>'+'<div>'+a+'</div>';if(p._h!==h){p._h=h;p.innerHTML=h;}}
/* ---------- boucle : suivi du capitaine, caméra, marqueurs, rencontres ---------- */
function expLoop(){const R=EXP.run;if(!R||RT.run!==R){if(EXP.run)expStop();return;}requestAnimationFrame(expLoop);
  if(!EXP.hp||performance.now()-EXP.hp>2000){EXP.hp=performance.now();if(document.querySelectorAll('#exp-hud .exp-eq img').length<EXP_EQ.length)expHud();}   /* portraits chargés après coup */
  const cap=expG(R,'Luffy');if(!cap)return;
  if(!R.paused&&!EXP.combat){const now=performance.now();if(!EXP.tf||now-EXP.tf>500){EXP.tf=now;
    expCrew(R).forEach((g,k)=>{if(g===cap||g.expSeul)return;const a=k*2.1+.6,x=cap.cx+Math.cos(a)*1.4,y=cap.cy+Math.sin(a)*1.4;
      if(expD(g,cap.cx,cap.cy)>2.6&&!(g.q[0]&&g.q[0].k==='aller'&&Math.hypot(g.q[0].x-x,g.q[0].y-y)<1.5)){const c=R.M.ok(x,y)?{x,y}:R.M.near(x,y);if(c)rtGive(R,g,{k:'aller',x:c.x,y:c.y});}});}
    if(performance.now()-(R.camUser||0)>2500){const C=R.camP;C.tx+=(cap.cx-C.tx)*.08;C.ty+=(cap.cy-C.ty)*.08;}}
  /* point d'intérêt le plus proche d'un membre de l'équipage */
  let best=null,bd=2.6;for(const P of EXP.poi)for(const g of expCrew(R)){const d=expD(g,P.x,P.y);if(d<bd){bd=d;best=P;}}
  if(best!==EXP.open||performance.now()-(EXP.tp||0)>400){EXP.tp=performance.now();expPan(best);}   /* boutons à jour quand un membre arrive */
  /* rencontre : un groupe hostile à moins de 4 u d'un membre */
  if(!EXP.combat){for(const e of R.G)if(e.sd===1&&rtAlive(e)&&expCrew(R).some(g=>rtD(g,e)<4)){expRencontre(R,e);break;}}
  else if(!R.G.some(e=>e.sd===1&&rtAlive(e)&&e.state!=='deroute')){EXP.combat=null;R.aiOn=[false,false];EXP.ber+=250;rtLog(R,'Chasseurs de primes repoussés : 250 ฿.');expHud();}
  /* marqueurs des lieux */
  const lb=document.getElementById('exp-lab');if(lb&&R.cam){const cv=W3.cv,rc=cv.getBoundingClientRect(),k=rc.width/cv.width;let s='';
    for(const P of EXP.poi){const p=w3Proj(P.x,P.y,P.z+2.2,R.cam);if(!p)continue;s+='<div class="exp-m'+(P.fait?' fait':'')+(P===EXP.open?' ici':'')+'" style="left:'+(rc.left+p.sx*k)+'px;top:'+(rc.top+p.sy*k)+'px">'+P.ic+'<small>'+P.t+'</small></div>';}
    if(lb._s!==s){lb._s=s;lb.innerHTML=s;}}}
/* rencontre hostile : pour l'instant, combat dans le moteur temps réel ; le combat au tour par tour (étape suivante) le remplacera */
function expRencontre(R,e,emb){EXP.combat={e};R.aiOn=[true,true];for(const g of expCrew(R))g.ctrl='auto';rtLog(R,'Des chasseurs de primes vous attaquent !');toast('Rencontre : chasseurs de primes !');}
/* clic : le membre choisi va au point ; le capitaine emmène l'équipage */
RT.onClick=function(R,P){if(!R.spec||!R.spec.explo)return false;
  if(P.g&&P.g.sd===0&&P.g.hero){EXP.sel=P.g.hero;R.sel=[P.g.id];expHud();return true;}
  if(P.g&&P.g.sd===1&&!EXP.combat){if(expCrew(R).some(g=>rtD(g,P.g)<7))expRencontre(R,P.g,true);else{const g=expG(R,EXP.sel);if(g)rtGive(R,g,{k:'aller',x:P.g.cx,y:P.g.cy});}return true;}   /* clic sur l'ennemi tout près : embuscade (avantage) */
  const g=expG(R,EXP.sel);if(!g||!P.pt)return true;const c=R.M.ok(P.pt[0],P.pt[1])?{x:P.pt[0],y:P.pt[1]}:R.M.near(P.pt[0],P.pt[1]);if(!c)return true;
  rtGive(R,g,{k:'aller',x:c.x,y:c.y});R.sel=[g.id];
  if(g.hero==='Luffy')for(const q of expCrew(R))q.expSeul=false;else g.expSeul=true;   /* un membre envoyé seul reste là-bas jusqu'au prochain déplacement du capitaine */
  return true;};
/* pas de fin de bataille en exploration ; « Quitter » ferme l'exploration */
{const f0=rtFin;rtFin=function(R){if(R&&R.spec&&R.spec.explo)return;return f0.apply(this,arguments);};}
{const r0=rtRetGen;rtRetGen=function(R){if(R&&R.spec&&R.spec.explo)return expStop();return r0.apply(this,arguments);};}
{const st=document.createElement('style');st.textContent=
  'body.rtexplo #rt-c0,body.rtexplo #rt-med,body.rtexplo #rt-c1,body.rtexplo #rt-st,body.rtexplo #rt-obj,body.rtexplo #rt-cards,body.rtexplo #rt-cmd,body.rtexplo #rt-intro,body.rtexplo #rt-ord,body.rtexplo #rt-info,body.rtexplo #rt-banner,body.rtexplo #rt-end,body.rtexplo #rt-jr,body.rtexplo #rt-feed{display:none!important}'
  +'#exp-hud{position:fixed;left:12px;top:10px;z-index:9100;font:13px system-ui,sans-serif;color:#fdf6e3;pointer-events:none}#exp-hud button{pointer-events:auto;cursor:pointer}'
  +'#exp-hud .exp-top{display:flex;gap:10px;align-items:center;background:rgba(20,14,8,.82);border:2px solid #f5c518;border-radius:10px;padding:6px 10px;font-size:14px}#exp-hud .exp-top b{font:400 20px/1 var(--op-titre,Impact);color:#f5c518}#exp-hud .exp-top span{opacity:.9}'
  +'#exp-hud .exp-top button{background:#d62828;color:#fff;border:0;border-radius:6px;padding:4px 10px;font-weight:700}'
  +'#exp-hud .exp-eq{position:fixed;left:176px;bottom:12px;display:flex;gap:8px}#exp-hud .exp-eq button{width:96px;padding:4px;border-radius:10px;border:2px solid #2a1a0c;background:linear-gradient(#f8ecd0,#ead197);color:#2a1a0c;text-align:center}'
  +'#exp-hud .exp-eq button.on{border-color:#f5c518;box-shadow:0 0 0 3px #f5c518}#exp-hud .exp-eq img{display:block;width:72px;height:72px;object-fit:contain;margin:0 auto}#exp-hud .exp-eq b{display:block;font-size:13px}#exp-hud .exp-eq small{display:block;font-size:10px;opacity:.8}'
  +'#exp-hud .exp-aide{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);background:rgba(20,14,8,.75);padding:5px 12px;border-radius:8px}'
  +'#exp-lab{position:fixed;left:0;top:0;z-index:9050;pointer-events:none}.exp-m{position:fixed;transform:translate(-50%,-100%);font-size:26px;text-align:center;filter:drop-shadow(0 2px 2px #000);animation:expBob 1.6s ease-in-out infinite}'
  +'.exp-m small{display:block;font:700 11px system-ui,sans-serif;color:#fff;background:rgba(20,14,8,.75);border-radius:5px;padding:1px 6px;white-space:nowrap}.exp-m.fait{opacity:.45;animation:none}.exp-m.ici small{background:#f5c518;color:#2a1a0c}'
  +'@keyframes expBob{50%{margin-top:-6px}}'
  +'#exp-pan{position:fixed;right:16px;top:170px;width:320px;z-index:9100;background:linear-gradient(#f8ecd0,#ead197);color:#2a1a0c;border:3px solid #2a1a0c;border-radius:12px;padding:10px 14px;font:14px system-ui,sans-serif;box-shadow:0 8px 24px rgba(0,0,0,.5)}'
  +'#exp-pan h3{margin:0 0 6px;font:400 20px/1.1 var(--op-titre,Impact)}#exp-pan p{margin:0 0 8px}#exp-pan .fait{font-style:italic;opacity:.7}#exp-pan button{display:block;width:100%;margin:5px 0;padding:7px;border-radius:8px;border:2px solid #2a1a0c;background:#f5c518;font-weight:700;cursor:pointer;text-align:left}'
  +'#exp-pan button:disabled{background:#d8cbb0;color:#7a6a50;cursor:default}#exp-pan button small{display:block;font-weight:400;font-size:11px}';
  document.head.appendChild(st);
  const b=document.createElement('button');b.id='exp-go';b.type='button';b.textContent='Exploration de Jaya (prototype)';b.title='Débarquer à Jaya avec Luffy, Zoro, Nami et Law (la partie n\'est pas modifiée)';
  b.addEventListener('click',e=>{e.stopPropagation();expStart();});document.body.appendChild(b);}
window.__EXP=EXP;EXP.start=expStart;EXP.stop=expStop;
