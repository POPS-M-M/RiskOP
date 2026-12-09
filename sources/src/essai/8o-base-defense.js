/* ===== RISK OP essai : plan de défense des îles au combat (9-10 déc.) =====
   Demande : « niveau level design de la tactique, inspire-toi de Clash of Clans, teste et applique ».
   Repris du genre (mécaniques, pas d'images ni de noms) : une base défendue a un cœur (le cercle doré de l'objectif), une enceinte
   percée de portes qui fait passer l'attaque par des entonnoirs, des tours qui tirent seules et qu'il faut abattre au corps à corps,
   et un bilan en étoiles (★ 50 % de destruction, ★ objectif pris, ★ destruction totale).
   - Ville ou capitale : palissade à 3 cases du cœur (porte face à l'attaque et une par flanc) + 1 tour par niveau de ville (2 à 3).
   - Île tenue sans ville : une tour de guet, pas de palissade. Île sauvage (habitants sans ville) : rien.
   - Si la palissade coupe le chemin vers le cœur, elle est retirée (les tours restent).
   Les cases de palissade et de tour sont fermées au passage (k 'mur' / 'tour') : le pathfinding passe par les portes.
   Calcul automatique de la carte inchangé ; les combats rejoués (8f) cherchent toujours une graine qui donne le même vainqueur.
   localStorage rk-base=0 coupe le module. */
const BD={on:localStorage.getItem('rk-base')!=='0',actif:true,tir:1.8,portee:5.2,coup:.26,pv:10,abat:.12};
function bdPlan(t,M){
  const lvl=t.city?Math.min(3,Math.max(1,t.city.lvl|0)):0,ville=!!(t.city||t.capital);
  if(!ville&&t.owner<0)return null;
  const T=M.T,W=M.W,H=M.H,mid=Math.floor(H/2);
  /* même cœur que rtNew */
  let O=null;for(let i=2;i<7&&!O;i++)for(const dj of [0,1,-1,2,-2,3,-3]){const c=T[i][mid+dj];if(c&&c.k==='libre'){O=c;break;}}
  if(!O){let bd=1e9;for(const r of T)for(const c of r){if(!(c.k==='libre'||c.k==='couvert'))continue;const d=(c.i-3)**2+(c.j-(H-1)/2)**2;if(d<bd){bd=d;O=c;}}}   /* comme M.near de rtNew */
  if(!O)return null;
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
  return (plan.murs.length||plan.tours.length)?plan:null;
}
if(BD.on){
  const m0=rtMap;rtMap=function(t,f){const M=m0.apply(this,arguments);if(M&&BD.actif){try{M.base=bdPlan(t,M);}catch(e){console.warn('plan de défense :',e);M.base=null;}}return M;};
  /* tours : tir automatique sur le groupe d'attaque le plus proche ; abattues par les attaquants au contact */
  const s0=rtStep;rtStep=function(R){s0(R);const B=R.M&&R.M.base;if(!B||R.end)return;const dt=RT.DT;
    for(const T of B.tours){if(T.abat)continue;
      /* dégâts reçus : groupes d'attaque (et commandants) au contact de la tour */
      for(const g of R.G){if(g.sd!==0||!rtAlive(g)||g.state==='deroute')continue;const d=Math.hypot(g.cx-T.x,g.cy-T.y);if(d>(g.hero?1.6:1.9))continue;
        const U=g.hero?null:RT_U[g.kind];const v=g.hero?(RT_H[g.hero].atk*.06):(BD.abat*Math.min(g.n,10)*U.atk*(U.rng?.4:1));T.pv-=v*dt;}
      if(T.pv<=0){T.abat=true;T.pv=0;T.c.k='bloque';rtLog(R,'Une tour de la défense est abattue.');R.fx.push({k:'poussiere',p:[T.x,T.y,T.z+.4],t0:R.t,t1:R.t+.9});continue;}
      T.cd-=dt;if(T.cd>0)continue;
      let best=null,bd=1e9;for(const g of R.G){if(g.sd!==0||!rtAlive(g))continue;const d=Math.hypot(g.cx-T.x,g.cy-T.y);if(d<=BD.portee&&d<bd){bd=d;best=g;}}
      if(!best){T.cd=.3;continue;}T.cd=BD.tir;
      const L=rtSolV(best),o=L.length?L[Math.floor(R.rnd()*L.length)]:{x:best.cx,y:best.cy,z:R.M.z(best.cx,best.cy)},t0=R.t,a=[T.x,T.y,T.z+2.1];
      R.fx.push({k:'eclair',p:a,t0,t1:t0+.12},{k:'boulet',a,b:[o.x,o.y,(o.z||0)+.4],t0,t1:t0+.55},{k:'impact',p:[o.x,o.y,(o.z||0)+.4],t0:t0+.55,t1:t0+.8});
      rtHurt(R,best,RT.K.dmg*BD.coup*10*(.85+.3*R.rnd())*(best.form==='disperse'?RT.K.disp:1),null,'tir','front',.55);}};
  /* bilan en étoiles, ajouté à la raison de fin */
  const e0=rtEnd;rtEnd=function(R,w,why){const s=bdEtoiles(R,w);R.etoiles=s;return e0.call(this,R,w,s?s.txt+' · '+why:why);};
  const pf0=pxFlush;pxFlush=function(c,now,opt){try{bdDraw();}catch(e){console.warn('plan de défense (affichage) :',e);}return pf0(c,now,opt);};
}
function bdEtoiles(R,w){const D=R.G.filter(g=>g.sd===1&&!g.hero),n0=D.reduce((a,g)=>a+g.n0,0),n=D.reduce((a,g)=>a+(g.sorti?0:Math.max(0,g.n)),0);
  const B=R.M&&R.M.base,t0=B?B.tours.length:0,ta=B?B.tours.filter(q=>q.abat).length:0;
  const pct=Math.round(100*(t0?((n0?1-n/n0:1)*.7+(ta/t0)*.3):(n0?1-n/n0:1)));
  const s=(pct>=50?1:0)+(w===0?1:0)+(pct>=100?1:0);
  return {n:s,pct,txt:'★'.repeat(s)+'☆'.repeat(3-s)+' '+pct+' %'};}
