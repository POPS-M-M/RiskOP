/* ===== RISK OP essai : attaque d'une base défendue (9-10 déc.) =====
   Demandes : « niveau level design de la tactique, inspire-toi de Clash of Clans » puis « il faut détruire les défenses et les troupes
   pour gagner l'île… vraiment copier l'aspect attaque/défense ». Mécaniques du genre reprises (aucune image ni aucun nom) :
   - la base : un quartier général au cœur (cercle doré), des tours qui tirent seules, une palissade du côté de l'attaque (porte au centre) ;
   - VICTOIRE DE L'ATTAQUE = défenseurs vaincus (éliminés, en fuite ou rendus) ET tous les bâtiments rasés (tours + QG) ;
     tenir le cercle 60 s ne suffit plus sur une base ; la défense gagne si l'attaque est repoussée ou au bout du temps ;
   - les bâtiments se rasent au contact (tireurs : à 4,5 u, moins fort) ; l'IA d'attaque va les raser quand il n'y a plus de défenseur
     ou qu'un bâtiment est tout près ; le joueur peut y envoyer un groupe (clic droit à côté) ;
   - étoiles : ★ 50 % de destruction, ★ QG rasé, ★ 100 % (troupes et bâtiments) ; destruction = moitié troupes, moitié bâtiments.
   - Ville ou capitale : QG + palissade + 1 tour par niveau de ville (2 à 3). Île tenue sans ville : une tour de guet. Île sauvage : rien.
   Réglage 10 déc. (banc 8 combats × 5 îles, attaque 54 contre 60) : tours coup .26→.6, PV 10→14, QG 22→30 : l'attaque gagne
   toujours le plus souvent avec cette armée, mais perd plus de troupes et met 10 à 20 s de plus.
   Anneau de palissade complet essayé le 10 déc. : trop fort (Drum : 9 → 0 victoire de l'attaque sur 12), retiré.
   Calcul automatique de la carte inchangé, par mesure (14 déc., banc 32 combats par cas, défense ×1,3 et ×1,6 : l'attaque gagne
   10/32 sans base contre 12/32 avec, puis 3/32 contre 3/32) : la base change les pertes et la durée, pas le vainqueur ; les combats rejoués (8f) cherchent toujours une graine qui donne le même vainqueur.
   localStorage rk-base=0 coupe le module. */
