/* ---------- Entraînement des commandants (09/12/2026) ----------
   Demande de l'utilisateur : la Diplomatie sert peu ; à sa place, un endroit pour faire progresser les personnages (comme le Haki),
   équiper d'autres attaques aux commandants et régler l'aspect tactique des combats sur les îles.
   - bouton « Entraînement » dans la barre du bas, à la place de « Diplomatie » (la Diplomatie reste dans l'en-tête du Livre de bord :
     l'IA continue d'y envoyer ses propositions) ;
   - Haki de l'Observation et de l'Armement : mêmes rangs, mêmes coûts, même commande qu'avant (déplacés ici) ;
   - par commandant : niveau (entraînement payé en Berrys, mêmes niveaux 1 à 5 que l'expérience gagnée au combat) ; attaque équipée
     (sa technique d'origine ou une autre, débloquée au niveau 2 puis 4) ; tactique de combat (fonce, soutien = comportement d'origine, garde) ;
   - formation de départ de vos troupes dans les combats sur les îles.
   Les autres attaques réutilisent les effets du moteur de combat (81-tactique-rt.js) ; leurs noms sont ceux de l'œuvre, de mémoire [C?],
   l'association nom → effet est une interprétation [I]. Coûts et seuils : [I]. Rien n'est retiré : l'ancien onglet Haki existe toujours. */
