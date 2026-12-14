/* ===== RISK OP essai : combat au tour par tour du prototype d'exploration (14 déc.) =====
   Demande de chef : « le gameplay et le système de combat doivent être similaires à Persona 5 ou Clair Obscur ».
   Mécaniques du genre reprises (aucune image ni aucun nom de ces jeux) :
   - tour par tour d'équipe, ordre selon la vitesse ; Attaque, Compétence (coûte des PS), Garde ;
   - frapper une faiblesse (ou un coup critique) met l'ennemi à terre et donne une action de plus (« ENCORE ! ») ;
     un ennemi à terre perd sa prochaine action ; tous à terre : « ASSAUT GÉNÉRAL » ;
   - embuscade : engager l'ennemi en cliquant dessus en exploration donne un tour d'avance ;
   - pendant l'attaque ennemie : parer (Espace) dans la fenêtre étroite = aucun dégât + riposte, esquiver (E) dans la
     fenêtre large = aucun dégât ; compétences : appuyer sur Espace dans la zone dorée = coup parfait (+25 %).
   Fiche de personnage au format proposé par chef (json_combat.txt : type, faiblesses, résistances, PV, PS, atk, def, vit,
   compétences avec élément, coût, puissance, cible, effet) ; valeurs et ennemis : [I]. Noms d'attaques : [C?].
   Remplace la rencontre de 8q (qui jouait le combat en temps réel). */
const TB_EQ={
  Luffy:{type:'STR',hp:520,sp:80,atk:46,def:26,vit:115,faibles:['TRANCHANT'],res:['CONTONDANT','FOUDRE'],
    sk:[{n:'Gomu Gomu no Pistol',el:'CONTONDANT',sp:12,p:1.4,c:'un'},{n:'Red Hawk',el:'FEU',sp:28,p:1.9,c:'un',st:['brule',.4]}]},
  Zoro:{type:'DEX',hp:480,sp:70,atk:50,def:24,vit:105,faibles:[],res:['TRANCHANT'],
    sk:[{n:'Oni Giri',el:'TRANCHANT',sp:14,p:1.5,c:'un'},{n:'Tatsumaki',el:'VENT',sp:26,p:1.0,c:'tous'}]},
  Nami:{type:'INT',hp:340,sp:100,atk:30,def:16,vit:122,faibles:['CONTONDANT'],res:[],
    sk:[{n:'Thunderbolt Tempo',el:'FOUDRE',sp:20,p:1.6,c:'un',st:['etourdi',.3]},{n:'Mirage Tempo',el:'',sp:18,c:'mirage'}]},
  Law:{type:'PSY',hp:420,sp:90,atk:42,def:22,vit:110,faibles:['FEU'],res:[],
    sk:[{n:'Counter Shock',el:'FOUDRE',sp:24,p:1.7,c:'un'},{n:'Room : soins',el:'',sp:22,c:'soin'}]}};
const TB_EN=[
  {n:'Chasseur au sabre',k:'guerrier',hp:170,atk:38,def:14,vit:92,faibles:['FOUDRE'],res:[]},
  {n:'Tireur',k:'archer',hp:120,atk:42,def:10,vit:100,faibles:['TRANCHANT'],res:[]},
  {n:'Cogneur',k:'lancier',hp:210,atk:40,def:18,vit:80,faibles:['FEU'],res:['CONTONDANT']},
  {n:'Chef des chasseurs',k:'elite',hp:320,atk:48,def:20,vit:96,faibles:['VENT'],res:['TRANCHANT']}];
const TB={on:false,st:null,parade:{fen:[880,1060],esq:[650,1100],T:1100}};
const tbWait=ms=>new Promise(r=>setTimeout(r,ms));
function tbPor(a,h){try{return a?rtPor(a,'garde',1,h):'';}catch(_){return '';}}
/* ---------- état ---------- */
function tbNew(emb){
  const eq=EXP_EQ.map(([n])=>{const d=TB_EQ[n];return Object.assign({nom:n,moi:true,pv:d.hp,ps:d.sp,img:tbPor(RT_H[n]&&RT_H[n].asset,150)},JSON.parse(JSON.stringify(d)));});
  const en=TB_EN.map(d=>Object.assign({nom:d.n,moi:false,pv:d.hp,sk:[],img:tbPor(rtAsset('pirate',d.k),170)},d));
  return {eq,en,emb,log:'',tour:0,fini:null,mirage:0};}
