/* ---------- caméra qui s'incline quand on s'approche (09/12/2026) ----------
   Vue de carte (zoom ≤ 4) : plongée inchangée (W3.cam.pitch, .95 par défaut) pour lire les mers et les routes.
   En s'approchant d'une île (zoom 4 → 22), la caméra s'abaisse progressivement de .33 rad : on voit les falaises,
   les reliefs et les bâtiments de profil, comme une vue de ville, sans toucher à l'inclinaison choisie au clic droit.
   La cible au centre de l'écran ne bouge pas (seul l'œil descend) ; le pan et le clic utilisent la même caméra.
   localStorage rk-incl=0 coupe l'effet. */
const INCL={on:(()=>{try{return localStorage.getItem('rk-incl')!=='0';}catch(_){return true;}})(),k0:4,k1:22,d:.33,min:.5};
function inclPitch(p){if(!INCL.on||typeof V==='undefined')return p;
  const k=V.k||1;if(k<=INCL.k0)return p;
  let u=Math.log(k/INCL.k0)/Math.log(INCL.k1/INCL.k0);u=Math.max(0,Math.min(1,u));u=u*u*(3-2*u);
  return Math.max(Math.min(p,INCL.min),p-INCL.d*u);}
W3.inclP=inclPitch;   /* lu par w3Cam (61-monde3d.js) quand l'appel ne fixe pas l'angle */
window.__INCL=INCL;
