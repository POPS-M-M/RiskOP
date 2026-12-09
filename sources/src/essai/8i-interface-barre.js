/* ---------- interface « carte d'abord » (09/12/2026, d'après l'image de référence de l'utilisateur) ----------
   Constat en jouant (écran 1024×768) : la carte n'occupait qu'un tiers de l'écran (bandeau en pile en haut à gauche, panneau de l'île
   toujours ouvert à droite, panneau de la Course, quatre boutons d'essai par-dessus le panneau). L'image de référence montre l'inverse :
   la carte partout, une barre fine de ressources en haut, une barre d'actions en bas au centre avec « Fin du tour » au bout, et la fiche
   de l'île seulement quand on la demande.
   Ce module ne retire rien : mêmes boutons, mêmes identifiants, mêmes actions ; il les range autrement.
   - barre du haut sur toute la largeur, sur une ligne : marque, ressources, vitesse, menu ;
   - barre d'actions en bas au centre : Ville, Économie, Équipage, Diplomatie, Monde… puis « Fin de tour » ;
   - panneau de l'île fermé au début de la partie (la petite fiche apparaît au clic sur une île, « Fiche de l'île » l'ouvre) ;
   - boutons d'essai (Carte, Style, Animations, Graphismes) rangés dans « ☰ Menu », section Essais ;
   - petite fiche de l'île au-dessus de la mini-carte, zoom à droite.
   localStorage rk-ui2=0 : disposition précédente. */
const OPBAR={on:(()=>{try{return localStorage.getItem('rk-ui2')!=='0';}catch(_){return true;}})(),home:new Map()};
try{if(typeof OPM!=='undefined'&&OPM[4]&&OPBAR.on)for(const id of ['ld-btn','toon-btn','ult-btn','mvt-btn','rt-mode-w'])if(!OPM[4][1].includes(id)&&!OPM[0][1].includes(id))OPM[4][1].push(id);}catch(_){}
function opbBarre(){let b=document.getElementById('op-barre');if(!b){b=document.createElement('div');b.id='op-barre';b.setAttribute('role','toolbar');b.setAttribute('aria-label','Actions');
  b.innerHTML='<div class="opb-act"></div><div class="opb-fin"></div>';b.addEventListener('pointerdown',e=>e.stopPropagation());document.body.appendChild(b);}return b;}
function opbRanger(){
  const on=OPBAR.on&&typeof OPUI!=='undefined'&&OPUI.on&&document.body&&!document.body.classList.contains('rtrun');
  document.body.classList.toggle('opb-attente',!!on&&!started);
  document.body.classList.toggle('op-img',!!on);
  const b=opbBarre(),nav=document.getElementById('op-livre-nav'),fin=document.getElementById('b-end');
  for(const [e,box] of [[nav,b.querySelector('.opb-act')],[fin,b.querySelector('.opb-fin')]]){if(!e)continue;
    if(on&&e.parentNode!==box){OPBAR.home.set(e,{p:e.parentNode,n:e.nextSibling});box.appendChild(e);}
    else if(!on&&e.parentNode===box){const h=OPBAR.home.get(e);if(h)h.p.insertBefore(e,h.n&&h.n.parentNode===h.p?h.n:null);}}
  b.hidden=!on;}