const ENT={open:false,cout:[70,140,240,360]};
/* autres attaques : [niveau requis, définition au format des techniques de RT_H] */
const ENT_ALT={
  Garp:[[2,{k:'pistol',n:'Poing de l\'amour',cd:12,rng:4,d:'Frappe à 4 u sur un groupe ou un commandant.'}],[4,{k:'hdr',dmg:1.2,n:'Galaxy Impact',cd:26,rng:0,r:4.5,d:'Onde de choc de 4,5 u autour de lui : forts dégâts de zone.'}]],
  Ace:[[2,{k:'pistol',n:'Higan',cd:11,rng:6,d:'Balles de feu sur un groupe ou un commandant, à 6 u.'}],[4,{k:'hdr',dmg:1,n:'Dai Enkai : Entei',cd:26,rng:0,r:4.5,d:'Brasier de 4,5 u autour de lui : dégâts de zone.'}]],
  Shanks:[[2,{k:'hiken',feu:false,n:'Coup de sabre au Haki',cd:18,rng:8,w:1.4,d:'Tranchant en ligne de 8 u.'}],[4,{k:'hiken',feu:false,n:'Kamusari',cd:22,rng:10,w:1.8,d:'Tranchant chargé de Haki des Rois en ligne de 10 u.'}]],
  Luffy:[[2,{k:'hiken',feu:false,n:'Gomu Gomu no Gatling',cd:15,rng:5,w:1.8,d:'Rafale de coups en ligne de 5 u.'}],[4,{k:'hdr',n:'Haki des Rois',cd:30,rng:0,r:5,d:'Onde de 5 u : troupes ordinaires étourdies 3 s, moral −25 ; l\'élite tient.'}]],
  Nami:[[2,{k:'pistol',n:'Thunder Lance Tempo',cd:12,rng:7,d:'Éclair en lance sur un groupe ou un commandant, à 7 u.'}],[4,{k:'eclair',n:'Zeus Breeze Tempo',cd:20,rng:10,r:2.6,d:'Foudre sur 2,6 u de rayon, à 10 u au plus.'}]],
  Akainu:[[2,{k:'pistol',n:'Inugami Guren',cd:13,rng:6,d:'Gueule de magma sur un groupe ou un commandant, à 6 u.'}],[4,{k:'boulets',n:'Ryusei Kazan',cd:24,rng:10,r:2.4,d:'Pluie de poings de magma : 3 impacts sur 2,4 u, à 10 u au plus.'}]],
  Sengoku:[[2,{k:'pistol',n:'Paume du Bouddha',cd:13,rng:5,d:'Frappe à 5 u sur un groupe ou un commandant.'}],[4,{k:'hdr',n:'Pression du Bouddha',cd:28,rng:0,r:5.5,d:'Onde de 5,5 u : troupes ordinaires étourdies 3 s, moral −25.'}]],
  Smoker:[[2,{k:'hiken',feu:false,n:'White Snake',cd:16,rng:7,w:1.2,d:'Serpent de fumée en ligne de 7 u.'}],[4,{k:'hdr',n:'White Out',cd:28,rng:0,r:4.5,d:'Fumée sur 4,5 u : troupes ordinaires étourdies 3 s, moral −25.'}]],
  Mihawk:[[2,{k:'pistol',n:'Coup de Yoru',cd:12,rng:5,d:'Frappe tranchante à 5 u sur un groupe ou un commandant.'}],[4,{k:'hiken',feu:false,n:'Kokuto : grand tranchant',cd:24,rng:12,w:1.6,d:'Tranchant à distance en ligne de 12 u.'}]],
  Zoro:[[2,{k:'pistol',n:'Shishi Sonson',cd:11,rng:5,d:'Tranchant éclair à 5 u sur un groupe ou un commandant.'}],[4,{k:'hdr',dmg:1,n:'Kyutoryu : Asura',cd:26,rng:0,r:3.8,d:'Neuf sabres sur 3,8 u autour de lui : dégâts de zone.'}]],
  Law:[[2,{k:'hiken',feu:false,n:'Radio Knife',cd:16,rng:6,w:1.5,d:'Tranchant en ligne de 6 u.'}],[4,{k:'pistol',n:'Counter Shock',cd:12,rng:4,d:'Décharge à 4 u sur un groupe ou un commandant.'}]],
  Rayleigh:[[2,{k:'hiken',feu:false,n:'Coup de sabre au Haki',cd:18,rng:8,w:1.4,d:'Tranchant en ligne de 8 u.'}],[4,{k:'pistol',n:'Frappe du Roi des ténèbres',cd:12,rng:5,d:'Frappe à 5 u sur un groupe ou un commandant.'}]],
  'Barbe Blanche':[[2,{k:'pistol',n:'Poing sismique',cd:13,rng:6,d:'Frappe sismique à 6 u sur un groupe ou un commandant.'}],[4,{k:'hiken',feu:false,n:'Murakumogiri',cd:20,rng:8,w:2,d:'Coup de naginata en ligne de 8 u.'}]],
  Kaido:[[2,{k:'pistol',n:'Raimei Hakke',cd:13,rng:5,d:'Coup de massue à 5 u sur un groupe ou un commandant.'}],[4,{k:'hdr',n:'Haki des Rois',cd:30,rng:0,r:6,d:'Onde de 6 u : troupes ordinaires étourdies 3 s, moral −25 ; l\'élite tient.'}]],
  'Big Mom':[[2,{k:'hiken',n:'Prometheus : flamme',cd:20,rng:8,w:1.8,d:'Jet de feu en ligne de 8 u ; le couvert touché brûle 10 s.'}],[4,{k:'pistol',n:'Napoleon : Ikoku',cd:13,rng:5,d:'Coup de sabre à 5 u sur un groupe ou un commandant.'}]],
  Katakuri:[[2,{k:'hiken',feu:false,n:'Mochi Tsuki',cd:15,rng:6,w:1.4,d:'Frappe de mochi en ligne de 6 u.'}],[4,{k:'hdr',n:'Haki des Rois',cd:30,rng:0,r:5,d:'Onde de 5 u : troupes ordinaires étourdies 3 s, moral −25 ; l\'élite tient.'}]],
  Roger:[[2,{k:'hdr',n:'Haki des Rois',cd:30,rng:0,r:6,d:'Onde de 6 u : troupes ordinaires étourdies 3 s, moral −25 ; l\'élite tient.'}],[4,{k:'pistol',n:'Coup de sabre de Roger',cd:12,rng:5,d:'Frappe à 5 u sur un groupe ou un commandant.'}]]};
