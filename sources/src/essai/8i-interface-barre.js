/* ---------- interface d'après l'image de référence de l'utilisateur (09/12/2026, refonte complète) ----------
   L'image : la carte partout ; en haut à gauche l'emblème du camp, son nom et l'île, les ressources dessous et une barre de progression ;
   en haut à droite « Tour » + pause / vitesse ; à droite un panneau « Informations » de l'île (contrôle, garnison, état) ; en bas à gauche
   la mini-carte encadrée de bois avec une rose des vents ; en bas une rangée de grands boutons illustrés (Ville, Armée, Commandant, Carte,
   Diplomatie) et, à part, « Fin du tour » avec un sablier. Les icônes sont modélisées et rendues dans Blender (art/scripts/ui_icones.py).
   Ce module ne retire rien : les anciens boutons existent toujours (cachés), les nouveaux les cliquent ; mêmes règles, mêmes coûts.
   - Économie : clic sur les ressources ; Monde et Journal : dans le Livre de bord (en-tête) ; Course et camps : bouton « Carte ».
   localStorage rk-ui2=0 : disposition précédente. Couleurs, tailles : [I]. */
const OPBAR={on:(()=>{try{return localStorage.getItem('rk-ui2')!=='0';}catch(_){return true;}})(),carte:false};
try{if(typeof OPM!=='undefined'&&OPM[4]&&OPBAR.on)for(const id of ['ld-btn','toon-btn','ult-btn','mvt-btn','rt-mode-w'])if(!OPM[4][1].includes(id)&&!OPM[0][1].includes(id))OPM[4][1].push(id);}catch(_){}
const OPB_BT=[['ville','Ville','Ville de l\'île choisie (ou de votre capitale)'],['armee','Armée','Fiche militaire de l\'île : troupes, recrutement, envois'],
  ['commandant','Commandant','Équipage : commandants et état-major'],['carte','Carte','Vue d\'ensemble : toute la carte, la Course et les camps'],['diplomatie','Diplomatie','Relations avec les autres camps']];
function opbIco(k){try{return (typeof OPICO!=='undefined'&&OPICO[k])||'';}catch(_){return '';}}
function opbNav(sel){const n=document.getElementById('op-livre-nav');return n&&n.querySelector(sel);}
function opbCamp(){const p=players[ME];if(!p)return {n:'',c:'#888',g:'☠'};const n=p.name==='Votre camp'&&typeof CREWS!=='undefined'?CREWS[p.crew||0].n:p.name;
  return {n,c:p.color,g:/marine/i.test(n)?'⚓':/révolution/i.test(n)?'✊':'☠'};}
