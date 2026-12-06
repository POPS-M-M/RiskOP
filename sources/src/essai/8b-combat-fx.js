/* ================= EFFETS DE COMBAT RENDUS DANS BLENDER (version test) =================
   Les explosions de boulets, le feu (Hiken, couvert qui brûle), la poussière, la fumée et les éclats de coups étaient dessinés par des halos
   lumineux. Ils sont remplacés par des animations image par image rendues dans Blender (art/scripts/fx_render.py, données 8b-fx-donnees.js),
   affichées par le même moteur que les sprites des troupes (77-troupes-sprites.js) : face caméra, à la profondeur du sol, cachées par les murs.
   Les sprites des planches ne changent pas. Rien n'est modifié dans la bataille : mêmes effets, mêmes instants (R.fx), seul le dessin change.
   Interrupteur : localStorage « rk-fxb » = '0' rend les halos d'origine. */
const FXB={on:true,n:0};
try{if(localStorage.getItem('rk-fxb')==='0')FXB.on=false;}catch(_){}
const FXB_REMPL={poussiere:1,feu:1,jet:1,impact:1,eclair:1,nuage:1,poing:1};
if(typeof rtFx==='function'){
  const rtFx0=rtFx;
  rtFx=function(R){
    if(!FXB.on||!TRP_DATA.fx_explosion)return rtFx0(R);
    /* les effets remplacés sont masqués le temps du dessin d'origine (halos), puis rendus en images Blender */
    const cach=[];for(const f of R.fx)if(FXB_REMPL[f.k]){cach.push([f,f.k]);f.k='~'+f.k;}
    try{rtFx0(R);}finally{for(const [f,k] of cach)f.k=k;}
    const rT=R.rT,M=R.M,G=TRP.glow||(TRP.glow=[]);let n=0;
    const push=(asset,x,y,z,t,sc,al)=>{trpPush({asset,x,y,z,anim:'joue',t,sc,al:al===undefined?1:al,fx:true});n++;};
    const lum=(x,y,z,r,a)=>G.push([x,y,z,r,.6,1,.62,.2,a]);   /* lueur chaude au sol sous le feu */
    for(const f of R.fx){if(rT<f.t0)continue;const d=rT-f.t0,u=(rT-f.t0)/(f.t1-f.t0);
      if(f.k==='poussiere'){   /* impact de boulet : explosion + sable soulevé (l'explosion dure plus que le halo d'origine) */
        if(d<1.05){const z=M.z(f.p[0],f.p[1]);push('fx_poussiere',f.p[0],f.p[1]+.05,z,d*.9,1.6);push('fx_explosion',f.p[0],f.p[1],z,d,1.6);if(d<.35)lum(f.p[0],f.p[1],z+.1,1.4*(1-d/.35)+.4,.55*(1-d/.35));}}
      else if(rT>f.t1)continue;
      else if(f.k==='feu'){const z=M.z(f.p[0],f.p[1]),al=Math.min(1,(1-u)*4);push('fx_feu',f.p[0],f.p[1],z,rT+f.p[0]*.37,1.05,al);push('fx_feu',f.p[0]+.25,f.p[1]+.12,z,rT*1.1+.4,.7,al);lum(f.p[0],f.p[1],z+.1,.7,.3*al);}
      else if(f.k==='jet'){const v=Math.min(u*1.15,1);for(let q=1;q<=9;q++){const w=q/9;if(w>v)break;const x=f.a[0]+(f.b[0]-f.a[0])*w,y=f.a[1]+(f.b[1]-f.a[1])*w;
          const zl=f.a[2]+(f.b[2]-f.a[2])*w;push('fx_feu',x,y,Math.max(M.z(x,y),zl-.45),rT+q*.21,.75+.55*Math.sin(Math.PI*w),1-u*.5);}}
      else if(f.k==='impact')push('fx_impact',f.p[0],f.p[1],f.p[2],d,.55);
      else if(f.k==='eclair')push('fx_impact',f.p[0],f.p[1],f.p[2],d,1);
      else if(f.k==='nuage')push('fx_fumee',f.p[0],f.p[1],f.p[2]-1.6,d,1.4);
      else if(f.k==='poing'){const vv=u<.5?u*2:2-u*2;for(let q=1;q<=4;q++){const w=vv*q/4,x=f.a[0]+(f.b[0]-f.a[0])*w,y=f.a[1]+(f.b[1]-f.a[1])*w,z=f.a[2]+(f.b[2]-f.a[2])*w-.4;push('fx_fumee',x,y,z,.15+q*.05+d,.45);}}}
    FXB.n=n;
  };
}
window.__FXB=FXB;