setInterval(()=>{try{opbRanger();}catch(e){console.warn('barre d\'actions :',e);}},500);
/* panneau de l'île fermé au lancement d'une partie : la carte d'abord */
{const ng=newGame;newGame=function(){const r=ng.apply(this,arguments);try{if(OPBAR.on&&typeof opuiSide==='function')opuiSide(false);}catch(_){}return r;};}
{const st=document.createElement('style');const I='body.op-ui.op-img';st.textContent=[
  /* barre du haut : une ligne sur toute la largeur */
  I+' .app{padding:0 12px 0 10px!important}',
  I+' .hud{position:fixed!important;left:0;right:0;top:0;display:flex!important;flex-direction:row!important;align-items:center!important;flex-wrap:nowrap!important;gap:12px!important;padding:5px 14px!important;border-radius:0 0 14px 14px!important;min-height:0!important;z-index:40}',
  I+' .hud .brand{flex:none}',I+' .hud .res{flex:1 1 auto;display:flex!important;flex-wrap:nowrap!important;gap:6px!important;overflow:hidden}',
  I+' .hud .ctl{flex:none;display:flex!important;align-items:center;gap:8px;margin:0!important}',
  I+' #players{margin-top:58px!important}',
  /* barre d'actions en bas au centre, « Fin de tour » au bout */
  '#op-barre{display:none}',
  I+' #op-barre{display:flex;position:fixed;left:50%;bottom:0;transform:translateX(-50%);z-index:45;align-items:flex-end;gap:12px;padding:8px 12px 8px 14px;'
   +'background:linear-gradient(180deg,#6b4220,#4a2a12 55%,#3a2110);border:2px solid #2a1a0c;border-bottom:0;border-radius:16px 16px 0 0;box-shadow:inset 0 2px 0 rgba(255,220,150,.25),0 -6px 18px rgba(0,0,0,.5)}',
  I+' #op-barre[hidden]{display:none}',
  I+' #op-barre .opb-act #op-livre-nav{display:flex!important;gap:6px;position:static!important;margin:0!important}',
  I+' #op-barre #op-livre-nav button{display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-width:78px;height:62px;padding:4px 8px!important;font:800 12px/1.1 system-ui,sans-serif!important;'
   +'background:linear-gradient(180deg,#fff6df,#ead197)!important;color:#2a1a0c!important;border:2px solid #2a1a0c!important;border-radius:12px!important;box-shadow:inset 0 -3px 0 rgba(160,110,30,.3),0 3px 0 rgba(0,0,0,.45)!important}',
  I+' #op-barre #op-livre-nav button span{font-size:22px;line-height:1}',
  I+' #op-barre #op-livre-nav button:hover{background:linear-gradient(180deg,#ffe066,#f0b21a)!important}',
  I+' #op-barre #op-livre-nav button.on{background:linear-gradient(180deg,#ffe066,#f0a90f)!important;box-shadow:0 0 0 2px #d62828,0 3px 0 rgba(0,0,0,.45)!important}',
  I+' #op-barre .opb-fin #b-end{position:static!important;inset:auto!important;transform:none!important;margin:0 0 0 6px!important;height:62px;font-size:26px!important;padding:8px 22px 6px!important}',
  I+' #op-barre .opb-fin #b-end[hidden],'+I+' #op-barre .opb-fin #b-end[style*="none"]{display:none}',
  /* petite fiche de l'île au-dessus de la mini-carte ; mini-carte en bas à gauche ; zoom à droite au milieu */
  I+' #selcard{left:10px!important;right:auto!important;bottom:166px!important;top:auto!important;max-width:330px}',
  I+' #minibox{left:10px!important;bottom:10px!important}',
  I+' .zoomctl{bottom:auto!important;top:46%!important}',
  /* la Course reste à gauche sous les bandeaux, sans descendre sur la fiche */
  I+' #cs-hud{max-height:calc(100vh - var(--opui-top,214px) - 330px)!important;width:280px}',
  /* combats : la barre se range */
  'body.rtrun #op-barre,body.tacrun #op-barre{display:none!important}'
].join('\n');document.head.appendChild(st);}
/* ---------- petite fiche : les ordres de l'île sans ouvrir le panneau ----------
   Constat en jouant : avec le panneau fermé, Fortifier, Recruter et le choix 25/50/75/100 % n'étaient plus visibles
   (ils vivent dans le panneau de droite). On les recopie dans la petite fiche : chaque bouton clique le vrai bouton du panneau,
   donc mêmes règles, mêmes coûts, mêmes refus. */
function opbSideBtns(){const s=document.getElementById('side');if(!s)return [];
  const L=[];for(const b of s.querySelectorAll('[data-act="fort"],.mqrec .mqu [data-act="recruit"],[data-act="pct"]')){
    if(b.closest('.mqf'))continue;const a=b.dataset.act;let lab=b.textContent.trim();
    if(a==='recruit'){const u=b.closest('.mqu'),n=u&&u.querySelector('b');lab=(n?n.textContent.trim()+' ':'')+lab;}
    if(a==='fort')lab='Fortifier '+lab.replace(/^\S*\s*/,'').replace(/^Fortifier\s*·\s*/,'');
    L.push({a,v:b.dataset.v,lab,dis:b.disabled,on:b.classList.contains('on'),tip:b.title||''});}
  return L;}