function opbBuild(){
  if(document.getElementById('op-actions'))return;
  const camp=document.createElement('div');camp.id='op-camp';camp.innerHTML='<div class="opc-emb"><span></span></div><div class="opc-ban"><b></b><small></small></div>';document.body.appendChild(camp);
  camp.addEventListener('click',()=>{const b=opbNav('[data-opl="eco"]');if(b)b.click();});camp.title='Économie de votre camp';
  const tour=document.createElement('div');tour.id='op-tour';tour.innerHTML='<b></b>';
  const ctl=document.querySelector('.hud .ctl');if(ctl)ctl.insertBefore(tour,ctl.firstChild);
  const inf=document.createElement('aside');inf.id='op-info';inf.setAttribute('aria-live','polite');document.body.appendChild(inf);
  inf.addEventListener('pointerdown',e=>e.stopPropagation());
  const bar=document.createElement('nav');bar.id='op-actions';bar.setAttribute('aria-label','Actions');
  bar.innerHTML='<div class="opa-row">'+OPB_BT.map(([k,l,t])=>'<button type="button" class="opa-b" data-opa="'+k+'" title="'+t+'"><i style="background-image:url('+opbIco(k)+')"></i><span>'+l+'</span></button>').join('')+'</div>'
    +'<div class="opa-fin" title="Terminer vos ordres : les camps jouent ensemble"><i style="background-image:url('+opbIco('fin')+')"></i><div class="opa-fin-l"></div></div>';
  bar.addEventListener('pointerdown',e=>e.stopPropagation());document.body.appendChild(bar);
  const fin=document.getElementById('b-end');if(fin){OPBAR.home={p:fin.parentNode,n:fin.nextSibling};}if(fin)bar.querySelector('.opa-fin-l').appendChild(fin);
  bar.querySelector('.opa-fin').addEventListener('click',e=>{const f=document.getElementById('b-end');if(f&&e.target!==f&&!f.contains(e.target)&&!f.disabled)f.click();});
  bar.addEventListener('click',e=>{const b=e.target.closest('[data-opa]');if(!b)return;opbAct(b.dataset.opa);});
  const bou=document.createElement('div');bou.id='op-boussole';bou.setAttribute('aria-hidden','true');
  bou.innerHTML='<svg viewBox="-50 -50 100 100"><circle r="30" fill="none" stroke="#3a2110" stroke-width="3"/><circle r="30" fill="none" stroke="#e7c27a" stroke-width="1.2"/>'
    +'<path d="M0-44L7-7L44 0L7 7L0 44L-7 7L-44 0L-7-7Z" fill="#f2d79a" stroke="#3a2110" stroke-width="2.2" stroke-linejoin="round"/>'
    +'<path d="M0-44L7-7L0 0Z M44 0L7 7L0 0Z M0 44L-7 7L0 0Z M-44 0L-7-7L0 0Z" fill="#b8862f"/><circle r="5" fill="#d62828" stroke="#3a2110" stroke-width="2"/>'
    +'<g font-family="system-ui" font-weight="800" font-size="12" fill="#fff6df" stroke="#2a1a0c" stroke-width="3" paint-order="stroke" text-anchor="middle"><text y="-34" dy="-6">N</text><text y="49">S</text><text x="44" dx="8" y="4">E</text><text x="-44" dx="-8" y="4">O</text></g></svg>';
  document.body.appendChild(bou);
}
function opbAct(k){
  if(k!=='carte')OPBAR.carte=false;
  if(k==='ville'){const b=opbNav('[data-vilgo]');if(b)b.click();return;}
  if(k==='commandant'){const b=opbNav('[data-opl="leg"]');if(b)b.click();return;}
  if(k==='diplomatie'){const b=opbNav('[data-opl="dip"]');if(b)b.click();return;}
  if(k==='carte'){OPBAR.carte=!OPBAR.carte;if(OPBAR.carte){try{if(typeof VIL!=='undefined'&&VIL.on)vilClose();}catch(_){}const z=document.getElementById('z-reset');if(z)z.click();}opbTick();return;}
  if(k==='armee'){try{if(typeof VIL!=='undefined'&&VIL.on)vilClose();}catch(_){}
    if(!(ui.sel>=0&&terrs[ui.sel]&&terrs[ui.sel].owner===ME)){const c=typeof vilCap==='function'?vilCap():null;if(c){ui.sel=c.id;try{centerOn(c.id);}catch(_){}}}
    const open=!document.body.classList.contains('op-side-off');
    if(open&&ui.tab==='army'){if(typeof opuiSide==='function')opuiSide(false);}
    else{ui.tab='army';try{renderPanel(true);}catch(_){}if(typeof opuiSide==='function')opuiSide(true);}
    dirty=true;}
}
/* ordres de l'île : copies des vrais boutons du panneau (#side), qui restent la seule façon d'agir */
function opbSideBtns(){const s=document.getElementById('side');if(!s)return [];
  const L=[];for(const b of s.querySelectorAll('[data-act="fort"],.mqrec .mqu [data-act="recruit"],[data-act="pct"]')){
    if(b.closest('.mqf'))continue;const a=b.dataset.act;let lab=b.textContent.trim();
    if(a==='recruit'){const u=b.closest('.mqu'),n=u&&u.querySelector('b');lab=(n?n.textContent.trim()+' ':'')+lab;}
    if(a==='fort')lab='Fortifier '+lab.replace(/^\S*\s*/,'').replace(/^Fortifier\s*·\s*/,'');
    L.push({a,v:b.dataset.v,lab,dis:b.disabled,on:b.classList.contains('on'),tip:b.title||''});}
  return L;}
const opbEsc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
function opbEtat(t){
  if(bossAlive(t))return ['☠','Gardée par un boss','#d62828'];
  if(armies.some(a=>a.to===t.id&&a.owner!==t.owner))return ['⚠','Menacée : troupes en approche','#d9822b'];
  if(t.fo>time)return ['🛡','Fortifiée ('+Math.ceil(t.fo-time)+' s)','#3a7bd5'];
  if(t.owner<0)return ['○','Neutre','#8d8672'];
  return ['✔','Stable','#2f9e44'];}
