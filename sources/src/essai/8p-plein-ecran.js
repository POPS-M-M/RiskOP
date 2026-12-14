/* ===== RISK OP essai : carte plein écran (14 déc.) =====
   Constat sur le PC de chef : la carte garde le format 1400×860 « contenu » dans la fenêtre, d'où des bandes noires
   (≈ 80 px de chaque côté en 1920×1080, 236 px en 1920×889). Ici la carte « couvre » la fenêtre (même format, plus grande, centrée) :
   le surplus dépasse hors de l'écran, et le cadrage (clampV) laisse aller la vue jusqu'à ce surplus pour que les bords de la carte
   restent atteignables. Clics, molette et glisser passent déjà par getBoundingClientRect : rien à changer de ce côté.
   Le panneau du combat temps réel est ramené à la partie visible (sinon son bandeau du haut sortait de l'écran).
   Interrupteur : localStorage rk-plein=0 revient aux bandes noires. */
const PLEIN={on:(()=>{try{return localStorage.getItem('rk-plein')!=='0';}catch(_){return true;}})(),cx:0,cy:0};
function pleinCouvre(){
  const wrap=document.getElementById('mapwrap');if(!wrap)return;const ww=wrap.clientWidth,wh=wrap.clientHeight;if(!ww||!wh)return;
  const cw=Math.max(ww,wh*W/H),ch=cw*H/W;
  canvas.style.width=cw+'px';canvas.style.height=ch+'px';
  const dpr=Math.min(window.devicePixelRatio||1,2);ui.cssW=cw;canvas.width=Math.round(cw*dpr);canvas.height=Math.round(ch*dpr);S=canvas.width/W;
  PLEIN.cx=(cw-ww)/2/cw;PLEIN.cy=(ch-wh)/2/ch;   /* part de la carte cachée de chaque côté (fraction de la largeur / hauteur) */
  clampV();dirty=true;}
if(PLEIN.on){
  {const r0=resize;resize=function(){r0.apply(this,arguments);pleinCouvre();};}
  window.addEventListener('resize',pleinCouvre);   /* l'écouteur d'origine garde l'ancienne fonction : on passe après lui */
  {const c0=clampV;clampV=function(){const x=V.x,y=V.y;c0.apply(this,arguments);V.x=x;V.y=y;const mx=PLEIN.cx*W/V.k,my=PLEIN.cy*H/V.k;
    V.x=clamp(V.x,-mx,W-W/V.k+mx);V.y=clamp(V.y,-my,H-H/V.k+my);};}
  /* panneau du combat : partie visible du canevas seulement */
  {const u0=rtUI;rtUI=function(R){const out=u0.apply(this,arguments);const el=R&&document.getElementById('rt-ui');
    if(el){const rc=W3.cv.getBoundingClientRect(),l=Math.max(0,rc.left),t=Math.max(0,rc.top),r=Math.min(innerWidth,rc.right),b=Math.min(innerHeight,rc.bottom);
      el.style.cssText='left:'+l+'px;top:'+t+'px;width:'+(r-l)+'px;height:'+(b-t)+'px';}
    return out;};}
  pleinCouvre();
}