const tbVivants=L=>L.filter(u=>u.pv>0);
function tbDeg(S,a,c,p,el){let m=1,txt='';
  if(el&&c.faibles.includes(el)){m=1.5;txt='FAIBLESSE';}else if(el&&c.res.includes(el)){m=.5;txt='résiste';}
  const crit=!txt&&Math.random()<.1;if(crit){m*=1.5;txt='CRITIQUE';}
  const d=Math.max(1,Math.round((a.atk*2.4*p-c.def*1.2)*m*(.92+Math.random()*.16)*(c.garde?.5:1)));
  c.pv=Math.max(0,c.pv-d);let encore=false;if((txt==='FAIBLESSE'||txt==='CRITIQUE')&&!c.aterre&&c.pv>0){c.aterre=true;encore=true;}
  tbFx(c,'-'+d+(txt?' '+txt:''),txt==='FAIBLESSE'||txt==='CRITIQUE'?'fort':'');return {d,encore};}
/* ---------- affichage ---------- */
function tbEl(){let el=document.getElementById('tb');if(el)return el;el=document.createElement('div');el.id='tb';document.body.appendChild(el);
  el.addEventListener('click',e=>{const u=e.target.closest('.tb-u.eux');if(u&&TB.choix&&TB.ciblage&&!u.classList.contains('ko')){e.stopPropagation();const f=TB.choix;TB.choix=null;f(u.dataset.u.slice(1));return;}
    const b=e.target.closest('[data-tb]');if(!b||b.disabled||!TB.choix)return;e.stopPropagation();const f=TB.choix;TB.choix=null;f(b.dataset.tb);});return el;}
function tbDraw(){const S=TB.st,el=tbEl();if(!S)return;
  for(const u of S.eq)if(!u.img)u.img=tbPor(RT_H[u.nom]&&RT_H[u.nom].asset,150);for(const u of S.en)if(!u.img)u.img=tbPor(rtAsset('pirate',u.k),170);   /* planches chargées après coup */
  const carte=u=>'<div class="tb-u'+(u.moi?' moi':' eux')+(u.pv<=0?' ko':'')+(u.aterre?' terre':'')+(TB.actif===u?' actif':'')+(TB.cible===u?' cible':'')+'" data-u="'+(u.moi?'m':'e')+(u.moi?S.eq:S.en).indexOf(u)+'">'
    +(u.img?'<img src="'+u.img+'" alt="">':'<i class="tb-ph"></i>')+'<b>'+u.nom+'</b>'
    +'<span class="tb-bar pv"><i style="width:'+Math.round(100*u.pv/u.hp)+'%"></i></span>'+(u.moi?'<span class="tb-bar ps"><i style="width:'+Math.round(100*u.ps/u.sp)+'%"></i></span><small>'+u.pv+' PV · '+u.ps+' PS</small>':'<small>'+(u.pv<=0?'K.O.':u.aterre?'À TERRE':u.pv+' PV')+'</small>')
    +'<em class="tb-fx"></em></div>';
  el.innerHTML='<div class="tb-fond"></div><div class="tb-en">'+S.en.map(carte).join('')+'</div><div class="tb-eq">'+S.eq.map(carte).join('')+'</div>'
    +'<div class="tb-log">'+S.log+'</div><div class="tb-menu"></div><div class="tb-qte" hidden><i></i><b></b><span></span></div><div class="tb-gros"></div>';}
function tbFx(u,t,cl){const S=TB.st;const k=(u.moi?'m':'e')+(u.moi?S.eq:S.en).indexOf(u);const e=document.querySelector('#tb [data-u="'+k+'"] .tb-fx');if(!e)return;
  e.textContent=t;e.className='tb-fx on '+(cl||'');const c=e.parentNode;c.classList.remove('choc');void c.offsetWidth;c.classList.add('choc');}