function opbInfo(){
  const el=document.getElementById('op-info');if(!el)return;
  const sel=ui.sel>=0&&terrs[ui.sel]?terrs[ui.sel]:null,t=sel||(typeof vilCap==='function'?vilCap():null);
  if(!t||!started||over){el.hidden=true;return;}el.hidden=false;
  const own=t.owner>=0?players[t.owner]:null,on=own?(own.name==='Votre camp'?CREWS[own.crew||0].n:own.name):'Neutre',[ei,et,ec]=opbEtat(t);
  const R=typeof regs!=='undefined'?regs.find(r=>r.ids.includes(t.id)):null,mine=t.owner===ME;
  let h='<div class="opi-h"><span class="opi-i">i</span><b>Informations</b>'+(sel?'<button type="button" class="opi-x" data-opi="x" aria-label="Désélectionner">✕</button>':'')+'</div>'
    +'<div class="opi-nm" style="--c:'+(own?own.color:'#8d8672')+'">'+opbEsc(t.name)+(t.capital?' <em>capitale</em>':'')+'</div>'
    +'<div class="opi-l"><span class="opi-ic" style="background:'+(own?own.color:'#8d8672')+'">⚑</span><span>Contrôle : <b>'+opbEsc(on)+'</b></span></div>'
    +'<div class="opi-l"><span class="opi-ic">⚔</span><span>Garnison : <b>'+Math.floor(tr(t))+'</b></span></div>'
    +'<div class="opi-l"><span class="opi-ic" style="background:'+ec+'">'+ei+'</span><span>État : <b>'+et+'</b></span></div>'
    +'<div class="opi-l opi-s"><span>'+(TYPES[t.type]?TYPES[t.type].n:'')+(R?' · '+R.n:'')+(t.city?' · ville '+t.city.lvl:'')+'</span></div>';
  let L=[];
  if(sel&&mine&&ui.tab==='army')L=opbSideBtns();
  const bt=(o,i)=>'<button type="button" data-opq="'+i+'"'+(o.dis?' disabled':'')+' class="'+(o.on?'on':'')+'"'+(o.tip?' title="'+opbEsc(o.tip)+'"':'')+'>'+opbEsc(o.lab)+'</button>';
  const g=k=>L.map((o,i)=>[o,i]).filter(([o])=>k(o.a)).map(([o,i])=>bt(o,i)).join('');
  if(L.length)h+='<div class="opi-sep">Ordres</div><div class="opi-r">'+g(a=>a==='recruit')+g(a=>a==='fort')+'</div>'
    +'<div class="opi-sep">Envoyer</div><div class="opi-r opi-pct">'+g(a=>a==='pct')+'</div><div class="opi-aide">puis cliquez une île voisine</div>';
  else if(sel&&!mine)h+='<div class="opi-aide">'+(t.nb.some(q=>terrs[q].owner===ME)?'À portée : choisissez une de vos îles voisines, puis cliquez celle-ci pour l\'attaquer.':'Hors de portée de vos îles.')+'</div>';
  else if(!sel)h+='<div class="opi-aide">Votre capitale. Cliquez une île de la carte pour la choisir.</div>';
  h+='<div class="opi-r opi-bas">'+(sel?'':'<button type="button" data-opi="cap">Choisir</button>')+'<button type="button" data-opi="fiche">Fiche de l\'île</button></div>';
  if(el.__h!==h){el.innerHTML=h;el.__h=h;el.__L=L;el.__t=t.id;}
}
document.addEventListener('click',e=>{const el=document.getElementById('op-info');if(!el||!el.contains(e.target))return;
  const q=e.target.closest('[data-opq]'),o=e.target.closest('[data-opi]');
  if(q){const d=el.__L&&el.__L[+q.dataset.opq];const s=document.getElementById('side'),src=d&&s&&s.querySelector('[data-act="'+d.a+'"][data-v="'+d.v+'"]');if(src&&!src.disabled)src.click();}
  else if(o){const v=o.dataset.opi;if(v==='x')ui.sel=-1;else if(v==='cap'){ui.sel=el.__t;try{centerOn(el.__t);}catch(_){}}
    else if(v==='fiche'){ui.sel=el.__t;ui.tab='army';try{renderPanel(true);}catch(_){}if(typeof opuiSide==='function')opuiSide(true);}dirty=true;}
  setTimeout(()=>{try{opbInfo();}catch(_){}},60);},true);
