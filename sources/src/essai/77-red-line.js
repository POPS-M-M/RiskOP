/* RISK OP — Red Line en relief (version test, 08/12/2026), carte 3D seulement.
   [C] Red Line : continent en anneau fait d'une roche rougeâtre, le plus haut et le plus grand du monde, infranchissable sauf par
   Reverse Mountain, Mary Geoise (Red Port) et le trou de l'Île des Hommes-Poissons (One Piece Wiki « Red Line »).
   [I] hauteur réduite pour la carte, falaises à strates, plateau ; le mur s'ouvre et s'abaisse autour des îles posées dessus
   (Mary Geoise, Cap des Jumeaux, Sabaody, Île des Hommes-Poissons) pour ne jamais les cacher. Même bande que la carte d'origine
   (x = RL_X ± RL_HW) : aucune coordonnée, zone ou règle ne change ; le mur n'est pas cliquable. */
const RLW={buf:null,n:0,gl:null};
function rlwBuild(){
  const P=[],N=[],Cl=[],Tw=[],X0=RL_X,STEP=2,Y0=-520,Y1=1380;
  const isl=terrs.filter(t=>Math.abs(t.x-X0)<RL_HW+t.rad*.6);
  const hm=y=>{let k=1;for(const t of isl){const dd=Math.abs(y-t.y)-t.rad*1.02;k=Math.min(k,Math.max(0,Math.min(1,dd/18)));}return k*k*(3-2*k);};
  const nz=(a,b)=>{const s=Math.sin(a*12.9898+b*78.233)*43758.5453;return s-Math.floor(s);};
  const sm=(y,f,o)=>{const a=y*f+o,i=Math.floor(a),t=a-i,u=t*t*(3-2*t);return nz(i,o)*(1-u)+nz(i+1,o)*u;};
  /* profil d'une face (de la mer au plateau) : [écart à l'axe, fraction de hauteur] */
  const PR=[[RL_HW+5,-.12],[RL_HW+2.6,.05],[RL_HW+1.2,.32],[RL_HW+.4,.6],[RL_HW-.6,.86],[RL_HW-2.2,1]];
  const STR=[[.69,.27,.18],[.78,.35,.22],[.6,.22,.15],[.82,.42,.26],[.71,.3,.2]];
  const col=(z,top)=>{if(top)return [.62,.3,.22];const c=STR[((Math.floor(z/2.3)%5)+5)%5];return c;};
  const ring=y=>{const H=(10+4*sm(y,.03,1)+2*sm(y,.11,4))*hm(y);if(H<.4)return null;const L=[],R=[];
    for(let i=0;i<PR.length;i++){const [o,f]=PR[i],j=i?(sm(y,.045,10+i)-.5)*2.4+(sm(y,.21,30+i)-.5)*.5:0;L.push([X0-o-j,y,f<0?-1.2:f*H]);R.push([X0+o+j*.8,y,f<0?-1.2:f*H]);}
    return {L,R,H};};
  const tri=(a,b,c,ca,top)=>{const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz2=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz2)||1;nx/=l;ny/=l;nz2/=l;
    for(const p of [a,b,c]){P.push(p[0],p[1],p[2]);N.push(nx,ny,nz2);const k=ca(p[2]),q=.94+.12*nz(p[0]*3.1,p[1]*1.7);Cl.push(k[0]*q,k[1]*q,k[2]*q,1);Tw.push(1);}};
  let prev=null;
  for(let y=Y0;y<=Y1;y+=STEP){const r=ring(y);
    if(r&&prev){for(const s of ['L','R'])for(let i=0;i<PR.length-1;i++){const a=prev[s][i],b=prev[s][i+1],c=r[s][i+1],d=r[s][i],cf=z=>col(z,false);tri(a,b,c,cf);tri(a,c,d,cf);}
      const k=PR.length-1,cf=z=>col(z,true);tri(prev.L[k],prev.R[k],r.R[k],cf);tri(prev.L[k],r.R[k],r.L[k],cf);}
    else if(r&&!prev||!r&&prev){/* bout du mur : face de fermeture */const e=r||prev;for(let i=0;i<PR.length-1;i++){const cf=z=>col(z,false);tri(e.L[i],e.L[i+1],e.R[i+1],cf);tri(e.L[i],e.R[i+1],e.R[i],cf);}}
    prev=r;}
  return {P,N,Cl,Tw};}
function rlwDraw(c){
  const gl=W3.gl;if(!gl||!terrs.length)return;
  if(RLW.gl!==gl){RLW.gl=gl;RLW.buf=null;}
  if(!RLW.buf){const G=rlwBuild(),O=w3Shade(G,1.02);RLW.buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,RLW.buf);gl.bufferData(gl.ARRAY_BUFFER,O,gl.STATIC_DRAW);RLW.n=O.length/7;}
  const pr=W3.pI;gl.useProgram(pr);const u=n=>gl.getUniformLocation(pr,n);gl.uniform3f(u('off'),0,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,RLW.buf);const lp=gl.getAttribLocation(pr,'p'),lc=gl.getAttribLocation(pr,'c');gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp,3,gl.FLOAT,false,28,0);gl.enableVertexAttribArray(lc);gl.vertexAttribPointer(lc,4,gl.FLOAT,false,28,12);
  gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.drawArrays(gl.TRIANGLES,0,RLW.n);W3.tris=(W3.tris||0)+RLW.n/3;}
{const w3Draw_rl=w3Draw;w3Draw=function(c,now){w3Draw_rl(c,now);try{rlwDraw(c);}catch(err){console.warn('Red Line',err);}};}
window.__RLW=RLW;