async function tbGros(t,ms){const g=document.querySelector('#tb .tb-gros');if(!g)return;g.textContent=t;g.classList.remove('on');void g.offsetWidth;g.classList.add('on');await tbWait(ms||900);}
function tbLog(t){TB.st.log=t;const l=document.querySelector('#tb .tb-log');if(l)l.textContent=t;}
function tbMenu(h){const m=document.querySelector('#tb .tb-menu');if(m)m.innerHTML=h;}
const tbAsk=h=>new Promise(r=>{tbMenu(h);TB.choix=r;});
/* ---------- minutage : une jauge qui se remplit ; Espace / E ---------- */
function tbQte(titre,T,zones){return new Promise(res=>{const q=document.querySelector('#tb .tb-qte');q.hidden=false;q.querySelector('b').textContent=titre;
  q.querySelector('span').innerHTML=zones.map(z=>'<u style="left:'+(100*z.a/T)+'%;width:'+(100*(z.b-z.a)/T)+'%" class="'+z.cl+'"></u>').join('');
  const bar=q.querySelector('i'),t0=performance.now();let fini=false;
  const fin=v=>{if(fini)return;fini=true;removeEventListener('keydown',kd,true);q.removeEventListener('pointerdown',pd);setTimeout(()=>{q.hidden=true;},250);res(v);};
  const test=k=>{const t=performance.now()-t0;for(const z of zones)if(z.k===k&&t>=z.a&&t<=z.b)return fin(z.v);fin(null);};
  const kd=e=>{if(e.code==='Space'){e.preventDefault();e.stopPropagation();test('esp');}else if(e.code==='KeyE'){e.preventDefault();e.stopPropagation();test('e');}};
  const pd=e=>{e.stopPropagation();test(e.button===2?'e':'esp');};
  addEventListener('keydown',kd,true);q.addEventListener('pointerdown',pd);
  const f=()=>{if(fini)return;const t=performance.now()-t0;bar.style.width=Math.min(100,100*t/T)+'%';if(t>T+80)return fin(null);requestAnimationFrame(f);};f();});}
/* ---------- tours ---------- */
async function tbJoueur(u){const S=TB.st;TB.actif=u;let encore=true,n=0;
  while(encore&&n<3&&tbVivants(S.en).length){encore=false;n++;tbDraw();
    const tous=tbVivants(S.en),aTerre=tous.every(e=>e.aterre);
    let h='<b class="tb-qui">'+u.nom+(n>1?' · ENCORE !':'')+'</b>';
    if(aTerre&&tous.length)h+='<button data-tb="assaut" class="tb-assaut">ASSAUT GÉNÉRAL</button>';
    h+='<button data-tb="atk">Attaque</button>';u.sk.forEach((k,i)=>{h+='<button data-tb="sk'+i+'"'+(u.ps<k.sp?' disabled':'')+'>'+k.n+'<small>'+(k.el||'soutien')+' · '+k.sp+' PS</small></button>';});
    h+='<button data-tb="garde">Garde</button>';
    const ch=await tbAsk(h);tbMenu('');u.garde=false;
    if(ch==='garde'){u.garde=true;tbLog(u.nom+' se met en garde.');await tbWait(500);break;}
    if(ch==='assaut'){await tbGros('ASSAUT GÉNÉRAL !',1000);const pw=S.eq.filter(q=>q.pv>0).reduce((a,q)=>a+q.atk,0);
      for(const e of tbVivants(S.en)){const d=Math.round(pw*1.3*(.9+Math.random()*.2));e.pv=Math.max(0,e.pv-d);e.aterre=false;}tbDraw();for(const e of S.en)if(e.pv<=0)tbFx(e,'K.O.','fort');tbLog('Assaut général : tout l\'équipage frappe en même temps.');await tbWait(900);break;}
    const k=ch==='atk'?{n:'Attaque',el:u.nom==='Zoro'?'TRANCHANT':u.nom==='Law'?'TRANCHANT':'CONTONDANT',sp:0,p:1,c:'un'}:u.sk[+ch.slice(2)];
    if(k.c==='soin'){u.ps-=k.sp;const v=S.eq.filter(q=>q.pv>0).sort((a,b)=>a.pv/a.hp-b.pv/b.hp)[0];const s=Math.round(v.hp*.35);v.pv=Math.min(v.hp,v.pv+s);tbDraw();tbFx(v,'+'+s,'soin');tbLog(u.nom+' soigne '+v.nom+'.');await tbWait(800);break;}
    if(k.c==='mirage'){u.ps-=k.sp;S.mirage=1;tbLog('Mirage : la prochaine attaque ennemie se perd dans les reflets.');await tbWait(800);break;}
    let cib=null;if(k.c==='un'){TB.cible=null;TB.ciblage=true;const c=await tbAsk('<b class="tb-qui">Cible ? (ou cliquez sur l\'ennemi)</b>'+tous.map(e=>'<button data-tb="'+S.en.indexOf(e)+'">'+e.nom+(e.aterre?' (à terre)':'')+'</button>').join('')+'<button data-tb="x">Retour</button>');
      TB.ciblage=false;if(c==='x'){encore=true;n--;continue;}cib=S.en[+c];TB.cible=cib;tbDraw();}
    u.ps-=k.sp;let bonus=1;
    if(k.sp){const r=await tbQte(k.n+' : Espace dans la zone dorée',900,[{k:'esp',a:560,b:720,v:'parfait',cl:'or'}]);if(r==='parfait'){bonus=1.25;await tbGros('PARFAIT !',500);}}
    tbLog(u.nom+' : '+k.n+'.');
    const cibles=k.c==='tous'?tbVivants(S.en):[cib];for(const c of cibles){const r=tbDeg(S,u,c,k.p*bonus,k.el);if(r.encore)encore=true;if(k.st&&c.pv>0&&Math.random()<k.st[1])c[k.st[0]]=2;}
    TB.cible=null;await tbWait(700);tbDraw();
    if(encore&&tbVivants(S.en).length)await tbGros('ENCORE !',700);}
  TB.actif=null;}