const ENT_TAC=[['fonce','Fonce','Va chercher l\'ennemi jusqu\'à 12 u et lance sa technique plus tôt. Risqué : il peut se retrouver seul.'],
  ['soutien','Soutien','Combat à côté de ses troupes, attaque ce qui approche à 6 u (comportement d\'origine).'],
  ['garde','Garde','Reste collé à ses troupes et ne frappe qu\'au contact (3,5 u) : il protège plus qu\'il ne chasse.']];
const ENT_FORM=[['ligne','Ligne','Front large : beaucoup de soldats frappent à la fois (formation d\'origine).'],['colonne','Colonne','Avance plus vite (+25 %), mais front étroit et flancs exposés.'],
  ['carre','Carré','Aucun dos exposé, encaisse mieux ; avance lentement et frappe moins fort.'],['disperse','Dispersé','Subit moins les tirs et les techniques de zone ; faible en mêlée.']];
function entX(p){const x=typeof opX==='function'?opX(p):null;if(!x)return null;if(!x.ent||typeof x.ent!=='object')x.ent={ch:{},form:'ligne'};if(!x.ent.ch)x.ent.ch={};return x.ent;}
function entCh(p,i){const e=entX(p);if(!e)return {q:0,tac:'soutien'};return e.ch[i]||(e.ch[i]={q:0,tac:'soutien'});}
const entNom=i=>LEGENDS[i]&&LEGENDS[i].s;
function entQ0(n){const H=RT_H[n];if(!H)return null;if(!H.q0)H.q0=H.q;return H.q0;}
function entAttaques(i){const n=entNom(i);const q0=entQ0(n);if(!q0)return [];return [[1,q0]].concat(ENT_ALT[n]||[]);}
/* entraînement : passe au niveau suivant (mêmes seuils d'expérience que les combats) */
function entCout(i){const c=CH[i];return c&&c.lv<5?ENT.cout[c.lv-1]:0;}
function entPourquoi(p,i){const c=CH[i];if(!c||c.own!==p.id)return 'Ce commandant n\'est pas à vous.';if(c.lv>=5)return 'Niveau maximal.';const k=entCout(i);if(p.gold<k)return 'Il faut '+k+' ฿.';return '';}
function entEntrainer(i){const p=players[ME],w=entPourquoi(p,i);if(w){try{toast(w);}catch(_){}return;}const c=CH[i],k=entCout(i);p.gold-=k;c.xp=Math.max(c.xp,XP_T[c.lv-1]);chAddXP(i,0);
  try{recalc(p);}catch(_){}try{addLog(entNom(i)+' s\'entraîne : niveau '+c.lv+'.',p.color,p.id);}catch(_){}entRender();}