const BD={on:localStorage.getItem('rk-base')!=='0',actif:true,tir:1.8,portee:5.2,coup:.6,pv:14,pvQG:30,abat:.12,distTir:4.5};
const bdBat=B=>B?B.tours.concat(B.qg?[B.qg]:[]):[];
const bdRase=B=>bdBat(B).every(q=>q.abat);
function bdPlan(t,M){
  const lvl=t.city?Math.min(3,Math.max(1,t.city.lvl|0)):0,ville=!!(t.city||t.capital);
  if(!ville&&t.owner<0)return null;
  const T=M.T,W=M.W,H=M.H;
  const O=rtObjCase(M);if(!O)return null;   /* même cœur que rtNew */
  const pass=c=>c&&(c.k==='libre'||c.k==='couvert');
  const plan={O,murs:[],tours:[]};
  /* le cœur reste joignable depuis le côté de l'attaque, et chaque case praticable voisine du cœur aussi (pas de couloir bouché) */
  const bfs=()=>{const vu=new Set([O]),st=[O];let ok=false;
    while(st.length){const c=st.pop();if(c.i>=W-3)ok=true;for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const q=T[c.i+a]&&T[c.i+a][c.j+b];if(pass(q)&&!vu.has(q)){vu.add(q);st.push(q);}}}return {vu,ok};};
  const B0=bfs();
  const relie=()=>{const B=bfs();if(B0.ok&&!B.ok)return false;for(const c of B0.vu)if(pass(c)&&!B.vu.has(c))return false;return true;};
  if(ville){
    /* 10 déc. : anneau complet essayé d'abord (Drum : 0 victoire de l'attaque sur 12 au lieu de 9) → palissade du seul côté de l'attaque,
       en deux pans de part et d'autre d'une porte centrale, extrémités ouvertes : elle ralentit et sépare l'assaut sans l'enfermer.
       Rangée à 3 cases du cœur, sinon 4 puis 2 (terrain) ; au moins 2 pans de palissade, sinon rien. */
    for(const R3 of [3,4,2]){const L=[];
      for(let j=O.j-R3;j<=O.j+R3;j++){const c=T[O.i+R3]&&T[O.i+R3][j];if(!pass(c))continue;if(j===O.j||Math.abs(j-O.j)===R3)continue;L.push(c);}
      if(L.length<2)continue;for(const c of L){c.k0=c.k;c.k='mur';}
      if(relie()){plan.murs=L;break;}for(const c of L)c.k=c.k0;}
  }
  /* tours : cases praticables à 1-3 du cœur, les plus hautes d'abord, espacées */
  const n=ville?1+Math.max(1,lvl):1,cand=[];
  for(let i=O.i-3;i<=O.i+3;i++)for(let j=O.j-3;j<=O.j+3;j++){const c=T[i]&&T[i][j];if(!c||c===O||!pass(c)||c.k==='mur')continue;const d=Math.max(Math.abs(i-O.i),Math.abs(j-O.j));if(d<1)continue;
    cand.push([c,(c.haut?2:0)+c.z*.5+(d===2?.6:d===3?-.4:0)+(Math.abs(j-O.j)>=1?.3:0)+(c.k==='libre'?.2:0)]);}
  cand.sort((a,b)=>b[1]-a[1]);
  for(const [c] of cand){if(plan.tours.length>=Math.min(3,n))break;if(plan.tours.some(q=>Math.max(Math.abs(q.i-c.i),Math.abs(q.j-c.j))<2))continue;
    c.k0=c.k;c.k='tour';if(!relie()){c.k=c.k0;continue;}
    let nb=0;for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const q=T[c.i+a]&&T[c.i+a][c.j+b];if(pass(q))nb++;}if(nb<2){c.k=c.k0;continue;}   /* pas au fond d'un cul-de-sac */
    plan.tours.push({c,i:c.i,j:c.j,x:c.x,y:c.y,z:c.z,pv:BD.pv,pv0:BD.pv,cd:1+plan.tours.length*.5,abat:false});}
  /* quartier général (le cœur) : bâtiment à raser, ne tire pas ; seulement sur une île à ville */
  if(ville)plan.qg={c:O,i:O.i,j:O.j,x:O.x,y:O.y,z:O.z,pv:BD.pvQG,pv0:BD.pvQG,abat:false,qg:true};
  return (plan.murs.length||plan.tours.length||plan.qg)?plan:null;
}
if(BD.on){
  const m0=rtMap;rtMap=function(t,f){const M=m0.apply(this,arguments);if(M&&BD.actif){try{M.base=bdPlan(t,M);}catch(e){console.warn('plan de défense :',e);M.base=null;}}return M;};
  const s0=rtStep;rtStep=function(R){s0(R);const B=R.M&&R.M.base;if(!B||R.end)return;const dt=RT.DT;
    for(const T of bdBat(B)){if(T.abat)continue;
      /* dégâts reçus : groupes d'attaque au contact (tireurs à distance, moins fort), commandants au contact */
      for(const g of R.G){if(g.sd!==0||!rtAlive(g)||g.state==='deroute')continue;const d=Math.hypot(g.cx-T.x,g.cy-T.y),U=g.hero?null:RT_U[g.kind];
        const ok=d<=(g.hero?1.7:1.9)+(T.qg?.4:0)||(U&&U.rng&&d<=BD.distTir);if(!ok)continue;
        const v=g.hero?(RT_H[g.hero].atk*.06):(BD.abat*Math.min(g.n,10)*U.atk*(U.rng?.45:1));T.pv-=v*dt;T.hit=R.t;}
      if(T.pv<=0){T.abat=true;T.pv=0;if(!T.qg)T.c.k='bloque';rtLog(R,T.qg?'Le quartier général de la défense est rasé !':'Une tour de la défense est rasée.');R.fx.push({k:'poussiere',p:[T.x,T.y,T.z+.4],t0:R.t,t1:R.t+1.1});continue;}
      if(T.qg)continue;
      T.cd-=dt;if(T.cd>0)continue;
      let best=null,bd=1e9;for(const g of R.G){if(g.sd!==0||!rtAlive(g))continue;const d=Math.hypot(g.cx-T.x,g.cy-T.y);if(d<=BD.portee&&d<bd){bd=d;best=g;}}
      if(!best){T.cd=.3;continue;}T.cd=BD.tir;
      const L=rtSolV(best),o=L.length?L[Math.floor(R.rnd()*L.length)]:{x:best.cx,y:best.cy,z:R.M.z(best.cx,best.cy)},t0=R.t,a=[T.x,T.y,T.z+2.1];
      R.fx.push({k:'eclair',p:a,t0,t1:t0+.12},{k:'boulet',a,b:[o.x,o.y,(o.z||0)+.4],t0,t1:t0+.55},{k:'impact',p:[o.x,o.y,(o.z||0)+.4],t0:t0+.55,t1:t0+.8});
      rtHurt(R,best,RT.K.dmg*BD.coup*10*(.85+.3*R.rnd())*(best.form==='disperse'?RT.K.disp:1),null,'tir','front',.55);}};
  /* fin : l'attaque ne gagne qu'avec la base rasée ; bilan en étoiles */
  const e0=rtEnd;rtEnd=function(R,w,why){const B=R.M&&R.M.base;
    if(B&&w===0&&!bdRase(B)){R.bdAttente=why;return;}   /* défenseurs vaincus ou cercle tenu : il reste des bâtiments debout */
    const s=bdEtoiles(R,w);R.etoiles=s;if(B&&w===0&&!/^Base rasée/.test(why))why='Base rasée. '+why;return e0.call(this,R,w,s?s.txt+' · '+why:why);};
  const f0=rtFin;rtFin=function(R){const r=f0.apply(this,arguments);const B=R.M&&R.M.base;
    if(B&&!R.end&&R.bdAttente&&bdRase(B))return rtEnd(R,0,'Base rasée : défenseurs vaincus et bâtiments détruits.');
    if(B&&!R.end&&R.t>=RT.TMAX)return rtEnd(R,1,'Temps écoulé : la base tient.');   /* une fin refusée plus haut (cercle tenu) sautait le test du temps */
    if(B&&!R.end&&bdRase(B)&&!R.G.some(g=>g.sd===1&&!g.hero&&rtAlive(g)&&g.state!=='deroute'))return rtEnd(R,0,'Base rasée : défenseurs vaincus et bâtiments détruits.');
    return r;};
  /* IA d'attaque : raser les bâtiments */
  const a0=rtAI;rtAI=function(R,sd){const r=a0.apply(this,arguments);const B=R.M&&R.M.base;if(!B||sd!==0||R.end)return r;
    const deb=bdBat(B).filter(q=>!q.abat);if(!deb.length)return r;
    const def=R.G.filter(g=>g.sd===1&&rtAlive(g)&&g.state!=='deroute'&&!g.hero);
    for(const g of R.G){if(g.sd!==0||!rtAlive(g)||g.state==='deroute'||g.ctrl==='manuel')continue;const o=g.q[0];if(o&&o.k==='retraite')continue;
      let b=null,bd=1e9;for(const q of deb){const d=Math.hypot(g.cx-q.x,g.cy-q.y);if(d<bd){bd=d;b=q;}}
      const libre=!def.length||(!(g.fight&&rtAlive(g.fight))&&bd<3.2);if(!libre)continue;
      const U=g.hero?null:RT_U[g.kind];if(U&&U.rng&&bd<=BD.distTir-.5)continue;   /* tireurs : déjà à portée */
      if(bd<1.5)continue;
      const c=R.M.near(b.x,b.y);if(c)rtSet(R,g,{k:'aller',x:c.x,y:c.y});}
    return r;};
  /* mission affichée */
  /* médaillon du haut : sur une base, l'anneau suit les bâtiments rasés (le cercle doré ne fait plus gagner) */
  const md0=rtMedHTML;rtMedHTML=function(R){const B=R&&R.M&&R.M.base;if(!B)return md0.apply(this,arguments);const L=bdBat(B),k=L.filter(q=>q.abat).length,C=2*Math.PI*30,u=L.length?k/L.length:1;
    return '<svg viewBox="0 0 72 72" aria-hidden="true"><circle cx="36" cy="36" r="30" class="rt-r0"/><circle cx="36" cy="36" r="30" class="rt-r1" style="stroke-dasharray:'+(C*u).toFixed(1)+' '+C.toFixed(1)+'"/></svg>'
      +'<div class="rt-mt"><b>'+rtMS(R.t)+'</b><small>/ '+rtMS(RT.TMAX)+'</small></div><div class="rt-ml">bâtiments rasés '+k+' / '+L.length+'</div>';};
  const u0=rtUI;rtUI=function(R){const r=u0.apply(this,arguments);const B=R&&R.M&&R.M.base;if(!B)return r;const el=document.querySelector('#rt-obj p');
    if(el){const n=bdBat(B).filter(q=>!q.abat).length;const t=R.side===0?'Rasez la base : vainquez les défenseurs et détruisez les <b>'+n+' bâtiments</b> debout (tours, QG au cercle doré).':'Défendez la base : tant qu\'un bâtiment tient, l\'île n\'est pas prise.';if(el.dataset.bd!==t){el.dataset.bd=t;el.innerHTML=t;}}
    return r;};
  const pf0=pxFlush;pxFlush=function(c,now,opt){try{bdDraw();}catch(e){console.warn('plan de défense (affichage) :',e);}return pf0(c,now,opt);};
}
function bdEtoiles(R,w){const D=R.G.filter(g=>g.sd===1&&!g.hero),n0=D.reduce((a,g)=>a+g.n0,0),n=D.reduce((a,g)=>a+(g.sorti||g.state==='deroute'?0:Math.max(0,g.n)),0);
  const B=R.M&&R.M.base,L=bdBat(B),t0=L.length,ta=L.filter(q=>q.abat).length;
  const tr=n0?1-n/n0:1,pct=Math.round(100*(t0?tr*.5+(ta/t0)*.5:tr));
  const s=(pct>=50?1:0)+(B&&B.qg?(B.qg.abat?1:0):(w===0?1:0))+(pct>=100?1:0);
  return {n:s,pct,txt:'★'.repeat(s)+'☆'.repeat(3-s)+' '+pct+' %'};}