async function tbEnnemi(e){const S=TB.st;if(e.etourdi){e.etourdi--;tbLog(e.nom+' est étourdi.');await tbWait(600);return;}
  if(e.aterre){e.aterre=false;tbLog(e.nom+' se relève.');tbDraw();await tbWait(600);return;}
  if(e.brule){e.brule--;const d=Math.round(e.hp*.08);e.pv=Math.max(0,e.pv-d);tbFx(e,'-'+d+' brûlure','');await tbWait(500);if(e.pv<=0)return;}
  const v=tbVivants(S.eq);if(!v.length)return;const c=v[Math.floor(Math.random()*v.length)];TB.actif=e;TB.cible=c;tbDraw();
  tbLog(e.nom+' attaque '+c.nom+' !');await tbWait(500);
  const P=TB.parade,r=await tbQte('Parer : Espace (étroit) · Esquiver : E (large)',P.T,[{k:'esp',a:P.fen[0],b:P.fen[1],v:'parade',cl:'or'},{k:'e',a:P.esq[0],b:P.esq[1],v:'esquive',cl:'bleu'}]);
  if(S.mirage){S.mirage=0;tbFx(c,'RATÉ','');tbLog('L\'attaque traverse un mirage.');}
  else if(r==='parade'){tbFx(c,'PARADE !','fort');const d=Math.round(c.atk*1.2);e.pv=Math.max(0,e.pv-d);await tbWait(300);tbFx(e,'-'+d+' riposte','');tbLog(c.nom+' pare et riposte.');}
  else if(r==='esquive'){tbFx(c,'ESQUIVE','');tbLog(c.nom+' esquive.');}
  else tbDeg(S,e,c,1,'');
  TB.actif=null;TB.cible=null;await tbWait(700);tbDraw();}