function entPor(n){const H=RT_H[n];if(!H)return '';try{return rtPor(H.asset,'garde',.62,96)||'';}catch(_){return '';}}
const entE=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
function entHTML(){
  const p=players[ME];if(!p)return '';const e=entX(p),mine=chActive(chOwnedBy(ME)),x=typeof opX==='function'?opX(p):null;
  let h='<header><h2>LIVRE DE BORD</h2><nav>'+[['eco','฿','Économie'],['leg','♛','Équipage'],['ent','⚔','Entraînement'],['rel','◎','Monde']].map(([k,i,l])=>'<button type="button" data-ent="nav" data-k="'+k+'" class="'+(k==='ent'?'on':'')+'"><span>'+i+'</span> '+l+'</button>').join('')
    +'</nav><small>Échap : retour à la carte</small><button type="button" class="x" data-ent="x" aria-label="Fermer">✕</button></header><div class="ent-c">';
  /* commandants */
  h+='<section class="ent-cmds"><h3>Commandants · '+mine.length+'</h3>';
  if(!mine.length)h+='<p class="ent-n">Aucun commandant pour l\'instant : recrutez-en dans « Commandant ».</p>';
  for(const i of mine){const n=entNom(i),c=CH[i],H=RT_H[n],st=entCh(p,i),why=entPourquoi(p,i),img=entPor(n),A=entAttaques(i);
    h+='<article class="ent-cmd"><div class="ent-por">'+(img?'<img src="'+img+'" alt="">':'<span>♛</span>')+'</div><div class="ent-b"><div class="ent-t"><b>'+entE(n)+'</b><span>Niveau '+c.lv+' / 5</span></div>'
      +'<div class="ent-lv">'+[1,2,3,4,5].map(k=>'<i class="'+(k<=c.lv?'on':'')+'"></i>').join('')+'</div>'
      +(c.lv<5?'<button type="button" class="ent-go" data-ent="lv" data-i="'+i+'"'+(why?' disabled title="'+entE(why)+'"':'')+'>Entraîner · '+entCout(i)+' ฿</button><small class="ent-n">Au combat : PV et attaque +10 % par niveau.</small>':'<small class="ent-ok">Niveau maximal.</small>');
    if(H){h+='<div class="ent-sep">Attaque équipée</div><div class="ent-atk">'+A.map(([lv,q],k)=>{const lock=c.lv<lv;return '<button type="button" data-ent="q" data-i="'+i+'" data-k="'+k+'" class="'+(st.q===k?'on':'')+'"'+(lock?' disabled':'')+' title="'+entE(q.d)+'"><b>'+entE(q.n)+'</b><small>'+(lock?'🔒 niveau '+lv:entE(q.d)+' · recharge '+q.cd+' s')+'</small></button>';}).join('')+'</div>';
      h+='<div class="ent-sep">Tactique au combat</div><div class="ent-tac">'+ENT_TAC.map(([k,l,d])=>'<button type="button" data-ent="tac" data-i="'+i+'" data-k="'+k+'" class="'+(st.tac===k?'on':'')+'" title="'+entE(d)+'">'+l+'</button>').join('')+'</div>'
        +'<small class="ent-n">'+entE((ENT_TAC.find(t=>t[0]===st.tac)||ENT_TAC[1])[2])+'</small>';}
    else h+='<small class="ent-n">Pas encore de planche de combat pour ce personnage : niveau seulement (compte dans les combats calculés).</small>';
    h+='</div></article>';}
  h+='</section><aside class="ent-side">';
  /* formation */
  const f=e?e.form:'ligne';
  h+='<section><h3>Formation des troupes</h3><p class="ent-n">Formation de départ de vos groupes dans les combats sur les îles (vous pouvez toujours la changer pendant le combat).</p><div class="ent-tac ent-form">'
    +ENT_FORM.map(([k,l,d])=>'<button type="button" data-ent="form" data-k="'+k+'" class="'+(f===k?'on':'')+'" title="'+entE(d)+'">'+l+'</button>').join('')+'</div><small class="ent-n">'+entE((ENT_FORM.find(t=>t[0]===f)||ENT_FORM[0])[2])+'</small></section>';
  /* Haki */
  if(x){const row=(k,nm,eff)=>{const r=x.hk[k]|0,why=opHakiReason(p,k),n=r+1;
      return '<div class="ent-hk"><b>'+nm+' · rang '+r+' / 3</b><div class="ent-lv">'+[1,2,3].map(q=>'<i class="'+(q<=r?'on':'')+'"></i>').join('')+'</div><small class="ent-n">'+eff+'</small>'
        +(r<3?'<button type="button" class="ent-go" data-ent="hk" data-k="'+k+'"'+(why?' disabled':'')+'>Rang '+n+' · '+OP.HAKI_S[n-1]+' ◈ + '+OP.HAKI_R[n-1]+' ⚔</button>'+(why?'<small class="ent-n">'+entE(why)+'</small>':''):'<small class="ent-ok">Maîtrise complète.</small>')+'</div>';};
    h+='<section><h3>Haki</h3>'+row('o','Observation','Par rang : défense +4 %, pertes de repli −15 % ; les techniques ennemies perdent 12 % d\'effet.')
      +row('a','Armement','Par rang : attaque +4 %, défense +2 %, champions +5 % ; dès le rang 1, vos troupes touchent les Logia.')+'</section>';}
  h+='<section class="ent-prat"><h3>Combat d\'entraînement</h3><p class="ent-n">Un combat fixe pour préparer les vrais : vos commandants (niveau, attaque équipée, tactique) et votre formation, contre une troupe d\'entraînement'
    +(ENT.adv()?' menée par <b>'+entE(ENT.adv())+'</b> (niveau 2)':'')+', sur '+entE((entIle()||{name:'votre île'}).name)+'. Aucune perte, aucun gain : la partie est en pause pendant le combat.</p>'
    +'<button type="button" class="ent-go ent-big" data-ent="prat"'+(entIle()?'':' disabled')+'>⚔ Lancer le combat d\'entraînement</button></section>';
  h+='</aside></div>';   /* la Diplomatie reste dans la Ville (Capitainerie) */
  return h;}
