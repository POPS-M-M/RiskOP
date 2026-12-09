/* ================= LEVEL DESIGN DE LA COURSE (version test) =================
   Revu d'après des parties complètes jouées par l'IA dans le vrai jeu (5 sièges IA, rythme Standard, 90 min de jeu max,
   banc Playwright hors dépôt) :
   - disposition d'avant : 12 parties sur 12 finies sans vainqueur ; la Marine (Enies Lobby) avait la moitié Est de la carte
     pour elle seule (27 des 53 îles plus proches d'elle que d'un autre siège) pendant que la Révolution (Île de Winner) et
     les trois équipages se gênaient à l'Ouest : la Révolution restait bloquée entre 0 et 6 îles ;
   - Révolution au Royaume de Kamabakka (île de Momoiro, royaume d'Ivankov [C] ; c'est déjà la capitale révolutionnaire de la
     partie classique) : elle part près des îles de la Marine qu'elle doit libérer, les équipages ont l'Ouest pour leur course ;
   - 5 routes courtes ajoutées entre îles voisines non reliées (73 à 80 unités, aucune ne frôle une autre île, aucune ne
     traverse une Calm Belt) : moins de culs-de-sac, plus de chemins de contournement.
   Rien d'autre ne bouge : positions et formes des îles, règles, objectifs, sauvegardes, partie classique et build public.
   localStorage rk-ld=0 (bouton « Carte ») : disposition d'avant, pour comparer. */
const LD={on:(()=>{try{return localStorage.getItem('rk-ld')!=='0';}catch(_){return true;}})(),
  caps:{revo:'Royaume de Kamabakka'},
  liens:[['Île des Hommes-Poissons','Marineford'],['Royaume de Kamabakka','Île de Drum'],['Impel Down','Weatheria'],['Jaya','Île de Karakuri'],['Elbaph','Onigashima']],
  avant:{}};
for(const s of CS.SEATS)LD.avant[s.k]=s.cap;
function ldCaps(){for(const s of CS.SEATS)s.cap=LD.on&&LD.caps[s.k]||LD.avant[s.k];}
function ldLiens(){
  if(!LD.on||!terrs||!terrs.length)return;
  for(const [a,b] of LD.liens){
    const A=terrs.find(t=>t.name===a),B=terrs.find(t=>t.name===b);if(!A||!B)continue;
    if(!A.nb.includes(B.id)){A.nb.push(B.id);B.nb.push(A.id);}
    if(!routes.some(r=>(r[0]===A.id&&r[1]===B.id)||(r[0]===B.id&&r[1]===A.id)))routes.push([A.id,B.id,0]);
  }
}
ldCaps();
/* routes : à chaque nouvelle carte (accueil, partie lancée) et avant les distances de la Course (CS.init, aussi au chargement d'une sauvegarde) */
{const n0=newGame;newGame=function(){const r=n0.apply(this,arguments);if(CS.only)ldLiens();return r;};}
{const i0=CS.init;CS.init=function(o){ldLiens();return i0.call(this,o);};}
function ldBtn(){let b=document.getElementById('ld-btn');
  if(!b){b=document.createElement('button');b.id='ld-btn';b.type='button';
    b.addEventListener('click',e=>{e.stopPropagation();LD.on=!LD.on;try{localStorage.setItem('rk-ld',LD.on?'1':'0');}catch(_){}ldCaps();ldBtn();
      if(!started){try{CS.backdrop(seed);}catch(_){}try{showIntro();}catch(_){}}else toast('Carte '+(LD.on?'revue':'d\'avant')+' : prise en compte à la prochaine partie.');});
    document.body.appendChild(b);
    const st=document.createElement('style');st.textContent='#ld-btn{position:fixed;right:14px;bottom:198px;z-index:9999;font:600 12px system-ui,sans-serif;padding:7px 11px;border-radius:9px;border:1px solid #f2c75c;background:#000c;color:#f2c75c;cursor:pointer}#ld-btn[aria-pressed="false"]{border-color:#8aa;color:#cde}body.rtrun #ld-btn,body.tacrun #ld-btn{bottom:auto;top:226px;right:14px}';document.head.appendChild(st);}
  b.textContent='Carte : '+(LD.on?'revue':'d\'avant');
  b.title='Course : départ de la Révolution au Royaume de Kamabakka et 5 routes courtes en plus (revue), ou disposition d\'avant. Change à la prochaine partie.';
  b.setAttribute('aria-pressed',LD.on?'true':'false');}
if(CS.only){ldBtn();
  /* l'accueil a été préparé avant ce module : on le refait avec les départs et les routes revus */
  if(LD.on&&!started){try{CS.backdrop(seed);}catch(err){console.warn('level design',err);}}}
window.__LD=LD;
