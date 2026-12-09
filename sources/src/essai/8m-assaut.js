/* ===== RISK OP essai : aperçu d'assaut et envoi rapide =====
   Constat en jouant (9 déc.) : au tour 1, Ohara (30) envoie par défaut 50 % vers God Valley (18 défenseurs) ;
   rien n'indique que l'assaut est perdu d'avance, et le panneau d'informations caché ne montre plus la part envoyée.
   - Survol d'une île voisine (île à vous choisie, ou glisser depuis elle) : bulle « 15 contre 18 · défaite probable »,
     avec la chance calculée par le même calcul que le jeu (attTotal / defTotal, hasard ±10 % de chaque côté),
     et la plus petite part (25-100 %) qui gagne si la part choisie perd.
   - Petite barre « Envoi depuis <île> 25/50/75/100 % » au-dessus des boutons du bas quand une île à vous est choisie (la part reste réglable sans ouvrir Armée).
   - Ordre donné avec moins d'une chance sur trois : avertissement.
   localStorage rk-assaut=0 coupe le module. */
let asaCmd0=null;
const ASA={on:localStorage.getItem('rk-assaut')!=='0',mx:-1,my:-1,k:'',v:null};
/* chance que A·u1 > D·u2, u1 et u2 uniformes sur [.9, 1.1] (même hasard que attTotal/defTotal avec noise) */
function asaChance(A,D){
  if(D<=0)return 1;if(A<=0)return 0;
  const r=A/D;let n=0;const N=24;
  for(let i=0;i<N;i++){const u1=.9+.2*(i+.5)/N,lim=u1*r;/* u2 < lim */
    n+=Math.max(0,Math.min(1,(lim-.9)/.2));}
  return n/N;
}
function asaEval(from,to,pct){
  const f=terrs[from],t=terrs[to];
  if(!f||!t||f.owner!==ME||!f.nb.includes(to))return null;
  if(t.owner===ME){const u=takeUnits(f.u,pct);return {ami:1,n:u?Math.floor(sumU(u)):0};}
  if(typeof bossAlive==='function'&&bossAlive(t))return {boss:1};
  const why=launchCheck(ME,from,to,pct);
  if(why&&!/Pas assez/.test(why))return {why};
  const u=takeUnits(f.u,pct);if(!u)return {why};
  const A=attTotal(ME,u,t,false,from,undefined,ui.stance|0),D=defTotal(t,u,false);
  let mieux=0;
  const p=asaChance(A,D);
  if(p<.5)for(const q of [.25,.5,.75,1]){if(q<=pct)continue;const v=takeUnits(f.u,q);if(!v)continue;
    if(asaChance(attTotal(ME,v,t,false,from,undefined,ui.stance|0),defTotal(t,v,false))>=.6){mieux=q;break;}}
  return {p,n:Math.floor(sumU(u)),d:Math.floor(tr(t)),A,D,mieux};
}
function asaMot(p){return p>=.999?['victoire assurée','ok']:p>=.6?['victoire probable','ok']:p>=.4?['issue incertaine','mid']:p>.001?['défaite probable','ko']:['défaite assurée','ko'];}
function asaCss(){
  if(document.getElementById('asa-css'))return;
  const s=document.createElement('style');s.id='asa-css';
  s.textContent='#asa-tip{position:fixed;z-index:60;pointer-events:none;background:#17171b;border:1px solid #2c2c33;border-left:4px solid var(--c,#f5c518);border-radius:8px;padding:6px 10px;color:#eee;font:600 12.5px/1.35 system-ui,sans-serif;box-shadow:0 6px 16px rgba(0,0,0,.5);max-width:260px}'
    +'#asa-tip b{color:var(--c,#f5c518)}#asa-tip .s{display:block;color:#aaa;font-weight:500;font-size:11.5px}'
    +'#asa-tip.ok{--c:#7bd88f}#asa-tip.mid{--c:#f5c518}#asa-tip.ko{--c:#ff7a6a}'
    +'#asa-bar{position:fixed;z-index:30;display:flex;gap:3px;align-items:center;left:50%;bottom:122px;transform:translate(-50%,0);background:rgba(16,16,19,.92);border:1px solid #2c2c33;border-radius:9px;padding:3px 5px;font:600 11.5px system-ui,sans-serif;color:#ccc;box-shadow:0 4px 12px rgba(0,0,0,.45)}'
    +'#asa-bar button{background:#1b1b20;border:1px solid #333;color:#ddd;border-radius:6px;padding:2px 6px;font:700 11.5px system-ui,sans-serif;cursor:pointer}'
    +'#asa-bar button.on{background:#f5c518;color:#1a1a1a;border-color:#f5c518}#asa-bar span{padding:0 3px}'
    +'#asa-guerre{position:fixed;left:50%;top:38%;transform:translate(-50%,-50%);z-index:80;width:min(380px,90vw);background:#17171b;border:2px solid #f5c518;border-radius:12px;padding:14px 16px;color:#eee;font:500 13px/1.45 system-ui,sans-serif;box-shadow:0 0 0 100vmax rgba(0,0,0,.35),0 10px 30px rgba(0,0,0,.6)}'
    +'#asa-guerre>b{color:#f5c518;font-size:14px}#asa-guerre p{margin:8px 0 12px}#asa-guerre div{display:flex;gap:8px;justify-content:flex-end}'
    +'#asa-guerre button{border-radius:8px;padding:7px 12px;font:700 12.5px system-ui,sans-serif;cursor:pointer;border:1px solid #444;background:#1b1b20;color:#ddd}#asa-guerre button[data-g=ok]{background:#c0392b;border-color:#e0484f;color:#fff}'
    +'body.rtrun #asa-tip,body.rtrun #asa-bar,body.opb-attente #asa-bar,body.opb-attente #asa-tip{display:none!important}';
  document.head.appendChild(s);
}
function asaEl(id,tag){let e=document.getElementById(id);if(!e){e=document.createElement(tag||'div');e.id=id;document.body.appendChild(e);}return e;}
function asaVisible(){
  if(!ASA.on||!started||over||document.body.classList.contains('rtrun'))return false;
  const ov=document.getElementById('overlay');if(ov&&!ov.hidden)return false;
  for(const id of ['op-ent','op-livre','ville-ov'])
    {const e=document.getElementById(id);if(e&&e.offsetParent!==null&&getComputedStyle(e).display!=='none'&&e.classList.contains('open'))return false;}
  return true;
}
function asaTick(){
  const tip=asaEl('asa-tip'),bar=asaEl('asa-bar');
  if(!asaVisible()){tip.style.display='none';bar.style.display='none';return;}
  /* bulle de survol */
  let from=-1;try{if(typeof drag!=='undefined'&&drag&&drag.moved&&drag.id>=0&&terrs[drag.id].owner===ME)from=drag.id;}catch(_){}
  if(from<0&&ui.sel>=0&&terrs[ui.sel]&&terrs[ui.sel].owner===ME)from=ui.sel;
  const to=ui.hover;
  let shown=false;
  if(from>=0&&to>=0&&to!==from&&terrs[from].nb.includes(to)&&ASA.mx>=0){
    const k=from+'|'+to+'|'+ui.pct+'|'+(ui.stance|0)+'|'+Math.floor(sumU(terrs[from].u))+'|'+Math.floor(tr(terrs[to]))+'|'+terrs[to].owner;
    if(k!==ASA.k){ASA.k=k;ASA.v=asaEval(from,to,ui.pct);}
    const v=ASA.v,pc=Math.round(ui.pct*100)+' %';
    if(v){let h='',cl='';
      if(v.ami){h='Renfort vers <b>'+esc(terrs[to].name)+'</b> : '+v.n+' troupes ('+pc+')';cl='ok';}
      else if(v.boss){h='<b>'+esc(terrs[to].name)+'</b> : un boss garde l’île';cl='mid';}
      else if(v.why){h=esc(v.why.replace(/ : déclarez-lui la guerre \(onglet Diplo\)\./,' : cliquez pour lui déclarer la guerre.'));cl='ko';}
      else{const [m,c]=asaMot(v.p);cl=c;
        h='<b>'+m+'</b> · '+v.n+' contre '+v.d+' ('+pc+')<span class="s">Force '+Math.round(v.A)+' contre '+Math.round(v.D)+' · chance '+(v.p>0&&v.p<1?Math.min(99,Math.max(1,Math.round(v.p*100))):Math.round(v.p*100))+' %'
          +(v.mieux?' · à '+Math.round(v.mieux*100)+' % : victoire probable':(v.p<.4?' · même à 100 % : trop faible':''))+'</span>';}
      tip.className=cl;tip.innerHTML=h;tip.style.display='block';
      const w=tip.offsetWidth,hh=tip.offsetHeight;
      tip.style.left=Math.min(innerWidth-w-8,ASA.mx+16)+'px';tip.style.top=Math.max(8,Math.min(innerHeight-hh-8,ASA.my+18))+'px';shown=true;}
  }
  if(!shown)tip.style.display='none';
  /* barre d'envoi sous l'île choisie */
  const s=ui.sel>=0?terrs[ui.sel]:null;
  if(s&&s.owner===ME&&!(TM.on&&TM.phase!=='plan')){
    const cur=Math.round(ui.pct*100),key=s.id+'|'+cur+'|'+Math.floor(sumU(s.u));
    if(bar.dataset.k!==key){bar.dataset.k=key;
      bar.innerHTML='<span>Envoi depuis <b style="color:#f5c518">'+esc(s.name)+'</b> ('+Math.floor(sumU(s.u))+')</span>'+[25,50,75,100].map(v=>'<button type="button" data-asa="'+v+'" class="'+(v===cur?'on':'')+'">'+v+'</button>').join('')+'<span>%</span>';}
    bar.style.display='flex';return;
  }
  bar.style.display='none';
}
if(ASA.on){
  asaCss();
  addEventListener('pointermove',e=>{ASA.mx=e.clientX;ASA.my=e.clientY;},{passive:true});
  document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#asa-bar button');if(!b)return;
    e.stopPropagation();ui.pct=+b.dataset.asa/100;ASA.k='';dirty=true;try{renderPanel(true);}catch(_){}},true);
  setInterval(()=>{try{asaTick();}catch(_){}},120);
  /* ordre risqué : avertissement */
  asaCmd0=cmd;
  cmd=function(c){
    /* 9 déc. : la Diplomatie n'est plus accessible (remplacée par l'Entraînement) ; viser une île d'un camp en paix propose la guerre ici */
    try{if(c&&c.k==='launch'&&terrs[c.f]&&terrs[c.f].owner===ME&&terrs[c.to]){const o=terrs[c.to].owner;
      if(o>=0&&o!==ME&&rel[ME][o]==='peace'&&!isWar(ME,o)){asaGuerre(o,c);return;}}}catch(_){}
    let v=null;
    try{if(c&&c.k==='launch'&&terrs[c.f]&&terrs[c.f].owner===ME)v=asaEval(c.f,c.to,c.pct);}catch(_){}
    const r=asaCmd0.apply(this,arguments);
    if(v&&v.p!==undefined&&v.p<.34)setTimeout(()=>toast('Attention : '+asaMot(v.p)[0]+' ('+v.n+' contre '+v.d+')'+(v.mieux?' : envoyez '+Math.round(v.mieux*100)+' %.':'.')),60);
    return r;
  };
}
function asaGuerre(o,c){
  let d=document.getElementById('asa-guerre');if(d)d.remove();d=document.createElement('div');d.id='asa-guerre';d.setAttribute('role','dialog');
  d.innerHTML='<b>Vous êtes en paix avec '+esc(players[o].name)+'</b><p>Lui déclarer la guerre vous coûte 12 points de soutien de guerre et lui en donne 12 ; votre réputation baisse. L\'ordre vers <b>'+esc(terrs[c.to].name)+'</b> part ensuite.</p>'
    +'<div><button type="button" data-g="ok">Déclarer la guerre et attaquer</button><button type="button" data-g="non">Annuler</button></div>';
  document.body.appendChild(d);
  d.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;e.stopPropagation();d.remove();
    if(b.dataset.g!=='ok')return;asaCmd0({k:'war',q:o});setTimeout(()=>{if(isWar(ME,o))cmd(c);else toast('La guerre n\'a pas pu être déclarée (trêve en cours ?).');},50);});
}
/* rapport de bataille : sous la barre du tour (il était caché derrière) */
(function(){const s=document.createElement('style');
  s.textContent='body.op-ui #brief{top:58px!important;right:16px!important;z-index:40}';document.head.appendChild(s);})();