function entRender(){const el=document.getElementById('op-ent');if(!el||!ENT.open)return;const sc=el.querySelector('.ent-c'),y=sc?sc.scrollTop:0;el.innerHTML=entHTML();const s2=el.querySelector('.ent-c');if(s2)s2.scrollTop=y;}
function entOuvrir(v){let el=document.getElementById('op-ent');
  if(!el){el=document.createElement('div');el.id='op-ent';el.setAttribute('role','dialog');el.setAttribute('aria-label','Entraînement');document.body.appendChild(el);
    el.addEventListener('pointerdown',e=>e.stopPropagation());el.addEventListener('wheel',e=>e.stopPropagation(),{passive:true});
    el.addEventListener('click',e=>{const b=e.target.closest('[data-ent]');if(!b||b.disabled)return;const a=b.dataset.ent,p=players[ME];
      if(a==='x')return entOuvrir(false);
      if(a==='lv')return entEntrainer(+b.dataset.i);
      if(a==='q'){entCh(p,+b.dataset.i).q=+b.dataset.k;return entRender();}
      if(a==='tac'){entCh(p,+b.dataset.i).tac=b.dataset.k;return entRender();}
      if(a==='form'){const E=entX(p);if(E)E.form=b.dataset.k;return entRender();}
      if(a==='hk'){try{cmd({k:'haki',h:b.dataset.k});}catch(_){}return entRender();}
      if(a==='prat'){entOuvrir(false);return entPratique();}
      if(a==='nav'){if(b.dataset.k==='ent')return;entOuvrir(false);try{oplGo(b.dataset.k);}catch(_){}return;}
      if(a==='dip'){entOuvrir(false);try{oplGo('dip');}catch(_){}return;}});
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&ENT.open)entOuvrir(false);});}
  ENT.open=v!==false;el.hidden=!ENT.open;document.body.classList.toggle('op-ent-on',ENT.open);if(ENT.open){try{if(typeof oplClose==='function')oplClose();}catch(_){}try{if(typeof VIL!=='undefined'&&VIL.on)vilClose();}catch(_){}entRender();}}
/* rafraîchit l'écran quand les Berrys changent */
setInterval(()=>{if(ENT.open&&players[ME]){const g=Math.floor(players[ME].gold);if(g!==ENT.g){ENT.g=g;entRender();}}},700);