/* affichage : palissade et tours (planche de décors « forteresse » des arènes), bandeau de la base */
function bdDraw(){const R=RT.run,B=R&&R.M&&R.M.base,hud=document.getElementById('bd-hud');
  if(!B||!R.cam){if(hud)hud.hidden=true;return;}
  const as=typeof areAsset==='function'?areAsset('forteresse'):null,D=typeof ARE_DATA!=='undefined'?ARE_DATA.forteresse:null;
  if(as&&D){const hs=n=>D.props[n].upp/(TRP_H/D.ref);
    for(const c of B.murs){if(c.k!=='mur')continue;trpPush({asset:as,x:c.x,y:c.y,z:c.z,anim:'mur',t:0,al:1,hs:hs('mur')*.5,dec:true,ow:.55});}
    for(const T of B.tours){if(T.abat){trpPush({asset:as,x:T.x,y:T.y,z:T.z,anim:'caisse',t:0,al:1,hs:hs('caisse')*.9,dec:true,ow:.3});continue;}
      const f=T.pv<T.pv0&&(R.rT*8|0)%2&&T.pv/T.pv0<.35?.35:0;
      trpPush({asset:as,x:T.x,y:T.y,z:T.z,anim:'tour',t:0,al:1,hs:hs('tour')*.62,dec:true,ow:.6,flash:f});}}
  let h=hud;if(!h){h=document.createElement('div');h.id='bd-hud';document.body.appendChild(h);
    const st=document.createElement('style');st.textContent='#bd-hud{position:fixed;left:50%;top:116px;transform:translateX(-50%);z-index:30;background:rgba(16,16,19,.88);border:1px solid #2c2c33;border-radius:9px;padding:4px 10px;color:#eee;font:600 12px system-ui,sans-serif;pointer-events:none}#bd-hud b{color:#f5c518;letter-spacing:1px}';document.head.appendChild(st);}
  const E=R.etoiles||bdEtoiles(R,R.end?R.end.w:1),ta=B.tours.filter(q=>q.abat).length;
  const k=E.pct+'|'+ta+'|'+(R.end?1:0);if(h.dataset.k!==k){h.dataset.k=k;h.innerHTML='Base défendue · tours '+(B.tours.length-ta)+' / '+B.tours.length+(B.murs.length?' · palissade':'')+' · destruction '+E.pct+' % · <b>'+(R.end?E.txt.split(' ')[0]:'★'.repeat(Math.min(2,(E.pct>=50?1:0)))+'☆'.repeat(3-Math.min(2,(E.pct>=50?1:0))))+'</b>';}
  h.hidden=false;}