function opbFiche(){
  const el=document.getElementById('selcard');if(!el)return;let q=el.querySelector('.opq');
  const t=(typeof ui!=='undefined'&&ui.sel>=0&&started&&!over)?terrs[ui.sel]:null;
  if(!document.body.classList.contains('op-img')||el.hidden||!t||t.owner!==ME){if(q)q.remove();opbPlace(null);return;}
  if(document.body.classList.contains('op-side-off')&&ui.tab!=='army'){ui.tab='army';try{renderPanel(true);}catch(_){}}
  const L=opbSideBtns();if(!L.length){if(q)q.remove();opbPlace(t);return;}
  const bt=(o,i)=>'<button type="button" data-opq="'+i+'"'+(o.dis?' disabled':'')+' class="'+(o.on?'on':'')+'"'+(o.tip?' title="'+o.tip.replace(/"/g,'&quot;')+'"':'')+'>'+o.lab+'</button>';
  const g=k=>L.map((o,i)=>[o,i]).filter(([o])=>k(o.a)).map(([o,i])=>bt(o,i)).join('');
  const h='<div class="opq-r">'+g(a=>a==='recruit')+g(a=>a==='fort')+'</div>'
    +'<div class="opq-l">Envoyer</div><div class="opq-r opq-pct">'+g(a=>a==='pct')+'</div>'
    +'<div class="opq-h">puis cliquez une île voisine</div>';
  if(!q){q=document.createElement('div');q.className='opq';el.insertBefore(q,el.querySelector('.go'));}
  if(q.__h!==h){q.innerHTML=h;q.__h=h;q.__L=L;}
  opbPlace(t);}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#selcard [data-opq]');if(!b)return;
  e.stopPropagation();const q=b.closest('.opq'),o=q&&q.__L&&q.__L[+b.dataset.opq];if(!o)return;
  const s=document.getElementById('side'),src=s&&s.querySelector('[data-act="'+o.a+'"][data-v="'+o.v+'"]');if(src&&!src.disabled)src.click();
  setTimeout(()=>{try{opbFiche();}catch(_){}},60);},true);
/* la petite fiche ne cache plus l'île choisie : si l'île tombe dessous, la fiche passe à droite */
function opbPlace(t){const B=document.body;if(!t||!W3.act||typeof w3Proj!=='function'){B.classList.remove('opb-dr');return;}
  const el=document.getElementById('selcard'),cv=W3.cv||canvas;if(!el||!cv||!canvas.width)return;
  const p=w3Proj(t.x,t.y,2);if(!p){B.classList.remove('opb-dr');return;}
  const r=cv.getBoundingClientRect(),x=r.left+p.sx*r.width/canvas.width,y=r.top+p.sy*r.height/canvas.height,h=el.offsetHeight||130;
  const L={x0:0,x1:10+340+40,y0:innerHeight-166-h-40,y1:innerHeight-120};
  B.classList.toggle('opb-dr',x>L.x0&&x<L.x1&&y>L.y0&&y<L.y1);}
setInterval(()=>{try{opbFiche();}catch(e){console.warn('fiche rapide :',e);}},250);
{const st=document.createElement('style');const I='body.op-ui.op-img';st.textContent=[
  I+'.opb-attente #op-barre{display:none!important}',
  I+'.opb-dr #selcard{left:auto!important;right:64px!important}',
  I+' #selcard .opq{display:grid;gap:4px;margin:2px 0 2px}',
  I+' #selcard .opq-r{display:flex;flex-wrap:wrap;gap:5px}',
  I+' #selcard .opq-l{font:800 11px/1 system-ui,sans-serif;text-transform:uppercase;letter-spacing:.06em;color:#8e5b00!important;margin-top:2px}',
  I+' #selcard .opq-h{font-size:11px;color:#6b5330!important}',
  I+' #selcard .opq button{font:700 12px/1.15 system-ui,sans-serif;padding:5px 9px}',
  I+' #selcard .opq button.on{background:linear-gradient(180deg,#ffe066,#f0a90f)!important;color:#2a1a0c!important}',
  I+' #selcard .opq button[disabled]{opacity:.45;cursor:not-allowed}',
  I+' #selcard .opq-pct button{flex:1}',
  I+' #op-barre .opb-fin #b-end{white-space:nowrap;font-size:22px!important;min-width:218px;justify-content:center;text-align:center}',
  /* vue de la ville (« Ville ») : sa barre et son aide remontent au-dessus de la barre d'actions */
  I+'.vil #vil .vil-bar,'+I+'.vil #vil .vil-aide{bottom:96px!important}',
  /* combat : l'onglet « île » du bord droit se range aussi */
  'body.rtrun #b-side,body.tacrun #b-side{display:none!important}'
].join('\n');document.head.appendChild(st);}
window.__OPB=OPBAR;