/* ---------- combat : attaque équipée, tactique, formation ---------- */
/* commandant → personnage : par le champion (combat joué) ou par le nom (combat rejoué de 8f, sans champion) */
function entIdx(h,pid){if(h.c&&h.c.k==='c')return h.c.i;const n=h.hero||h.name;const i=LEGENDS.findIndex(L=>L.s===n);return i>=0&&CH[i]&&CH[i].own===pid?i:-1;}
{const n0=rtNew;rtNew=function(opt){
  const sp=opt&&opt.spec;
  try{for(const n in RT_H){const q0=entQ0(n);if(q0)RT_H[n].q=q0;}   /* chaque combat repart des techniques d'origine */
    if(sp&&sp.camps)for(const C of sp.camps){const p=C.pid>=0?players[C.pid]:null;if(!p)continue;const E=entX(p);if(!E)continue;
      for(const h of C.heroes||[]){const i=entIdx(h,C.pid);if(i<0)continue;if(!h.c&&(h.lv||1)===1&&CH[i].lv>1)h.lv=CH[i].lv;   /* combat rejoué : le niveau du commandant se voit aussi */
        const st=E.ch[i];if(!st||!st.q)continue;const A=entAttaques(i),a=A[st.q];if(a&&CH[i].lv>=a[0])RT_H[h.name].q=a[1];}}}catch(e){console.warn('entraînement (attaques) :',e);}
  const R=n0(opt);
  try{if(R&&R.spec&&R.spec.camps)R.spec.camps.forEach((C,sd)=>{const p=C.pid>=0?players[C.pid]:null;if(!p)return;const E=entX(p);if(!E)return;
    for(const g of R.G){if(g.sd!==sd)continue;if(g.hero){const i=entIdx(g,C.pid);if(i>=0&&E.ch[i])g.tac=E.ch[i].tac||'soutien';}else if(E.form&&E.form!=='ligne')g.form=E.form;}});}catch(e){console.warn('entraînement (tactique) :',e);}
  return R;};}

