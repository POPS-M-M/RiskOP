/* ---------- écran d'accueil (09/12/2026) ----------
   Demande de l'utilisateur : corriger le démarrage (voile décalé : ressources et mini-carte visibles par-dessus) et rendre l'accueil plus accueillant.
   Cause : l'accueil gardait le cadrage de l'ancienne interface (haut à 150 px, 370 px réservés à droite pour un panneau fermé) ; la nouvelle
   barre (8i) laissait aussi passer les ressources et la mini-carte. Ici, tant qu'aucune partie n'est lancée : plein écran, carte floutée derrière,
   carte d'accueil en deux colonnes (présentation et réglages | sièges), bandeau de personnages des planches, grand bouton de départ.
   Rien n'est retiré : mêmes boutons, mêmes identifiants, mêmes réglages. Couleurs et mise en page : [I]. */
const ACC={por:[['cmd_luffy','Luffy'],['cmd_garp','Garp'],['cmd_shanks','Shanks'],['cmd_zoro','Zoro'],['cmd_nami','Nami'],['cmd_akainu','Akainu']],t:0};
function accDeco(){
  const I=document.querySelector('#overlay .cs-intro');if(!I)return;
  if(!I.querySelector('.acc-band')){const b=document.createElement('div');b.className='acc-band';b.setAttribute('aria-hidden','true');
    b.innerHTML=ACC.por.map(([a,n])=>'<span data-a="'+a+'" title="'+n+'"></span>').join('');const h=I.querySelector('h2');if(h)h.after(b);
    const go=I.querySelector('#o-go');if(go&&!I.querySelector('.acc-go')){const row=go.parentElement;row.classList.add('acc-go');}}
  /* portraits : images des planches, chargées à la demande */
  for(const s of I.querySelectorAll('.acc-band span:not(.ok)')){let u='';try{u=typeof rtPor==='function'&&TRP_DATA[s.dataset.a]?rtPor(s.dataset.a,'garde|cri',1,150):'';}catch(_){}
    if(u){s.style.backgroundImage='url('+u+')';s.classList.add('ok');}}
  for(const c of I.querySelectorAll('.crew[data-seat]')){c.dataset.fac=c.dataset.seat==='marine'?'m':c.dataset.seat==='revo'?'r':'p';
    const b=c.querySelector('b');if(b&&!b.dataset.acc){b.dataset.acc='1';b.textContent=b.textContent.replace(/^[^\p{L}]+/u,'');}}   /* l'emblème passe dans la pastille de couleur */
}
setInterval(()=>{if(document.body.classList.contains('opb-attente'))accDeco();},400);
{const st=document.createElement('style');const A='body.op-ui.opb-attente';st.textContent=[
  /* démarrage : rien ne dépasse du voile */
  A+' .hud,'+A+' #minibox,'+A+' .minibox,'+A+' .zoomc,'+A+' #zoomc,'+A+' .zoom,'+A+' #cs-hud,'+A+' #players{visibility:hidden!important}',
  A+' #overlay{position:fixed!important;inset:0!important;top:0!important;right:0!important;z-index:80!important;display:flex;align-items:center;justify-content:center;padding:18px;'
    +'background:radial-gradient(ellipse at 50% 40%,rgba(8,16,32,.35),rgba(4,8,16,.86) 75%)!important;backdrop-filter:blur(3px) saturate(1.1)}',
  A+' #overlay .cs-intro{width:min(1120px,100%)!important;max-width:none!important;max-height:calc(100vh - 36px);overflow:auto;margin:0!important;display:grid;grid-template-columns:1.05fr 1fr;column-gap:26px;row-gap:6px;padding:22px 26px 0!important;'
    +'background:linear-gradient(180deg,#fff3d6,#efd3a0)!important;color:#2a1a0c!important;border:4px solid #2a1a0c!important;border-radius:20px!important;box-shadow:inset 0 0 0 3px #c99a4a,0 0 0 3px rgba(245,197,24,.5),0 24px 60px rgba(0,0,0,.6)!important}',
  A+' #overlay .cs-intro>*{grid-column:1}',
  A+' #overlay .cs-intro>h2,'+A+' #overlay .cs-intro>.acc-band,'+A+' #overlay .cs-intro>.acc-go{grid-column:1/-1}',
  A+' #overlay .cs-intro>h3,'+A+' #overlay .cs-intro>.crews{grid-column:2}',
  A+' #overlay .cs-intro>h3{grid-row:3;align-self:start;margin:4px 0 0}',A+' #overlay .cs-intro>.crews{grid-row:3/span 6;align-self:start;margin-top:30px}',
  A+' #overlay h2{text-align:center;font-size:clamp(30px,4.2vw,50px)!important;margin:0 0 4px!important}',
  A+' #overlay .lead{font-size:15px;color:#3a2614!important;margin:4px 0 6px}',
  A+' #overlay details.rules{background:rgba(255,250,235,.6);border:2px solid rgba(58,33,16,.35);border-radius:12px;padding:6px 10px;color:#3a2614}',
  A+' #overlay details.rules summary{cursor:pointer;font-weight:800;color:#7a4a00}',A+' #overlay details.rules li{margin:4px 0;font-size:13px}',
  A+' #overlay .note,'+A+' #overlay .op-rip small{color:#6b5330!important}',A+' #overlay .op-rip{color:#2a1a0c}',
  A+' #overlay .row label{color:#7a4a00!important;font-weight:800;font-size:11px;letter-spacing:.06em;text-transform:uppercase}',
  A+' #overlay select,'+A+' #overlay input[type=number]{background:#fffaf0!important;color:#2a1a0c!important;border:2px solid #3a2110!important;border-radius:9px!important;padding:6px 8px;font-weight:700}',
  A+' #overlay h3{color:#2a1a0c!important;-webkit-text-stroke:0}',
  /* bandeau de personnages */
  A+' .acc-band{display:flex;justify-content:center;align-items:flex-end;gap:4px;height:118px;margin:0 0 6px;border-radius:14px;overflow:hidden;'
    +'background:linear-gradient(180deg,#7fd3f0 0%,#bfeaf7 55%,#f5d58a 56%,#e9b864 100%);border:3px solid #2a1a0c;box-shadow:inset 0 -10px 0 rgba(0,0,0,.08)}',
  A+' .acc-band span{width:96px;height:112px;background:no-repeat center bottom/contain;filter:drop-shadow(0 3px 0 rgba(0,0,0,.25))}',
  /* sièges : couleurs de camp */
  A+' #overlay .crews{display:grid!important;grid-template-columns:1fr 1fr;gap:9px}',
  A+' #overlay .crew{position:relative;text-align:left;padding:10px 12px 10px 54px!important;min-height:86px;border-width:2.5px!important;transition:transform .12s}',
  A+' #overlay .crew:hover{transform:translateY(-2px)}',
  A+' #overlay .crew::before{content:"";position:absolute;left:9px;top:12px;width:36px;height:36px;border-radius:50%;border:2.5px solid #2a1a0c;background:var(--fc,#d62828);box-shadow:inset 0 -4px 0 rgba(0,0,0,.25);display:grid;place-items:center;color:#fff;font-size:19px;line-height:1}',
  A+' #overlay .crew[data-fac=m]::before{content:"⚓"}',A+' #overlay .crew[data-fac=r]::before{content:"✊"}',A+' #overlay .crew[data-fac=p]::before{content:"☠"}',
  A+' #overlay .crew[data-fac=m]{--fc:#2f74c8}',A+' #overlay .crew[data-fac=r]{--fc:#2e8b57}',A+' #overlay .crew[data-fac=p]{--fc:#d62828}',
  A+' #overlay .crew b{display:block;font:400 18px/1.05 var(--f-display,system-ui)!important;letter-spacing:.5px;margin-bottom:3px}',
  A+' #overlay .crew[data-seat=pc]{grid-column:1/-1}',
  /* départ */
  A+' #overlay .acc-go{position:sticky;bottom:0;display:flex;justify-content:center;gap:12px;margin:10px -26px 0!important;padding:12px 26px 16px;background:linear-gradient(180deg,rgba(239,211,160,0),#efd3a0 30%);border-radius:0 0 16px 16px}',
  A+' #overlay #o-go{font-size:30px!important;padding:14px 46px 12px!important;box-shadow:0 5px 0 #8e1414,0 6px 0 #2a1a0c,0 12px 22px rgba(0,0,0,.35)!important}',
  A+' #overlay .acc-go .btn:not(.primary){align-self:center;background:#2a1a0c!important;color:#fff6df!important;border:2px solid #2a1a0c!important;border-radius:10px!important;padding:10px 16px!important;font-weight:800}',
  '@media (max-width:960px){'+A+' #overlay .cs-intro{grid-template-columns:1fr}'+A+' #overlay .cs-intro>.crews{margin-top:0}'+A+' #overlay .cs-intro>*{grid-column:1!important;grid-row:auto!important}'+A+' .acc-band span{width:64px}}'].join('\n');document.head.appendChild(st);}
