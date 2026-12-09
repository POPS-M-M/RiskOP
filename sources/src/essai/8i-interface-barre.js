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
window.__OPB=OPBAR;