/* ---------- bouton de la barre du bas ---------- */
try{const k=OPB_BT.findIndex(b=>b[0]==='diplomatie');if(k>=0)OPB_BT[k]=['entrainement','Entraînement','Commandants : niveau, attaques, tactique ; formation des troupes ; Haki'];}catch(_){}
{const a0=opbAct;opbAct=function(k){if(k==='entrainement'){OPBAR.carte=false;entOuvrir(!ENT.open);return;}if(ENT.open)entOuvrir(false);return a0(k);};}
{const t0=typeof opbTick==='function'?opbTick:null;if(t0)opbTick=function(){const r=t0.apply(this,arguments);const b=document.querySelector('#op-actions [data-opa="entrainement"]');if(b)b.classList.toggle('on',ENT.open);return r;};}
{const st=document.createElement('style');const G='#f5c518',INK='#2a1a0c',CARD='background:#17171b;border:1px solid #2c2c33;border-radius:14px';st.textContent=[
  /* même direction que le Livre de bord (86-livre.js) : bandeau de bois, panneau sombre, cartes #17171b, titres jaunes OPBangers, boutons sombres / jaunes */
  '#op-ent{position:fixed;left:60px;right:60px;top:40px;bottom:40px;z-index:60;display:flex;flex-direction:column;color:#fdf6e3;font:500 13px/1.4 Inter,system-ui,sans-serif;border:2px solid #060607;border-radius:18px;background:#101013;box-shadow:inset 0 0 0 1px rgba(245,197,24,.25),0 0 0 100vmax rgba(0,0,0,.55),0 20px 50px rgba(0,0,0,.6)}',
  '#op-ent[hidden]{display:none}',
  '#op-ent header{display:flex;align-items:center;gap:18px;height:60px;flex:none;padding:0 18px;border-radius:16px 16px 0 0;background:linear-gradient(180deg,#704522,#47280f);box-shadow:inset 0 0 0 1px rgba(245,197,24,.45)}',
  '#op-ent header h2{margin:0;font:400 30px/1 "OPBangers",Impact,sans-serif;letter-spacing:1.5px;color:'+G+';-webkit-text-stroke:1.5px '+INK+';paint-order:stroke fill}',
  '#op-ent header nav{display:flex;gap:4px}',
  '#op-ent header nav button{height:40px;padding:0 16px;border-radius:10px;border:1.5px solid rgba(214,166,58,.5);background:#1b1b20;color:#fdf6e3;font:700 13px Inter,system-ui,sans-serif;cursor:pointer}',
  '#op-ent header nav button.on{background:'+G+';color:'+INK+';border:2px solid '+INK+';font-weight:800}',
  '#op-ent header small{margin-left:auto;font:600 12px Inter,system-ui,sans-serif;color:#ffe7a3}',
  '#op-ent header .x{width:38px;height:38px;border-radius:10px;border:2px solid '+INK+';background:#f8ecd0;color:'+INK+';font:800 15px Inter,sans-serif;cursor:pointer}',
  '#op-ent .ent-c{flex:1;overflow:auto;display:grid;grid-template-columns:1fr 340px;gap:14px;padding:16px 18px 18px}',
  '#op-ent h3{margin:0 0 10px;font:400 20px/1 "OPBangers",Impact,sans-serif;letter-spacing:1px;color:'+G+'}',
  '#op-ent .ent-cmds{display:grid;grid-template-columns:repeat(auto-fill,minmax(440px,1fr));gap:14px;align-content:start}','#op-ent .ent-cmds>h3,#op-ent .ent-cmds>.ent-n{grid-column:1/-1;margin-bottom:0}',
  '#op-ent .ent-cmd{display:flex;gap:12px;'+CARD+';padding:14px}',
  '#op-ent .ent-por{flex:none;width:96px;height:118px;display:grid;place-items:end center;background:radial-gradient(circle at 50% 70%,#3a2a18,#141417 75%);border:1.5px solid rgba(214,166,58,.5);border-radius:12px;overflow:hidden}',
  '#op-ent .ent-por img{max-width:100%;max-height:100%}','#op-ent .ent-por span{font-size:40px;place-self:center;color:'+G+'}',
  '#op-ent .ent-b{flex:1;min-width:0}','#op-ent .ent-t{display:flex;align-items:baseline;gap:10px}','#op-ent .ent-t b{font:400 22px/1 "OPBangers",Impact,sans-serif;letter-spacing:.8px;color:#fdf6e3}','#op-ent .ent-t span{color:'+G+';font-weight:800;font-size:11px;text-transform:uppercase;letter-spacing:.06em}',
  '#op-ent .ent-lv{display:flex;gap:4px;margin:7px 0}','#op-ent .ent-lv i{flex:1;max-width:34px;height:8px;border-radius:4px;background:#2a2a31}','#op-ent .ent-lv i.on{background:'+G+'}',
  '#op-ent .ent-sep{margin:11px 0 5px;font:800 11px/1 Inter,system-ui;text-transform:uppercase;letter-spacing:.07em;color:#d6a63a}',
  '#op-ent .ent-atk{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}',
  '#op-ent .ent-atk button{text-align:left;padding:8px 10px;border-radius:10px;border:1.5px solid #34343b;background:#1b1b20;color:#fdf6e3;cursor:pointer}',
  '#op-ent .ent-atk button b{display:block;font:800 13px/1.15 Inter,system-ui}','#op-ent .ent-atk button small{display:block;margin-top:3px;font-size:11px;color:#b9b2a0}',
  '#op-ent .ent-atk button.on small{color:'+INK+'}',
  '#op-ent .ent-tac{display:flex;gap:6px;flex-wrap:wrap}',
  '#op-ent .ent-tac button,#op-ent .ent-go{font:800 12.5px/1.15 Inter,system-ui;padding:8px 14px;border-radius:10px;background:#1b1b20;color:#fdf6e3;border:1.5px solid rgba(214,166,58,.5);cursor:pointer}',
  '#op-ent .ent-go{display:block;margin-top:5px;background:linear-gradient(180deg,#ffe066,#f0a90f);color:'+INK+';border:2px solid '+INK+'}',
  '#op-ent button.on{background:'+G+'!important;color:'+INK+'!important;border:2px solid '+INK+'!important}','#op-ent button[disabled]{opacity:.4;cursor:not-allowed}',
  '#op-ent .ent-n{display:block;color:#b9b2a0;font-size:12px;margin-top:5px}','#op-ent .ent-n b{color:#fdf6e3}','#op-ent .ent-ok{display:block;color:#5fd27a;font-weight:800;margin-top:5px}',
  '#op-ent .ent-side{display:flex;flex-direction:column;gap:14px}','#op-ent .ent-side section{'+CARD+';padding:14px}','#op-ent .ent-prat{order:-1}',
  '#op-ent .ent-big{width:100%;margin-top:10px;font-size:15px!important;padding:12px!important;box-shadow:0 3px 0 #8e1414}',
  '#op-ent .ent-hk{margin:6px 0 12px}','#op-ent .ent-hk>b{color:#fdf6e3}',
  '@media (max-width:1100px){#op-ent{left:12px;right:12px}#op-ent .ent-c{grid-template-columns:1fr}#op-ent header small{display:none}}',
  '@media (max-width:700px){#op-ent .ent-cmds{grid-template-columns:1fr}#op-ent .ent-atk{grid-template-columns:1fr}#op-ent header nav button{padding:0 8px}}',
  'body.rtrun #op-ent,body.tacrun #op-ent{display:none}'].join('\n');document.head.appendChild(st);}