/* affichage : palissade, tours, QG (planche de décors « forteresse » des arènes), bandeau de la base */
function bdDraw(){const R=RT.run,B=R&&R.M&&R.M.base,hud=document.getElementById('bd-hud');
  if(!B||!R.cam){if(hud)hud.hidden=true;return;}
  const as=typeof areAsset==='function'?areAsset('forteresse'):null,D=typeof ARE_DATA!=='undefined'?ARE_DATA.forteresse:null;
  if(as&&D){const hs=n=>D.props[n].upp/(TRP_H/D.ref);
    for(const c of B.murs){if(c.k!=='mur')continue;trpPush({asset:as,x:c.x,y:c.y,z:c.z,anim:'mur',t:0,al:1,hs:hs('mur')*.5,dec:true,ow:.55});}
    for(const T of bdBat(B)){
      if(T.abat){trpPush({asset:as,x:T.x,y:T.y,z:T.z,anim:'caisse',t:0,al:1,hs:hs('caisse')*.9,dec:true,ow:.3});trpPush({asset:as,x:T.x+.35,y:T.y+.2,z:T.z,anim:'tonneau',t:0,al:1,hs:hs('tonneau')*.8,dec:true,ow:.3});continue;}
      const f=T.hit&&R.t-T.hit<.15?.45:0;
      if(T.qg){trpPush({asset:as,x:T.x,y:T.y,z:T.z,anim:'maison',t:0,al:.92,hs:hs('maison')*.55,dec:true,ow:.8,flash:f});trpPush({asset:as,x:T.x+.55,y:T.y-.35,z:T.z,anim:'drapeau',t:0,al:1,hs:hs('drapeau')*.5,dec:true,ow:.3,flash:f});}
      else trpPush({asset:as,x:T.x,y:T.y,z:T.z,anim:'tour',t:0,al:1,hs:hs('tour')*.62,dec:true,ow:.6,flash:f});}}
  let h=hud;if(!h){h=document.createElement('div');h.id='bd-hud';document.body.appendChild(h);
    const st=document.createElement('style');st.textContent='#bd-hud{position:fixed;left:50%;top:116px;transform:translateX(-50%);z-index:30;background:rgba(16,16,19,.88);border:1px solid #2c2c33;border-radius:9px;padding:5px 12px;color:#eee;font:600 12.5px system-ui,sans-serif;pointer-events:none;display:flex;gap:10px;align-items:center}#bd-hud b{color:#f5c518;letter-spacing:2px;font-size:15px}#bd-hud i{display:inline-block;width:70px;height:6px;border-radius:3px;background:#333;overflow:hidden;vertical-align:middle}#bd-hud i>u{display:block;height:100%;background:#f5c518}';document.head.appendChild(st);}
  const E=R.etoiles||bdEtoiles(R,R.end?R.end.w:1),L=bdBat(B),ta=L.filter(q=>q.abat).length;
  const k=E.pct+'|'+ta+'|'+(R.end?1:0)+'|'+E.n;if(h.dataset.k!==k){h.dataset.k=k;
    h.innerHTML='<span>Bâtiments debout '+(L.length-ta)+' / '+L.length+(B.qg?' · QG '+(B.qg.abat?'rasé':'debout'):'')+'</span><span>Destruction '+E.pct+' % <i><u style="width:'+E.pct+'%"></u></i></span><b>'+'★'.repeat(E.n)+'☆'.repeat(3-E.n)+'</b>';}
  h.hidden=false;}