async function tbBoucle(){const S=TB.st;tbDraw();
  if(S.emb){await tbGros('EMBUSCADE !',1000);tbLog('Vous surprenez les chasseurs : un tour d\'avance.');for(const u of S.eq){if(!tbVivants(S.en).length)break;await tbJoueur(u);}}
  else await tbGros('COMBAT !',800);
  while(true){if(!tbVivants(S.en).length){S.fini='victoire';break;}if(!tbVivants(S.eq).length){S.fini='defaite';break;}
    S.tour++;const ordre=[...tbVivants(S.eq),...tbVivants(S.en)].sort((a,b)=>b.vit-a.vit);
    for(const u of ordre){if(u.pv<=0)continue;if(!tbVivants(S.en).length||!tbVivants(S.eq).length)break;if(u.moi)await tbJoueur(u);else await tbEnnemi(u);}}
  await tbGros(S.fini==='victoire'?'VICTOIRE !':'DÉFAITE…',1400);return S.fini;}
async function tbLance(emb){if(TB.on)return null;TB.on=true;RT.libreTouches=true;TB.st=tbNew(emb);document.body.classList.add('tbrun');
  let r=null;try{r=await tbBoucle();}catch(e){console.warn('combat au tour par tour :',e);}
  document.body.classList.remove('tbrun');document.getElementById('tb')?.remove();TB.on=false;RT.libreTouches=false;return r;}