/* ---------- combat d'entraînement : bataille fixe de démonstration (aucune conséquence sur la partie) ---------- */
function entIle(){try{const s=ui.sel>=0?terrs[ui.sel]:null;if(s&&s.owner===ME&&(s.nb||[]).length)return s;}catch(_){}const m=terrs.filter(t=>t.owner===ME&&(t.nb||[]).length);return m.find(t=>t.capital)||m[0]||null;}
ENT.fac=()=>{try{return rtFac(ME);}catch(_){return 'pirate';}};
ENT.adv=()=>{const ef=ENT.fac()==='marine'?'pirate':'marine',own=new Set(chOwnedBy(ME).map(i=>LEGENDS[i].s));
  return Object.keys(RT_H).find(n=>RT_H[n].camp===(ef==='marine'?'Marine':'Pirates')&&!own.has(n)&&trpCmdIn(n,ef)&&!/Roger|Barbe Blanche|Kaido|Big Mom|Akainu|Sengoku|Shanks|Mihawk|Garp|Rayleigh|Katakuri/.test(n))||null;};
function entSpec(){const t=entIle();if(!t)return null;const f=terrs[t.nb[0]],fac=ENT.fac(),ef=fac==='marine'?'pirate':'marine',p=players[ME];
  const heroes=chActive(chOwnedBy(ME)).filter(i=>!CH[i].hurt).map(i=>({name:LEGENDS[i].s,lv:CH[i].lv||1,c:{k:'c',i},key:'ent:'+i})).filter(h=>RT_H[h.name]&&trpCmdIn(h.name,fac));
  const adv=ENT.adv();
  return {demo:true,entr:true,t,f,stance:0,camps:[{pid:ME,fac,name:p.name,u:{guerrier:36,archer:12,elite:6},heroes},
    {pid:-1,fac:ef,name:'Troupe d\'entraînement',u:{guerrier:40,lancier:8,archer:12},heroes:adv?[{name:adv,lv:2,key:'ent:adv'}]:[]}]};}
function entPratique(){const sp=entSpec();if(!sp){try{toast('Il faut une île à vous pour s\'entraîner.');}catch(_){}return;}ENT.prat=true;rtStart({spec:sp,side:0});}
/* « Rejouer » relance le même entraînement ; quitter le combat termine le mode */
{const s0=rtStart;rtStart=function(opt){opt=opt||{};if(!opt.spec&&ENT.prat){const sp=entSpec();if(sp)opt=Object.assign({},opt,{spec:sp});}return s0(opt);};}
{const q0=rtStop;rtStop=function(){ENT.prat=false;return q0.apply(this,arguments);};}

/* ---------- Livre de bord : « Entraînement » à la place de « Diplomatie » dans l'en-tête ---------- */
try{const k=OPL_NAV.findIndex(n=>n[0]==='dip');if(k>=0)OPL_NAV[k]=['ent','⚔','Entraînement',[]];}catch(_){}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#op-livre-h [data-opl="ent"],#op-livre-nav [data-opl="ent"]');if(!b)return;e.stopPropagation();e.preventDefault();entOuvrir(true);},true);
window.__ENT=ENT;