/* essais : BD.essai('Alabasta', 20) → mêmes combats avec et sans plan de défense (attaque 54 contre défense 60 + un commandant de chaque côté si possible) */
BD.essai=function(nom,n,opt){opt=opt||{};const t=terrs.find(q=>q.name===nom);if(!t)return null;const f=terrs[t.nb[0]];const o0=t.owner,c0=t.city;
  if(opt.ville){t.city=t.city||{lvl:opt.ville,b:[]};}
  const sp={demo:true,t,f,stance:0,camps:[{pid:0,fac:'pirate',name:'A',u:opt.uA||{guerrier:36,archer:12,elite:6},heroes:[]},{pid:1,fac:'marine',name:'D',u:opt.uD||{guerrier:40,lancier:8,archer:12},heroes:[]}]};
  const res={};
  try{for(const av of [false,true]){BD.actif=av;const o={w0:0,t:0,et:[0,0,0,0],murs:0,tours:0,abat:0};
    for(let k=0;k<n;k++){const R=rtNew({spec:sp,seed:500+k,ai:[true,true]});if(!R)return null;rtRunAuto(R);o.w0+=R.end.w===0;o.t+=R.end.t;{const w=R.end.why.replace(/^[★☆]+ \d+ % · /,'').replace(/\(.*?\)/g,'').slice(0,40);(o.pq||(o.pq={}))[w]=(o.pq[w]||0)+1;}
      if(R.etoiles)o.et[R.etoiles.n]++;const B=R.M.base;if(B){o.murs=B.murs.length;o.tours=bdBat(B).length;o.abat+=bdBat(B).filter(q=>q.abat).length;}}
    o.t=Math.round(o.t/n);res[av?'base':'sans']=o;}}
  finally{BD.actif=true;t.owner=o0;t.city=c0;}
  return res;};