function opbTick(){
  const B=document.body,on=OPBAR.on&&typeof OPUI!=='undefined'&&OPUI.on&&!B.classList.contains('rtrun');
  B.classList.toggle('op-img',!!on);
  if(!on){const f=document.getElementById('b-end'),h=OPBAR.home;if(f&&h&&f.closest('#op-actions'))h.p.insertBefore(f,h.n&&h.n.parentNode===h.p?h.n:null);return;}
  opbBuild();
  B.classList.toggle('opb-attente',!started);B.classList.toggle('opb-carte',OPBAR.carte&&started);
  const c=opbCamp(),camp=document.getElementById('op-camp');
  if(camp){camp.style.setProperty('--c',c.c);camp.querySelector('.opc-emb span').textContent=c.g;camp.querySelector('b').textContent=c.n;
    const t=ui.sel>=0&&terrs[ui.sel]?terrs[ui.sel]:(typeof vilCap==='function'?vilCap():null);camp.querySelector('small').textContent=t?'Île : '+t.name:'';}
  const ck=document.getElementById('clock'),tb=document.querySelector('#op-tour b');if(ck&&tb&&tb.textContent!==ck.textContent)tb.textContent=ck.textContent;
  const fin=document.getElementById('b-end'),box=document.querySelector('#op-actions .opa-fin-l');if(fin&&box&&fin.parentNode!==box)box.appendChild(fin);
  const vil=typeof VIL!=='undefined'&&VIL.on,nav=document.getElementById('op-livre-nav'),cur=k=>nav&&nav.querySelector('[data-opl="'+k+'"].on')&&B.classList.contains('op-livre');
  for(const b of document.querySelectorAll('#op-actions [data-opa]')){const k=b.dataset.opa;
    b.classList.toggle('on',k==='ville'?vil&&!B.classList.contains('op-livre'):k==='commandant'?!!cur('leg'):k==='diplomatie'?!!cur('dip'):k==='carte'?OPBAR.carte:k==='armee'?!B.classList.contains('op-side-off')&&ui.tab==='army':false);
    const i=b.querySelector('i');if(i&&!i.style.backgroundImage.includes('data:')&&opbIco(k))i.style.backgroundImage='url('+opbIco(k)+')';}
  const fi=document.querySelector('#op-actions .opa-fin i');if(fi&&!fi.style.backgroundImage.includes('data:')&&opbIco('fin'))fi.style.backgroundImage='url('+opbIco('fin')+')';
  opbInfo();}
