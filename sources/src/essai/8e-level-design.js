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
  /* 9 déc. : essayé aussi Karai Bari–La Ruche et Green Bit–Zou (3e route pour les départs pirates) : retiré, ces routes rapprochaient
     les deux équipages (3 → 2 îles) et le banc ne bougeait pas (Marine 9, Révolution 5, équipages 6 sur 20). */
  liens:[['Île des Hommes-Poissons','Marineford'],['Royaume de Kamabakka','Île de Drum'],['Impel Down','Weatheria'],['Jaya','Île de Karakuri'],['Elbaph','Onigashima']],
  /* règles « Autorité » (par défaut) avec la Révolution à Kamabakka : la Révolution gagnait 15 parties sur 20 et la Marine 0.
     Réglage retenu sur le banc du PC (40 parties, graines 501-520 et 601-620) : îles tenues par la Révolution sans effet sur l'Autorité
     (au lieu de -0,003/s chacune), bases de la Marine ×1,75 (0,0061/s au lieu de 0,0035) → Révolution 16, Marine 11, équipages 11
     (5/3/3), sans vainqueur 2. Essayés aussi : ×1,5 (Marine 6, Révolution 13, équipages 17, aucun 4) et ×2 (15 / 7 / 12 / 6). */
  aut:{base:1.75,revoIsl:0},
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
/* IA des équipages (Course) : un équipage IA bloqué dans sa course (aucune île tenue sur ou à côté d'un Ponéglyphe qu'il lui reste
   à déchiffrer, ou Lodestar tenue par un autre) déclare la guerre au camp qui lui barre le passage, s'il n'en mène pas déjà une.
   Avant : la diplomatie de l'IA ne regarde que les rapports de force ; les équipages restaient en paix avec le camp posté devant
   leur Ponéglyphe et la partie finissait sans vainqueur (19 parties sur 40 sur le banc du PC, graines 301-320 et 401-420). Après : 6 sur 40, victoires 10 / 10 / 14 entre les trois équipages.
   Joueur humain : rien ne change, il décide lui-même de ses guerres. */
function ldAcces(p){
  if(!LD.on||!CS.on||!CS.S||p.human||!p.alive||time<170*PK)return;const S=CS.S[p.id];if(!S||S.role!=='pirate')return;
  if(time-(p.ldT||0)<30)return;p.ldT=time;
  /* 9 déc. : un équipage déjà en guerre restait en paix avec le camp posté sur son DERNIER Ponéglyphe (ou sur Lodestar) et la partie
     finissait au chrono (victoire Marine 8 fois sur 20). Fin de course : il déclare quand même, s'il ne mène pas déjà 2 guerres. */
  const wars=players.filter(q=>q.alive&&q.id!==p.id&&rel[p.id][q.id]==='war').length,fin=S.dec.filter(v=>v===null).length<=1;
  if(wars>=(fin?2:1))return;
  const need=CS.PONE.filter((id,k)=>S.dec[k]===null&&!CS.decOK(p.id,k));
  const tg=need.length?need:(S.dec.every(v=>v!==null)&&terrs[CS.LS].owner!==p.id?[CS.LS]:[]);
  const cand=new Map();
  for(const id of tg)for(const z of [id,...terrs[id].nb]){const o=terrs[z].owner;if(o<0||o===p.id)continue;if(terrs.some(m=>m.owner===p.id&&m.nb.includes(z)))cand.set(o,(cand.get(o)||0)+1);}
  let best=-1,bs=0;for(const [o,n] of cand)if(rel[p.id][o]==='peace'&&n>bs){bs=n;best=o;}
  /* 9 déc. : Ponéglyphe restant loin (banc cloud : Amazon Lily, Sabaody ou Cap des Jumeaux tenus par la Révolution, à 3-4 îles d'un
     équipage du Nouveau Monde) : aucune île voisine, donc aucun camp « bloquant » trouvé, et l'équipage restait en paix avec tous
     ceux qui tenaient le chemin. On suit le plus court chemin et on vise le premier camp en paix qui le tient.
     Banc cloud, 20 parties (graines 1-20, Autorité, IA seule) : avant Marine 10 (dont 8 au chrono), Révolution 5, équipages 4, aucun 1 ;
     après Marine 3 (1 au chrono), Révolution 4, équipages 12 (Ohara 6, Karai Bari 2, Green Bit 4), aucun 1. */
  if(best<0&&tg.length){
    const goal=new Set();for(const id of tg){goal.add(id);for(const z of terrs[id].nb)goal.add(z);}
    const par=new Map(),q=[];for(const t of terrs)if(t.owner===p.id){par.set(t.id,-1);q.push(t.id);}
    let end=-1;while(q.length&&end<0){const u=q.shift();for(const v of terrs[u].nb){if(par.has(v))continue;par.set(v,u);if(goal.has(v)){end=v;break;}q.push(v);}}
    const path=[];for(let x=end;x>=0&&terrs[x].owner!==p.id;x=par.get(x))path.unshift(x);
    for(const x of path){const o=terrs[x].owner;if(o<0)continue;if(rel[p.id][o]==='peace')best=o;break;}
  }
  if(best>=0)declareWar(p.id,best);}
{const a0=aiThink;aiThink=function(p){const r=a0.apply(this,arguments);try{ldAcces(p);}catch(e){console.warn('level design (IA) :',e);}return r;};}
window.__LD=LD;
