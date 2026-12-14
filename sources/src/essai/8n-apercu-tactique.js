/* ===== RISK OP essai : aperçu en direct dans l'Entraînement (9 déc.) =====
   Demande : « un aperçu en temps réel de quand on change les compositions tactiques, pour savoir comment ça sera après en bataille ».
   Le combat d'entraînement (même île, mêmes troupes, même adversaire que « Lancer le combat d'entraînement ») est joué par le vrai
   moteur du combat temps réel (rtNew / rtStep de 81, avec formation, tactiques et attaques équipées appliquées par 8k), vu de dessus,
   à vitesse ×3, en boucle. À chaque changement (formation, tactique, attaque, niveau), l'aperçu repart avec le même tirage, et le même
   combat est aussi joué jusqu'au bout sans affichage pour donner l'issue. Rien n'est modifié dans la partie (spec demo).
   localStorage rk-apercu=0 coupe l'aperçu. */
const AP={on:localStorage.getItem('rk-apercu')!=='0',R:null,res:null,key:'',raf:0,last:0,pauseT:0,seed:4242};
function apSpec(){try{return typeof entSpec==='function'?entSpec():null;}catch(_){return null;}}
function apKey(){const p=players[ME];if(!p)return '';const e=p.x&&p.x.ent;return JSON.stringify([e||null,chActive(chOwnedBy(ME)).map(i=>[i,CH[i].lv,!!CH[i].hurt]),(entIle()||{}).id]);}
function apNew(){const sp=apSpec();if(!sp)return null;const R=rtNew({spec:sp,seed:AP.seed,ai:[true,true]});if(!R)return null;R.aiOn=[true,true];R.toutAuto=true;R.deploy=false;R.paused=false;return R;}
function apReset(force){
  const k=apKey();if(!force&&k===AP.key&&AP.R)return;AP.key=k;
  try{AP.R=apNew();}catch(e){AP.R=null;console.warn('aperçu tactique :',e);}
  AP.res=null;
  try{const R2=apNew();if(R2){const t0=performance.now();rtRunAuto(R2);AP.res=apBilan(R2);AP.res.ms=Math.round(performance.now()-t0);}}catch(e){console.warn('aperçu tactique (issue) :',e);}
  AP.pauseT=0;apTexte();
}
function apBilan(R){const L=sd=>R.G.filter(g=>g.sd===sd&&!g.hero),n=sd=>Math.round(L(sd).reduce((a,g)=>a+(g.sorti?0:Math.max(0,g.n)),0)),n0=sd=>Math.round(L(sd).reduce((a,g)=>a+g.n0,0));
  const H=R.G.filter(g=>g.sd===0&&g.hero);
  return {et:R.etoiles?R.etoiles.txt:'',w:R.end?R.end.w:1,why:R.end?R.end.why:'',t:R.end?R.end.t:R.t,m:n(0),m0:n0(0),e:n(1),e0:n0(1),h:H.filter(g=>rtAlive(g)).length,h0:H.length};}
function apMin(t){t=Math.round(t);return Math.floor(t/60)+' min '+String(t%60).padStart(2,'0');}
function apTexte(){const el=document.getElementById('ent-ap-r');if(!el)return;const r=AP.res;
  if(!r){el.innerHTML='<small class="ent-n">Aperçu indisponible (il faut une île à vous et le rendu 3D).</small>';return;}
  el.innerHTML='<b class="'+(r.w===0?'ap-ok':'ap-ko')+'">'+(r.w===0?'Victoire':'Défaite')+'</b> en '+apMin(r.t)
    +(r.et?' '+r.et:'')+' · vos troupes '+r.m+' / '+r.m0+' · adversaire '+r.e+' / '+r.e0+(r.h0?' · commandants debout '+r.h+' / '+r.h0:'')
    +'<small class="ent-n">'+entE(r.why.replace(/^[★☆]+ \d+ % · /,''))+'</small>';}