setInterval(()=>{try{opbTick();}catch(e){console.warn('interface :',e);}},250);
/* panneau de l'île fermé au lancement d'une partie : la carte d'abord */
{const ng=newGame;newGame=function(){const r=ng.apply(this,arguments);OPBAR.carte=false;try{if(OPBAR.on&&typeof opuiSide==='function')opuiSide(false);}catch(_){}return r;};}
{const st=document.createElement('style');const I='body.op-ui.op-img';
 const BOIS='linear-gradient(180deg,#7a4b24,#5a3417 50%,#432611)',PARCH='linear-gradient(180deg,#fbf0d4,#ecd49c)';
 st.textContent=[
  '#op-camp,#op-info,#op-actions,#op-boussole,#op-tour{display:none}',
  /* ce qui disparaît de l'écran principal (toujours accessible ailleurs) */
  I+' .hud .brand,'+I+' #players,'+I+' #phase,'+I+' #selcard,'+I+' #op-livre-nav,'+I+'.op-side-off #b-side{display:none!important}',
  I+' #cs-hud{display:none!important}',
  I+'.opb-carte #cs-hud{display:block!important;left:14px!important;top:178px!important;max-height:calc(100vh - 178px - 150px)!important;width:290px!important}',
  I+'.opb-carte #players{display:flex!important;position:fixed!important;left:320px!important;right:280px!important;top:10px!important;margin:0!important;z-index:41;flex-wrap:wrap;justify-content:center}',
  I+'.opb-carte #op-tour{visibility:hidden}',
  /* emblème + bandeau du camp, en haut à gauche */
  I+' #op-camp{display:flex;align-items:center;position:fixed;left:8px;top:6px;z-index:42;cursor:pointer}',
  I+' #op-camp .opc-emb{position:relative;z-index:2;width:78px;height:78px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 50% 40%,#fff6df,#e8cf98 70%);'
   +'border:4px solid #3a2110;box-shadow:0 0 0 3px var(--c),0 0 0 6px #3a2110,0 6px 14px rgba(0,0,0,.55)}',
  I+' #op-camp .opc-emb span{font-size:44px;line-height:1;color:#1d1410;filter:drop-shadow(0 2px 0 rgba(255,255,255,.5))}',
  I+' #op-camp .opc-ban{margin-left:-18px;padding:6px 26px 7px 28px;min-width:200px;background:'+BOIS+';border:2px solid #2a1a0c;border-left:0;border-radius:0 10px 10px 0;'
   +'clip-path:polygon(0 0,100% 0,94% 50%,100% 100%,0 100%);box-shadow:inset 0 2px 0 rgba(255,220,150,.25)}',
  I+' #op-camp .opc-ban b{display:block;font:400 21px/1.05 var(--f-display);letter-spacing:.5px;color:#fff6df;text-shadow:0 2px 0 #2a1a0c;white-space:nowrap}',
  I+' #op-camp .opc-ban small{display:block;margin-top:3px;padding-top:3px;border-top:1px solid rgba(255,230,170,.35);font:700 13px/1 system-ui,sans-serif;color:#f2d79a}',
  /* ressources sous le bandeau ; l'âge sert de barre de progression */
  I+' .hud{position:fixed!important;left:12px!important;top:90px!important;right:auto!important;width:auto!important;background:none!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0!important;z-index:41;min-height:0!important}',
  I+' .hud::before,'+I+' .hud::after{display:none!important}',
  I+' .hud .res{display:flex!important;flex-wrap:wrap!important;gap:5px!important;width:330px;padding:6px 8px!important;background:'+BOIS+'!important;border:2px solid #2a1a0c!important;border-radius:12px!important;box-shadow:0 6px 14px rgba(0,0,0,.45)!important;cursor:pointer}',
  I+' .hud .res .chip{background:rgba(20,10,4,.45)!important;border:1px solid rgba(255,220,150,.25)!important;border-radius:999px!important;padding:3px 9px!important;color:#fff6df!important;min-height:0!important}',
  I+' .hud .res .chip b{color:#fff6df!important;font-size:17px!important}',I+' .hud .res .chip small{color:#f2d79a!important}',
  I+' .hud .res #age-chip{order:9;flex:1 1 100%!important;border-radius:8px!important}',
  /* tour + pause + vitesse + menu, en haut à droite */
  I+' .hud .ctl{position:fixed!important;right:10px!important;top:8px!important;display:flex!important;align-items:center;gap:8px;z-index:42}',
  I+' #op-tour{display:block;padding:7px 18px;background:'+BOIS+';border:2px solid #2a1a0c;border-radius:10px;box-shadow:inset 0 2px 0 rgba(255,220,150,.25),0 4px 10px rgba(0,0,0,.45)}',
  I+' #op-tour b{font:400 19px/1 var(--f-display);letter-spacing:.5px;color:#fff6df;white-space:nowrap;text-shadow:0 2px 0 #2a1a0c}',
  I+' .hud .ctl .speed{display:flex!important;gap:5px!important;background:none!important;border:0!important;padding:0!important}',
  I+' .hud .ctl .speed button,'+I+' .hud .ctl #b-menu{min-width:40px;height:40px;border-radius:50%!important;padding:0 8px!important;background:'+BOIS+'!important;color:#fff6df!important;border:2px solid #2a1a0c!important;box-shadow:inset 0 2px 0 rgba(255,220,150,.3),0 3px 0 rgba(0,0,0,.4)!important;font-weight:800}',
  I+' .hud .ctl #b-menu{border-radius:12px!important}',
  I+' .hud .ctl .speed button.on{background:linear-gradient(180deg,#ffe066,#f0a90f)!important;color:#2a1a0c!important}',
  /* panneau Informations, à droite */
  I+' #op-info{display:block;position:fixed;right:10px;top:64px;width:262px;z-index:41;padding:10px 12px 10px;background:'+PARCH+';color:#2a1a0c;border:3px solid #3a2110;border-radius:12px;'
   +'box-shadow:inset 0 0 0 2px #c9a35a,inset 0 -4px 0 rgba(160,110,30,.25),0 8px 18px rgba(0,0,0,.5);font:600 14px/1.3 system-ui,sans-serif}',
  'body #op-info{display:none!important}',   /* 09/12 : retiré à la demande de l\'utilisateur, doublon du bouton Armée (mêmes ordres dans le panneau) */
  I+' #op-info[hidden],'+I+':not(.op-side-off) #op-info,'+I+'.op-livre #op-info,'+I+'.vil #op-info{display:none}',
  I+' #op-info .opi-h{display:flex;align-items:center;gap:8px;padding-bottom:6px;margin-bottom:6px;border-bottom:2px solid rgba(58,33,16,.35)}',
  I+' #op-info .opi-h b{font:400 20px/1 var(--f-display);letter-spacing:.4px;color:#2a1a0c}',
  I+' #op-info .opi-i{width:24px;height:24px;border-radius:50%;display:grid;place-items:center;background:#2a1a0c;color:#fff6df;font:italic 800 15px/1 Georgia,serif}',
  I+' #op-info .opi-x{margin-left:auto;background:none;border:0;color:#2a1a0c;font-size:16px;cursor:pointer;padding:0 4px}',
  I+' #op-info .opi-nm{font:400 18px/1.1 var(--f-display);color:#2a1a0c;margin:0 0 6px;padding-left:8px;border-left:5px solid var(--c)}',
  I+' #op-info .opi-nm em{font:700 10px/1 system-ui;text-transform:uppercase;letter-spacing:.06em;color:#8e5b00;font-style:normal}',
  I+' #op-info .opi-l{display:flex;align-items:center;gap:8px;margin:5px 0}',I+' #op-info .opi-l b{color:#2a1a0c}',
  I+' #op-info .opi-ic{flex:none;width:24px;height:24px;border-radius:6px;display:grid;place-items:center;background:#5a3417;color:#fff;font-size:13px;border:1.5px solid #2a1a0c}',
  I+' #op-info .opi-s{color:#6b5330;font-size:12px;font-weight:600}',
  I+' #op-info .opi-sep{margin:8px 0 3px;font:800 11px/1 system-ui;text-transform:uppercase;letter-spacing:.07em;color:#8e5b00}',
  I+' #op-info .opi-r{display:flex;flex-wrap:wrap;gap:5px}',I+' #op-info .opi-pct button{flex:1;white-space:nowrap;padding:6px 4px!important}',
  I+' #op-info .opi-aide{margin-top:5px;font-size:12px;color:#6b5330;font-weight:600}',
  I+' #op-info .opi-bas{margin-top:9px}',
  I+' #op-info button[data-opq],'+I+' #op-info .opi-bas button{font:800 12.5px/1.15 system-ui,sans-serif;padding:6px 10px;border-radius:9px;background:linear-gradient(180deg,#4a2c14,#2e1a0a);color:#fff6df;border:1.5px solid #2a1a0c;cursor:pointer}',
  I+' #op-info button.on{background:linear-gradient(180deg,#ffe066,#f0a90f)!important;color:#2a1a0c!important}',
  I+' #op-info button[disabled]{opacity:.45;cursor:not-allowed}',
  /* mini-carte encadrée + rose des vents, en bas à gauche */
  I+' #minibox{left:10px!important;bottom:10px!important;top:auto!important;border:5px solid #5a3417!important;outline:2px solid #2a1a0c;border-radius:12px!important;box-shadow:inset 0 0 0 2px #c9a35a,0 8px 18px rgba(0,0,0,.55)!important;z-index:41}',
  I+' #op-boussole{display:block;position:fixed;left:212px;bottom:12px;width:72px;height:72px;z-index:41;pointer-events:none;filter:drop-shadow(0 3px 4px rgba(0,0,0,.6))}',
  /* grands boutons illustrés + « Fin du tour » */
  I+' #op-actions{display:flex;align-items:flex-end;gap:14px;position:fixed;left:292px;right:10px;bottom:8px;z-index:42;pointer-events:none;justify-content:center}',
  I+' #op-actions .opa-row{display:flex;gap:8px;pointer-events:auto}',
  I+' #op-actions .opa-b,'+I+' #op-actions .opa-fin{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;width:104px;height:100px;padding:0 0 6px;cursor:pointer;'
   +'background:'+BOIS+';border:3px solid #2a1a0c;border-radius:12px;box-shadow:inset 0 2px 0 rgba(255,220,150,.3),inset 0 0 0 2px #8a5a2b,0 5px 0 #1c1008,0 8px 16px rgba(0,0,0,.5);transition:transform .08s}',
  I+' #op-actions .opa-b:hover,'+I+' #op-actions .opa-fin:hover{transform:translateY(-3px)}',
  I+' #op-actions .opa-b:active{transform:translateY(2px)}',
  I+' #op-actions .opa-b.on{box-shadow:0 0 0 3px #ffd23f,0 0 18px 4px rgba(255,200,40,.75),inset 0 2px 0 rgba(255,220,150,.3),0 5px 0 #1c1008}',
  I+' #op-actions i{position:absolute;left:50%;top:-14px;width:86px;height:86px;transform:translateX(-50%);background:center/contain no-repeat;filter:drop-shadow(0 3px 2px rgba(0,0,0,.5))}',
  I+' #op-actions .opa-b span{position:relative;z-index:1;min-width:86%;padding:3px 6px;text-align:center;font:400 15px/1 var(--f-display);letter-spacing:.4px;color:#fff6df;background:#2a1a0c;border:1px solid #c9a35a;border-radius:6px;text-shadow:0 1px 0 #000}',
  I+' #op-actions .opa-fin{pointer-events:auto;width:150px;margin-left:10px}',
  I+' #op-actions .opa-fin i{width:80px;height:80px;top:-12px}',
  I+' #op-actions .opa-fin-l{position:relative;z-index:1;width:92%}',
  I+' #op-actions #b-end{position:static!important;inset:auto!important;transform:none!important;margin:0!important;width:100%;min-width:0!important;height:auto!important;padding:5px 4px!important;font:400 15px/1 var(--f-display)!important;letter-spacing:.4px;white-space:nowrap;'
   +'background:linear-gradient(180deg,#ffe066,#f0a90f)!important;color:#2a1a0c!important;border:2px solid #2a1a0c!important;border-radius:7px!important;box-shadow:none!important;animation:none!important}',
  I+' #op-actions #b-end[disabled]{filter:grayscale(.5) brightness(.85)}',
  /* zoom : à droite, au-dessus de « Fin du tour » */
  I+' .zoomctl{top:auto!important;bottom:130px!important;right:12px!important;left:auto!important;z-index:41}',
  /* vue de la ville : sa barre remonte au-dessus des boutons ; panneau de l'île ouvert : les boutons se décalent */
  I+'.vil #vil .vil-bar,'+I+'.vil #vil .vil-aide{bottom:122px!important}',
  I+':not(.op-side-off):not(.op-livre) #side{top:64px!important;bottom:122px!important;height:auto!important;max-height:none!important;border:3px solid #3a2110!important;border-radius:12px!important;box-shadow:inset 0 0 0 2px #8a5a2b,0 8px 18px rgba(0,0,0,.55)!important}',
  I+':not(.op-side-off) .zoomctl{right:404px!important}',
  /* avant la partie, en combat, dans le Livre : rien de tout cela */
  I+'.opb-attente #op-camp,'+I+'.opb-attente #op-info,'+I+'.opb-attente #op-actions,'+I+'.opb-attente #op-boussole,'+I+'.opb-attente #op-tour{display:none!important}',
  I+'.op-livre #op-actions,'+I+'.op-livre #op-boussole{visibility:hidden}',
  'body.rtrun #op-camp,body.rtrun #op-info,body.rtrun #op-actions,body.rtrun #op-boussole,body.tacrun #op-camp,body.tacrun #op-info,body.tacrun #op-actions,body.tacrun #op-boussole,body.rtrun #b-side,body.tacrun #b-side{display:none!important}',
  '@media (max-width:900px){'+I+' #op-actions .opa-b{width:84px;height:86px}'+I+' #op-actions i{width:70px;height:70px}'+I+' #op-boussole{display:none}'+I+' #op-actions{left:206px}}'
 ].join('\n');document.head.appendChild(st);}
window.__OPB=OPBAR;