/* essais : BD.essai('Alabasta', 20) → mêmes combats avec et sans plan de défense (attaque 54 contre défense 60 + un commandant de chaque côté si possible) */
BD.essai=function(nom,n,opt){opt=opt||{};const t=terrs.find(q=>q.name===nom);if(!t)return null;const f=terrs[t.nb[0]];const o0=t.owner,c0=t.city;
  if(opt.ville){t.city=t.city||{lvl:opt.ville};}
  const sp={demo:true,t,f,stance:0,camps:[{pid:0,fac:'pirate',name:'A',u:opt.uA||{guerrier:36,archer:12,elite:6},heroes:[]},{pid:1,fac:'marine',name:'D',u:opt.uD||{guerrier:40,lancier:8,archer:12},heroes:[]}]};
  const res={};
  try{for(const av of [false,true]){BD.actif=av;const o={w0:0,t:0,et:[0,0,0,0],murs:0,tours:0,abat:0};
    for(let k=0;k<n;k++){const R=rtNew({spec:sp,seed:500+k,ai:[true,true]});if(!R)return null;rtRunAuto(R);o.w0+=R.end.w===0;o.t+=R.end.t;{const w=R.end.why.replace(/^[★☆]+ \d+ % · /,'').replace(/\(.*?\)/g,'').slice(0,40);(o.pq||(o.pq={}))[w]=(o.pq[w]||0)+1;}
      if(R.etoiles)o.et[R.etoiles.n]++;const B=R.M.base;if(B){o.murs=B.murs.length;o.tours=B.tours.length;o.abat+=B.tours.filter(q=>q.abat).length;}}
    o.t=Math.round(o.t/n);res[av?'base':'sans']=o;}}
  finally{BD.actif=true;t.owner=o0;t.city=c0;}
  return res;};
BD.trace=function(nom,sd){const t=terrs.find(q=>q.name===nom),f=terrs[t.nb[0]],c0=t.city;t.city=t.city||{lvl:2};
  const sp={demo:true,t,f,stance:0,camps:[{pid:0,fac:'pirate',name:'A',u:{guerrier:36,archer:12,elite:6},heroes:[]},{pid:1,fac:'marine',name:'D',u:{guerrier:40,lancier:8,archer:12},heroes:[]}]};
  const R=rtNew({spec:sp,seed:sd||500,ai:[true,true]});t.city=c0;R.aiOn=[true,true];R.toutAuto=true;R.deploy=false;const L=[];
  const B=R.M.base,map=R.M.T.map(r=>r.map(c=>c===B.O?'O':c.k==='mur'?'#':c.k==='tour'?'T':c.k==='libre'?'.':c.k==='couvert'?',':c.k==='eau'?'~':'X').join('')).join('\n');
  let q=0;while(!R.end&&q++<1200){rtStep(R);if(q%100===0)L.push(R.t.toFixed(0)+' '+R.G.map(g=>(g.sd?'D':'A')+g.kind.slice(0,3)+':'+g.n.toFixed(0)+':'+g.state.slice(0,4)+':m'+g.m.toFixed(0)+':'+(g.q[0]?g.q[0].k.slice(0,4):'-')+'@'+R.M.ij(g.cx,g.cy).map(v=>v.toFixed(0)).join(',')).join(' '));}
  return {map,L,end:R.end&&R.end.why};};
window.__BD=BD;