/* rencontre en exploration : pause du terrain, combat au tour par tour, puis retour (ennemis retirés si victoire) */
expRencontre=function(R,e,emb){if(EXP.combat||TB.on)return;EXP.combat={e};R.paused=true;
  tbLance(!!emb).then(r=>{EXP.combat=r==='victoire'?'gagne':null;R.paused=false;
    if(r==='victoire'){for(const g of R.G)if(g.sd===1){g.out=true;g.sorti=true;for(const s of g.sol){s.dead=true;s.dieT=R.t;}}EXP.ber+=250;rtLog(R,'Chasseurs de primes vaincus : 250 ฿.');}
    else{rtLog(R,'L\'équipage se replie au navire.');for(const g of expCrew(R)){const c=R.M.near(...R.M.xy(R.M.W-2,(R.M.H-1)/2));if(c){g.sol.forEach(s=>{s.x=s.px=c.x;s.y=s.py=c.y;});rtCentre(g);}}
      for(const g of R.G)if(g.sd===1){g.ax=g.post[0];g.ay=g.post[1];}EXP.combat='repli';setTimeout(()=>{if(EXP.combat==='repli')EXP.combat=null;},8000);}
    expHud();});};
{const st=document.createElement('style');st.textContent=
  'body.tbrun #exp-hud,body.tbrun #exp-pan,body.tbrun #exp-lab,body.tbrun #rt-ui{display:none!important}'
  +'#tb{position:fixed;inset:0;z-index:9500;font:14px system-ui,sans-serif;color:#fff;user-select:none}'
  +'#tb .tb-fond{position:absolute;inset:0;background:linear-gradient(115deg,rgba(10,0,0,.82) 0 38%,rgba(150,10,20,.55) 38% 40%,rgba(10,0,0,.6) 40%)}'
  +'#tb .tb-en{position:absolute;right:4%;top:8%;display:flex;gap:14px;flex-wrap:wrap;justify-content:flex-end;width:58%}'
  +'#tb .tb-eq{position:absolute;left:3%;bottom:4%;display:flex;gap:12px}'
  +'#tb .tb-u{position:relative;width:150px;padding:6px;background:#111;border:3px solid #fff;transform:skewX(-6deg);box-shadow:6px 6px 0 #d40d1c;transition:transform .15s}'
  +'#tb .tb-u.eux{width:170px;background:#1b0b0b}#tb .tb-u img{display:block;height:150px;margin:0 auto;transform:skewX(6deg)}#tb .tb-u.eux img{height:170px;filter:saturate(.75) hue-rotate(-12deg)}'
  +'#tb .tb-u b{display:block;font:400 18px/1.1 var(--op-titre,Impact);letter-spacing:.5px;transform:skewX(6deg)}#tb .tb-u small{display:block;font-size:11px;opacity:.85}'
  +'#tb .tb-u.actif{transform:skewX(-6deg) translateY(-12px) scale(1.05);border-color:#f5c518;box-shadow:6px 6px 0 #f5c518}#tb .tb-u.cible{border-color:#ff3b3b;box-shadow:0 0 0 4px #ff3b3b}'
  +'#tb .tb-u.eux{cursor:pointer}#tb .tb-u.ko{opacity:.3;filter:grayscale(1)}#tb .tb-u.terre img{transform:skewX(6deg) rotate(-80deg) translateY(30px);transition:transform .3s}'
  +'#tb .tb-u.choc{animation:tbChoc .35s}@keyframes tbChoc{25%{margin-left:-10px}75%{margin-left:10px}}'
  +'#tb .tb-bar{display:block;height:7px;background:#333;margin:3px 0;transform:skewX(6deg)}#tb .tb-bar i{display:block;height:100%;background:#3ddc6b}#tb .tb-bar.ps i{background:#3aa0ff}#tb .tb-u.eux .tb-bar i{background:#ff3b3b}'
  +'#tb .tb-fx{position:absolute;left:50%;top:30%;transform:translate(-50%,0) skewX(6deg);font:400 26px/1 var(--op-titre,Impact);color:#fff;-webkit-text-stroke:2px #000;paint-order:stroke fill;opacity:0;white-space:nowrap;pointer-events:none}'
  +'#tb .tb-fx.on{animation:tbFx 1.1s forwards}#tb .tb-fx.fort{color:#f5c518;font-size:32px}#tb .tb-fx.soin{color:#3ddc6b}@keyframes tbFx{0%{opacity:0;margin-top:10px}15%{opacity:1;margin-top:-10px}80%{opacity:1}100%{opacity:0;margin-top:-30px}}'
  +'#tb .tb-menu{position:absolute;right:4%;bottom:6%;display:flex;flex-direction:column;align-items:flex-end;gap:6px}'
  +'#tb .tb-menu button{min-width:230px;text-align:left;padding:8px 18px;font:400 22px/1 var(--op-titre,Impact);color:#fff;background:#000;border:3px solid #fff;transform:skewX(-12deg);cursor:pointer;box-shadow:5px 5px 0 #d40d1c}'
  +'#tb .tb-menu button:hover{background:#d40d1c;transform:skewX(-12deg) translateX(-8px)}#tb .tb-menu button:disabled{opacity:.4;cursor:default}#tb .tb-menu button small{display:block;font:11px system-ui,sans-serif;opacity:.8}'
  +'#tb .tb-menu .tb-qui{font:400 28px/1 var(--op-titre,Impact);color:#f5c518;-webkit-text-stroke:1px #000;transform:skewX(-12deg)}#tb .tb-menu .tb-assaut{background:#f5c518;color:#000;font-size:28px}'
  +'#tb .tb-log{position:absolute;left:50%;top:2%;transform:translateX(-50%) skewX(-8deg);background:#000;border:2px solid #fff;padding:6px 18px;font-size:15px;max-width:60%}'
  +'#tb .tb-qte{position:absolute;left:50%;top:46%;transform:translateX(-50%);width:440px;height:26px;background:#000;border:3px solid #fff;cursor:pointer}#tb .tb-qte i{position:absolute;left:0;top:0;bottom:0;background:#fff;opacity:.85}'
  +'#tb .tb-qte span u{position:absolute;top:-3px;bottom:-3px;border:3px solid #f5c518;background:rgba(245,197,24,.25)}#tb .tb-qte span u.bleu{border-color:#3aa0ff;background:rgba(58,160,255,.18)}'
  +'#tb .tb-qte b{position:absolute;left:0;right:0;top:-30px;text-align:center;font:400 20px/1 var(--op-titre,Impact)}'
  +'#tb .tb-gros{position:absolute;left:50%;top:34%;transform:translate(-50%,-50%) rotate(-8deg);font:400 84px/1 var(--op-titre,Impact);color:#fff;-webkit-text-stroke:4px #d40d1c;paint-order:stroke fill;opacity:0;pointer-events:none;white-space:nowrap}'
  +'#tb .tb-gros.on{animation:tbGros .9s forwards}@keyframes tbGros{0%{opacity:0;transform:translate(-50%,-50%) rotate(-8deg) scale(2.2)}20%{opacity:1;transform:translate(-50%,-50%) rotate(-8deg) scale(1)}80%{opacity:1}100%{opacity:0}}';
  document.head.appendChild(st);}
TB.lance=tbLance;window.__TB=TB;