BD.trace=function(nom,sd){const t=terrs.find(q=>q.name===nom),f=terrs[t.nb[0]],c0=t.city;t.city=t.city||{lvl:2,b:[]};
  const sp={demo:true,t,f,stance:0,camps:[{pid:0,fac:'pirate',name:'A',u:{guerrier:36,archer:12,elite:6},heroes:[]},{pid:1,fac:'marine',name:'D',u:{guerrier:40,lancier:8,archer:12},heroes:[]}]};
  const R=rtNew({spec:sp,seed:sd||500,ai:[true,true]});t.city=c0;R.aiOn=[true,true];R.toutAuto=true;R.deploy=false;const L=[];
  const B=R.M.base||{},map=R.M.T.map(r=>r.map(c=>c===B.O?'O':c.k==='mur'?'#':c.k==='tour'?'T':c.k==='libre'?'.':c.k==='couvert'?',':c.k==='eau'?'~':'X').join('')).join('\n');
  let q=0;while(!R.end&&q++<1200){rtStep(R);if(q%100===0)L.push(R.t.toFixed(0)+' '+R.G.map(g=>(g.sd?'D':'A')+g.kind.slice(0,3)+':'+g.n.toFixed(0)+':'+g.state.slice(0,4)+':m'+g.m.toFixed(0)+':'+(g.q[0]?g.q[0].k.slice(0,4):'-')+'@'+R.M.ij(g.cx,g.cy).map(v=>v.toFixed(0)).join(',')).join(' '));}
  return {map,L,end:R.end&&R.end.why};};
BD.voir=function(nom){const t=terrs.find(q=>q.name===nom),f=terrs[t.nb[0]],c0=t.city;t.city=t.city||{lvl:2,b:[]};
  let vu=false,n=0;const rend=setInterval(()=>{if(RT.run){vu=true;return;}if(!vu&&++n<60)return;if(!c0)t.city=c0;clearInterval(rend);},1000);   /* la ville d'essai est retirée à la fin du combat */   /* essai visuel : même combat que BD.essai, joué à l'écran */
  rtStart({spec:{demo:true,t,f,stance:0,camps:[{pid:0,fac:'pirate',name:'A',u:{guerrier:36,archer:12,elite:6},heroes:[]},{pid:1,fac:'marine',name:'D',u:{guerrier:40,lancier:8,archer:12},heroes:[]}]},side:0});};
window.__BD=BD;