/* dessin vu de dessus : votre camp à gauche, l'objectif (cercle doré) à droite */
function apDraw(){
  const cv=document.getElementById('ent-ap'),R=AP.R;if(!cv)return false;const x=cv.getContext('2d');
  const dpr=Math.min(2,window.devicePixelRatio||1),Wc=cv.clientWidth|0,Hc=cv.clientHeight|0;if(!Wc||!Hc)return true;
  if(cv.width!==Math.round(Wc*dpr)||cv.height!==Math.round(Hc*dpr)){cv.width=Math.round(Wc*dpr);cv.height=Math.round(Hc*dpr);}
  x.setTransform(dpr,0,0,dpr,0,0);x.fillStyle='#0d1a24';x.fillRect(0,0,Wc,Hc);if(!R)return true;
  const M=R.M,W=M.W,H=M.H,cs=Math.min(Wc/W,Hc/H),ox=(Wc-cs*W)/2,oy=(Hc-cs*H)/2;
  const P=(i,j)=>[ox+(W-1-i+.5)*cs,oy+(j+.5)*cs],Pw=(wx,wy)=>{const [i,j]=M.ij(wx,wy);return P(i,j);};
  for(const r of M.T)for(const c of r){const [px,py]=P(c.i,c.j);
    x.fillStyle=c.k==='mur'?'#b98a4e':c.k==='tour'?'#7a6a58':!M.pass(c)?(c.k==='eau'||c.wet?'#1f4a66':'#4a4036'):c.k==='couvert'?'#3d6a34':c.haut?'#9a8a5a':'#7d8a52';
    x.fillRect(px-cs/2+.5,py-cs/2+.5,cs-1,cs-1);}
  const B=M.base;if(B)for(const T of B.tours){const [px,py]=Pw(T.x,T.y);x.beginPath();x.arc(px,py,cs*.42,0,6.283);x.fillStyle=T.abat?'#555':'#e8c35a';x.fill();
    if(!T.abat){x.fillStyle='#2b2b2b';x.fillRect(px-cs*.45,py-cs*.72,cs*.9,3);x.fillStyle='#7bd88f';x.fillRect(px-cs*.45,py-cs*.72,cs*.9*T.pv/T.pv0,3);}}
  const O=R.obj,[qx,qy]=Pw(O.x,O.y),rr=RT.OBJR*cs/M.S;
  x.strokeStyle='rgba(245,197,24,.9)';x.lineWidth=2;x.beginPath();x.arc(qx,qy,rr,0,6.283);x.stroke();
  x.fillStyle='rgba(245,197,24,'+(.12+.3*Math.min(1,R.hold/RT.HOLD))+')';x.fill();
  for(const g of R.G){const col=g.sd===0?'#59a8ff':'#ff5a5f';
    if(g.hero){const s=g.sol[0];if(!s||s.dead)continue;const [px,py]=Pw(s.x,s.y);
      x.beginPath();x.arc(px,py,Math.max(5,cs*.42),0,6.283);x.fillStyle=col;x.fill();x.lineWidth=2;x.strokeStyle='#f5c518';x.stroke();
      x.fillStyle='#111';x.font='700 '+Math.max(8,cs*.5|0)+'px system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(String(g.hero)[0],px,py+.5);
      if(g.cast){x.strokeStyle='rgba(255,220,120,.8)';x.beginPath();x.arc(px,py,cs*1.6,0,6.283);x.stroke();}
      continue;}
    x.fillStyle=g.state==='deroute'?'rgba(200,200,200,.6)':col;
    for(const s of g.sol){if(s.dead)continue;const [px,py]=Pw(s.x,s.y);x.fillRect(px-1.6,py-1.6,3.2,3.2);}}
  x.fillStyle='rgba(255,255,255,.85)';x.font='600 11px system-ui,sans-serif';x.textAlign='left';x.textBaseline='top';
  x.fillText(apMin(R.t)+(R.end?' · '+(R.end.w===0?'victoire':'défaite'):'')+' · ×3',6,5);
  return true;}
function apLoop(now){
  AP.raf=0;if(!AP.on||!ENT.open)return;
  const dt=Math.min(.1,AP.last?(now-AP.last)/1000:0);AP.last=now;const R=AP.R;
  if(R){if(!R.end){let n=Math.round(dt*3/RT.DT);while(n-->0&&!R.end)rtStep(R);}
    else{AP.pauseT+=dt;if(AP.pauseT>2.5){AP.R=apNew();AP.pauseT=0;}}}
  if(!apDraw())return;
  AP.raf=requestAnimationFrame(apLoop);}
function apStart(){if(!AP.on)return;apReset(false);if(!AP.raf){AP.last=0;AP.raf=requestAnimationFrame(apLoop);}apTexte();}
if(AP.on&&typeof entHTML==='function'){
  const h0=entHTML;entHTML=function(){const h=h0.apply(this,arguments);
    const sec='<section class="ent-ap-s"><h3>Aperçu en direct</h3><p class="ent-n">Le combat d\'entraînement joué par le moteur des batailles, vu de dessus : <b style="color:#59a8ff">vous</b> à gauche, <b style="color:#ff5a5f">l\'adversaire</b> autour de l\'objectif doré. Change une formation, une tactique ou une attaque : l\'aperçu repart aussitôt.</p>'
      +'<canvas id="ent-ap"></canvas><div id="ent-ap-r"></div><small class="ent-n">Même tirage à chaque essai, pour comparer. Un vrai combat dépend en plus de l\'île, des troupes et de l\'adversaire réels.</small></section>';
    return h.replace('<aside class="ent-side">','<aside class="ent-side">'+sec);};
  const r0=entRender;entRender=function(){const r=r0.apply(this,arguments);try{apStart();}catch(e){console.warn('aperçu tactique :',e);}return r;};
  const s=document.createElement('style');
  s.textContent='#op-ent .ent-ap-s{order:-2;position:sticky;top:0;z-index:3;background:#17171b;box-shadow:0 8px 14px rgba(0,0,0,.45)}#op-ent .ent-ap-s canvas{display:block;width:100%;aspect-ratio:20/14;max-height:38vh;border-radius:10px;border:1px solid #2c2c33;background:#0d1a24;margin:6px 0}@media (max-height:900px){#op-ent .ent-ap-s{position:static}}'
    +'#ent-ap-r{font-weight:600}#ent-ap-r .ap-ok{color:#7bd88f}#ent-ap-r .ap-ko{color:#ff7a6a}';
  document.head.appendChild(s);
}
window.__AP=AP;
