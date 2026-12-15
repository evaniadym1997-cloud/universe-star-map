"use strict";
/* ============================================================
   DATA — injected from data_v2.json
   ============================================================ */
const CATS=[
 {id:"star",   name:"恒星",en:"Star", color:"#FFD98A"},
 {id:"planet", name:"行星 / 矮行星",en:"Planets & Dwarfs", color:"#7EC8FF"},
 {id:"moon",   name:"天然卫星",en:"Natural Moons", color:"#C9A7FF"},
 {id:"sat",    name:"人造卫星",en:"Artificial Satellites", color:"#FFD27A"},
 {id:"station",name:"空间站",en:"Space Stations", color:"#6EE7C8"},
 {id:"probe",  name:"探测器 / 任务",en:"Probes & Missions", color:"#FF9B9B"},
 {id:"scope",  name:"望远镜 / 天文台",en:"Telescopes & Observatories", color:"#8FE3F0"},
 {id:"constellation",name:"星座",en:"Constellations", color:"#FFB8E0"},
 {id:"crew",   name:"中国航天员",en:"Chinese Astronauts", color:"#FFC978"}
];
const CATMAP=Object.fromEntries(CATS.map(c=>[c.id,c]));
const COUNTRIES=[
 {id:"all",   name:"全部",en:"All",color:"#6EE7C8"},
 {id:"cn",    name:"中国",en:"China",color:"#FF8E8E"},
 {id:"us",    name:"美国",en:"USA",color:"#7EC8FF"},
 {id:"ru",    name:"俄罗斯",en:"Russia",color:"#C9A7FF"},
 {id:"eu",    name:"欧洲",en:"Europe",color:"#FFD27A"},
 {id:"jp",    name:"日本",en:"Japan",color:"#6EE7C8"},
 {id:"intl",  name:"国际合作",en:"International",color:"#8FE3F0"},
 {id:"nature",name:"自然天体",en:"Natural",color:"#AEBEC8"}
];
const CTRYMAP=Object.fromEntries(COUNTRIES.map(c=>[c.id,c]));
/* 数据注入：__DATA__ 形如 {objects:[...], cn_milestones:{...}}
   （v6 起，中国航天员档案与成就年表一并注入） */
const D=(typeof __DATA__==="object"&&__DATA__&&Array.isArray(__DATA__.objects))?__DATA__.objects:__DATA__;
const CN_MILESTONES=(typeof __DATA__==="object"&&__DATA__&&__DATA__.cn_milestones)?__DATA__.cn_milestones:null;

/* ============================================================
   I18N
   ============================================================ */
const I18N={
 title:{zh:"宇宙探索<b>星图</b>",en:"Cosmos <b>Explorer</b>"},
 subtitle:{zh:"Cosmos Explorer · 人类有多大？我们走到哪了？",en:"COSMOS EXPLORER · How far have we gone?"},
 stars:{zh:"颗星",en:"objects"},
 lit:{zh:"已点亮",en:"lit"},
 search:{zh:"搜索星球 / 卫星 / 空间站…",en:"Search planets / moons / stations…"},
 viewSun:{zh:"太阳系",en:"Solar System"}, viewSky:{zh:"天球",en:"Sky Map"}, viewTimeline:{zh:"时间轴",en:"Timeline"}, viewScale:{zh:"真实尺度",en:"True Scale"}, viewCrew:{zh:"中国航天员",en:"Chinese Astronauts"},
 tabSun:{zh:"太阳系",en:"System"}, tabSky:{zh:"天球",en:"Sky"}, tabTl:{zh:"时间轴",en:"Time"}, tabScale:{zh:"尺度",en:"Scale"}, tabGeo:{zh:"近地轨道",en:"Near-Earth"}, tabL2:{zh:"L2 轨道",en:"L2 Orbits"}, tabCrew:{zh:"航天员",en:"Astronauts"},
 sunCore:{zh:"太阳 · 太阳系中心",en:"Sun · Centre of the Solar System"},
 random:{zh:"随机漫游",en:"Random"}, soundOn:{zh:"开",en:"On"}, soundOff:{zh:"关",en:"Off"},
 help:{zh:"玩法",en:"Guide"},
 progress:{zh:"探索进度 · Light up the cosmos",en:"Progress · Light up the cosmos"},
 tips:{zh:"太阳居中 · 行星→恒星→星系→宇宙边界真实尺度 · 单指短拖旋转 · 单指长按平移（或点右侧 ✥）· 双指滑动平移 · 双指捏合放大到 1000× · 点击查看",
       en:"Sun at centre · planets→stars→galaxies→cosmic horizon · Quick drag rotate · Long-press pan (or tap ✥) · Two-finger slide = pan · Pinch zoom to 1000× · Tap to open"},
 /* 提示语随视图切换：每个视图讲清自己「中心是谁、量了什么」 */
 tipsByView:{
  sun:{zh:"太阳居中 · 行星→恒星→星系→宇宙边界真实尺度 · 单指短拖旋转 · 单指长按平移（或点右侧 ✥）· 双指滑动平移 · 双指捏合放大到 1000× · 点击查看",
       en:"Sun at centre · planets→stars→galaxies→cosmic horizon · Quick drag rotate · Long-press pan (or tap ✥) · Two-finger slide = pan · Pinch zoom to 1000× · Tap to open"},
  sky:{zh:"天球视角 · 真实赤经赤纬定位 · 单指短拖旋转 · 单指长按平移（或点右侧 ✥）· 双指滑动平移 · 双指捏合放大到 1000× · 点击查看",
       en:"Sky sphere · real RA/Dec positions · Quick drag rotate · Long-press pan (or tap ✥) · Two-finger slide = pan · Pinch zoom to 1000× · Tap to open"},
  geo:{zh:"地球居中 · 卫星按真实轨道高度成环、地面台站按真实经纬度贴面 · 单指长按平移 · 双指滑动平移 · 双指捏合放大到 1000× · 点击查看",
       en:"Earth at centre · orbits ring by real altitude, ground sites by real lat/lon · Long-press pan · Two-finger slide = pan · Pinch zoom to 1000× · Tap to open"},
  l2:{zh:"日地 L2 点居中（地球在左，150 万 km）· 韦布 / 罗曼 / 欧几里得走晕轨道，盖亚走李萨如轨道 · 单指长按平移 · 双指滑动平移 · 双指捏合放大到 1000× · 点击查看",
       en:"Sun-Earth L2 at centre (Earth to the left, 1.5 M km) · JWST / Roman / Euclid on halo orbits, Gaia on a Lissajous · Long-press pan · Two-finger slide = pan · Pinch zoom to 1000× · Tap to open"},
  tl:{zh:"1957 → 今天 · 顶部「中国航天成就年表」逐条附权威出处 · 「中国航天员」分组可点入档案 · 点任一行跳到该天体 · 单击返回",
       en:"1957 → today · China's space milestones with sources on top · tap the Chinese astronaut group for their profiles · Tap any row to jump to that object · Click to go back"},
  scale:{zh:"十组纵向排列 · 距离跨越约 {ORD} 个数量级、每行附权威出处 · 点任一行打开档案卡",
       en:"Ten groups · distances across ~{ORD} orders of magnitude, each with its source · Tap any row to open its card"},
  crew:{zh:"31 名中国航天员 · 4 个同心环按批次分层（环内按首飞年份）· 单指长按平移 · 双指滑动平移 · 双指捏合放大 · 点击查看档案",
       en:"31 Chinese astronauts · four concentric rings by batch (ordered by first flight) · Long-press pan · Two-finger slide = pan · Pinch zoom · Tap to open"},
 },
 zoomIn:{zh:"放大",en:"Zoom in"}, zoomOut:{zh:"缩小",en:"Zoom out"},
 wheelMode:{zh:"滚轮",en:"Wheel"}, wheelPan:{zh:"平移",en:"Pan"}, wheelZoom:{zh:"缩放",en:"Zoom"},
 wheelAuto:{zh:"自动",en:"Auto"},
 zoomLevel:{zh:"缩放倍率",en:"Zoom"},
 prev:{zh:"上一颗",en:"Prev"}, nextLit:{zh:"下一颗未点亮",en:"Next unlit"},
 didyouknow:{zh:"冷知识 · DID YOU KNOW",en:"DID YOU KNOW"},
 lightUp:{zh:"点亮这颗星",en:"Light it up"}, litDone:{zh:"已点亮",en:"Lit"},
 next:{zh:"下一颗",en:"Next"},
 timelineTitle:{zh:"人类探索<b>时间轴</b>",en:"Exploration <b>Timeline</b>"},
 timelineSub:{zh:"1957 → TODAY · SPACE EXPLORATION TIMELINE",en:"1957 → TODAY · SPACE EXPLORATION TIMELINE"},
 backSky:{zh:"返回星图",en:"Back to sky"}, backSun:{zh:"返回太阳系",en:"Back to solar system"},
 guide1:{zh:"欢迎来到宇宙探索星图",en:"Welcome to the Cosmos Explorer"},
 guide1t:n=>({zh:`这里藏着 <b>${n} 颗星</b>：<b>太阳居中</b>，行星沿真实轨道环绕；向外是比邻星、天狼星、银心、仙女座星系直到可观测宇宙边界，还有真实坐标的星座。<br>拖动旋转，点击星星，点亮属于你的宇宙。`,
          en:`<b>${n} objects</b>: the <b>Sun at the centre</b>, planets on real orbits, then Proxima Centauri, Sirius, the Galactic Centre, Andromeda and the observable universe — plus real-coordinate constellations.<br>Drag to rotate, tap a star, and light up your own cosmos.`}),
 guide2:{zh:"以太阳为中心探索太阳系",en:"Explore a Sun-centred solar system"},
 guide2t:{zh:"太阳恒在原点：同心圆环是行星轨道（按真实半长轴排序），向外依次是邻近恒星、银心、星系与可观测宇宙边界，粉色连线是 IAU 星座。<br><b>单指短拖</b>旋转、<b>长按</b>平移、<b>双指捏合</b>放大到 1000×（足以把轨道高度只差数百公里的空间站彻底分开）；切「真实尺度」看各层真实距离与权威出处。",
          en:"The Sun stays at the origin: concentric rings are planetary orbits, then nearby stars, the Galactic Centre, galaxies and the observable horizon; pink lines are IAU constellations.<br><b>Quick drag</b> rotates, <b>long-press</b> pans, <b>pinch</b> zooms to 1000× (enough to separate stations whose orbits differ by only a few hundred km). Open True Scale for real distances and sources."},
 panHint:{zh:"平移模式 · 拖动移动画面",en:"Pan mode · drag to move"},
 guide3:{zh:"点亮你的宇宙",en:"Light up your cosmos"},
 guide3t:{zh:"点击星星，阅读它的双语档案卡，然后 <b>点亮它</b>。<br>右上角可切换 中 / EN / 双语，试试「随机漫游」！",
          en:"Tap a star, read its bilingual card, then <b>light it up</b>.<br>Switch 中 / EN / bilingual at top right, or try Random!"},
 g1:{zh:"开始探索 →",en:"Start exploring →"},g2:{zh:"明白了 →",en:"Got it →"},g3:{zh:"出发吧 →",en:"Let's go →"},
 toastLit:{zh:"这颗星已经点亮啦 ✦",en:"This star is already lit ✦"},
 toastMilestone:n=>({zh:`✦ 已点亮 ${n} 颗星！继续保持`,en:`✦ ${n} stars lit! Keep going`}),
 toastAll:{zh:"所有星星都点亮了！🎉",en:"Every star is lit! 🎉"},
 toastWin:{zh:"🎉 恭喜！你点亮了整片宇宙！",en:"🎉 You lit up the whole cosmos!"},
};

let lang=(()=>{try{return localStorage.getItem("cosmos_lang")||"both";}catch(e){return "both";}})();
function t(key){const v=I18N[key]; if(!v)return key; return typeof v==="function"?v:I18N[key];}
function tx(key){const v=I18N[key]; if(!v)return key; return v[lang]??v.zh;}
function applyLang(){
 document.querySelectorAll("[data-i18n]").forEach(el=>{const key=el.dataset.i18n;const v=I18N[key];if(v&&typeof v!=="function")el.innerHTML=v[lang]??v.zh;});
 document.querySelectorAll("[data-i18n-ph]").forEach(el=>{const key=el.dataset.i18nPh;const v=I18N[key];if(v)el.placeholder=v[lang]??v.zh;});
 document.getElementById("langBtn").textContent=lang==="zh"?"中文":lang==="en"?"EN":"中 / EN";
 document.getElementById("gBtn").textContent=tx(["g1","g2","g3"][gi]||"g1");
 applyTips();
 applyWheelMode();
 renderLegend(); renderFilters(); if(selected)renderCard(BYID[selected]); if(viewMode==="tl")renderTimeline(); if(viewMode==="scale")renderScale();
 updateHUD();   /* 图例按当前视图过滤（crew 视图只显示航天员），重建后需重算一次 */
 try{localStorage.setItem("cosmos_lang",lang);}catch(e){}}
/* 提示语按当前视图切换（每个视图说明自己的中心与量纲） */
/* 「跨越多少个数量级」由数据实算：写死的数字曾把 19.8 说成 17，与真实参数脱节 */
function scaleOrders(){
 const v=[];
 D.forEach(o=>{const p=o.phys||{};let x=null;
  if(p.frame==="geo"||p.frame==="deep") x=p.dist_km*1000;
  else if(p.frame==="helio") x=p.a*1.495978707e11;
  else if(p.frame==="ground") x=6.371e6;
  else if(p.frame==="sky"||p.frame==="constellation") x=p.dist_m;
  if(x>0) v.push(x);});
 if(v.length<2) return "0";
 return (Math.log10(Math.max.apply(null,v)/Math.min.apply(null,v))).toFixed(1);
}
function applyTips(){
 const el=document.querySelector(".tips"); if(!el)return;
 const t=I18N.tipsByView[viewMode]; if(!t)return;
 el.innerHTML=(lang==="en"?t.en:t.zh).replace(/\{ORD\}/g, scaleOrders());
}
document.getElementById("langBtn").onclick=()=>{ lang=lang==="zh"?"en":lang==="en"?"both":"zh"; sfxClick(); applyLang(); };

/* ============================================================
   SETUP
   ============================================================ */
const cv=document.getElementById("sky"), ctx=cv.getContext("2d");
let W=0,H=0,DPR=1;
const TOTAL=D.length;
const LKEY="cosmos_explorer_lit_v2";
let lit=new Set();
try{ const s=localStorage.getItem(LKEY); if(s) lit=new Set(JSON.parse(s)); }catch(e){}
function save(){ try{localStorage.setItem(LKEY,JSON.stringify([...lit]));}catch(e){} }
function rng(seed){ let s=seed>>>0; return ()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }; }
const R=rng(20261205);
/* 天球位置来自真实轨道根数：行星用 J2000 平均黄经推进到 2026-12-06，
   深空天体用赤经赤纬，近地天体围绕地球真实方向分布。距离尺度见「真实尺度」视图。 */
const EPOCH_DAYS=(Date.UTC(2026,11,6)-Date.UTC(2000,0,1,12))/86400000;
const EARTH_L=(100.46435+360*EPOCH_DAYS/365.256)*Math.PI/180;
function trueDir(o,i){
 const p=o.phys||{}; let ra,dec;
 if(p.frame==="helio"){
  ra=((p.L0||0)+360*EPOCH_DAYS/(p.period||365.25))*Math.PI/180;
  dec=(p.inc||0)*Math.PI/180*.8;
 }else if(p.frame==="deep"||p.frame==="sky"||p.frame==="constellation"){
  ra=(p.ra||0)*Math.PI/180; dec=(p.dec||0)*Math.PI/180;
 }else{
  ra=EARTH_L+(i%19)*.032; dec=Math.sin(i*2.31)*.17;
 }
 return {x:Math.cos(dec)*Math.cos(ra), y:Math.sin(dec), z:Math.cos(dec)*Math.sin(ra)};
}
D.forEach((o,i)=>{
 const d=trueDir(o,i), shell=.84+R()*.24;
 o.x=d.x*shell; o.y=d.y*shell; o.z=d.z*shell;
 o.r=(o.star?4.6:3.0)+R()*1.1;
 o.ph=R()*Math.PI*2; o.sp=.6+R()*.9;
 o.lit=lit.has(o.id);
});
const BYID=Object.fromEntries(D.map(o=>[o.id,o]));
const BG=Array.from({length:260},()=>({x:R(),y:R(),r:R()*1.3+.2,a:R()*.5+.15,p:R()*6.28}));

/* camera: yaw/pitch rotate, zoom + pan focus */
/* 缩放边界集中在 ZOOM_MIN/ZOOM_MAX，禁止在别处散写魔数（防止放大不够用 / 复发）
   上限 1000×：足够把近地天体簇（轨道高度相差仅数百 km）彻底分开，
   每个天体都能单独点开、单独看清 */
const ZOOM_MIN=.2, ZOOM_MAX=1000;
let yaw=-.55,pitch=-.18,zoom=1,tYaw=yaw,tPitch=pitch,tZoom=1;
let panX=0,panY=0,tPanX=0,tPanY=0;
let velY=0,velP=0,dragging=false,moved=false,lastX=0,lastY=0;
let hidden=new Set(), countryFilter="all";
let selected=null, cardOpen=false, firstOpen=true;
let soundOn=true, audio=null;
let viewMode="sun";
/* 日心视图：黄道面为 x-z 平面，默认略倾斜俯视，太阳恒在原点 */
const SUN_YAW=-0.38, SUN_PITCH=-1.12;
/* 默认即日心俯视，不必等平滑过渡 */
yaw=tYaw=SUN_YAW; pitch=tPitch=SUN_PITCH;
function coord(o){
 if(viewMode==="geo"&&o.geo)return [o.geo.x,o.geo.y,o.geo.z];
 if(viewMode==="l2"&&o.l2)return [o.l2.x,o.l2.y,o.l2.z];
 if(viewMode==="crew"&&o.phys&&o.phys.frame==="crew")return [o.phys.x,o.phys.y,o.phys.z];
 if(viewMode==="sun"&&o.helio)return [o.helio.hx,o.helio.hy,o.helio.hz];
 return [o.x||0,o.y||0,o.z||0];
}
/* 近地轨道视图：地球居中，卫星按真实轨道高度成环，地面台站按真实经纬度贴在表面 */
const GEO_RADII=[0.19,0.267,0.281,0.291,0.297,0.326,0.329,0.335,0.456,0.813,0.821,0.830,0.840,0.899];
function drawGeoOrbits(){
 const earthR=0.155;
 /* 地球本体：带经纬网感的圆盘 */
 const p0=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 ctx.save();
 /* 轨道环（按真实轨道高度排序，越高越大；每个环用其代表天体的真实倾角与升交点） */
 const seen=new Set();
 D.forEach(o=>{
  if(!o.geo||o.geo.alt_km<=0)return;
  const key=o.geo.r.toFixed(4);
  if(seen.has(key))return; seen.add(key);
  const inc=o.geo.inc*Math.PI/180, raan=(o.geo.raan||0)*Math.PI/180;
  const ci=Math.cos(inc), si=Math.sin(inc), cr=Math.cos(raan), sr=Math.sin(raan);
  ctx.beginPath(); let started=false;
  for(let k=0;k<=160;k++){
   const a=k/160*6.283185;
   const xo=o.geo.r*Math.cos(a), yo=o.geo.r*Math.sin(a);
   const y1=yo*ci, z1=yo*si;
   const x=xo*cr+z1*sr, y=y1, z=-xo*sr+z1*cr;
   const q=projectXYZ(x,y,z,yaw,pitch,zoom,panX,panY);
   if(q.z>1.4){started=false;continue;}
   if(!started){ctx.moveTo(q.x,q.y);started=true;}else ctx.lineTo(q.x,q.y);
  }
  ctx.strokeStyle="rgba(110,231,200,.34)"; ctx.lineWidth=1.2; ctx.setLineDash([3,4]); ctx.stroke(); ctx.setLineDash([]);
 });
 /* 地球：球面经纬网（按恒定屏幕半径绘制，与缩放无关） */
 const eR=Math.min(W,H)*.105;
 const ep0=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 /* 先填球体本体，再叠加经纬网 */
 {
  const g0=ctx.createRadialGradient(ep0.x-eR*.22,ep0.y-eR*.22,2,ep0.x,ep0.y,eR);
  g0.addColorStop(0,"rgba(140,215,255,.62)"); g0.addColorStop(.6,"rgba(40,120,200,.46)"); g0.addColorStop(1,"rgba(20,70,140,.34)");
  ctx.fillStyle=g0; ctx.beginPath(); ctx.arc(ep0.x,ep0.y,eR,0,6.283); ctx.fill();
 }
 const ep=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 const spherePt=(la,lo,r)=>{
  const x=r*Math.cos(la)*Math.sin(lo), y=r*Math.sin(la), z=r*Math.cos(la)*Math.cos(lo);
  const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
  let X=x*cy+z*sy, Z=-x*sy+z*cy;
  let Y=y*cp-Z*sp; Z=y*sp+Z*cp;
  const persp=3.2/(3.2+Z);
  const scale=Math.min(W,H)*.40*zoom;
  return {x:ep.x+X*scale*persp,y:ep.y-Y*scale*persp,z:Z};
 };
 for(let i=1;i<6;i++){
  const la=-Math.PI/2+i*Math.PI/6;
  ctx.beginPath(); let st=false;
  for(let k=0;k<=120;k++){
   const q=spherePt(la,k/120*2*Math.PI,eR);
   if(q.z>1.4){st=false;continue;}
   if(!st){ctx.moveTo(q.x,q.y);st=true;}else ctx.lineTo(q.x,q.y);
  }
  ctx.strokeStyle="rgba(200,235,255,.22)"; ctx.lineWidth=1; ctx.stroke();
 }
 for(let i=0;i<8;i++){
  const lo=-Math.PI+i*Math.PI/4;
  ctx.beginPath(); let st=false;
  for(let k=0;k<=120;k++){
   const q=spherePt(-Math.PI/2+k*Math.PI/120,lo,eR);
   if(q.z>1.4){st=false;continue;}
   if(!st){ctx.moveTo(q.x,q.y);st=true;}else ctx.lineTo(q.x,q.y);
  }
  ctx.strokeStyle="rgba(200,235,255,.18)"; ctx.lineWidth=1; ctx.stroke();
 }
 ctx.restore();
}

/* ============================================================
   AUDIO
   ============================================================ */
function AC(){ if(!audio){ try{audio=new (window.AudioContext||window.webkitAudioContext)();}catch(e){return null;} } if(audio.state==="suspended")audio.resume(); return audio; }
function tone(freq,dur,type="sine",gain=.06,when=0){
 if(!soundOn)return; const a=AC(); if(!a)return;
 const o=a.createOscillator(),g=a.createGain(); o.type=type; o.frequency.value=freq;
 g.gain.setValueAtTime(0,a.currentTime+when);
 g.gain.linearRampToValueAtTime(gain,a.currentTime+when+.01);
 g.gain.exponentialRampToValueAtTime(.0001,a.currentTime+when+dur);
 o.connect(g).connect(a.destination); o.start(a.currentTime+when); o.stop(a.currentTime+when+dur+.02);
}
function sfxClick(){ tone(660,.12,"sine",.05); tone(990,.18,"sine",.035,.04); }
function sfxLight(){ [523,659,784,1047].forEach((f,i)=>tone(f,.35,"sine",.05,i*.07)); }
function sfxWhoosh(){ tone(180,.28,"triangle",.035); tone(280,.35,"sine",.025,.05); }
function sfxWin(){ [523,659,784,1047,1319].forEach((f,i)=>tone(f,.7,"sine",.055,i*.12)); }

/* ============================================================
   RENDER
   ============================================================ */
function resize(){
 DPR=Math.min(window.devicePixelRatio||1,2);
 W=window.innerWidth; H=window.innerHeight;
 cv.width=W*DPR; cv.height=H*DPR; ctx.setTransform(DPR,0,0,DPR,0,0);
}
window.addEventListener("resize",resize); resize();
const particles=[];
function spawn(x,y,color){ for(let i=0;i<26;i++){ const a=R()*6.28,v=R()*2.4+.5; particles.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,life:1,color}); } }
function visible(o){ return !hidden.has(o.cat)&&(countryFilter==="all"||o.country===countryFilter); }
function projectXYZ(x,y,z,ya=yaw,pi=pitch,zz=zoom,px=panX,py=panY){
 const cy=Math.cos(ya),sy=Math.sin(ya),cp=Math.cos(pi),sp=Math.sin(pi);
 let X=x*cy+z*sy, Z=-x*sy+z*cy;
 let Y=y*cp-Z*sp; Z=y*sp+Z*cp;
 const persp=3.2/(3.2+Z);
 const scale=Math.min(W,H)*.40*zz;
 return {x:W/2+px+X*scale*persp, y:H/2+py-Y*scale*persp, z:Z, persp, scale};
}
function project(o){ const c=coord(o); return projectXYZ(c[0],c[1],c[2]); }
/* 同心轨道环：按真实半长轴对数压缩后的半径绘制，顺序与太阳系一致 */
function drawOrbits(t){
 const planets=D.filter(o=>o.phys&&o.phys.frame==="helio");
 ctx.save();
 planets.forEach((o,idx)=>{
  const r=o.helio.hr;
  ctx.beginPath(); let started=false;
  for(let k=0;k<=120;k++){
   const a=k/120*6.283185, p=projectXYZ(Math.cos(a)*r,0,Math.sin(a)*r,SUN_YAW,SUN_PITCH,zoom,panX,panY);
   if(p.z>1.4){started=false;continue;}
   if(!started){ctx.moveTo(p.x,p.y);started=true;}else ctx.lineTo(p.x,p.y);
  }
  const isEarth=o.id==="earth";
  ctx.strokeStyle=isEarth?"rgba(110,231,200,.46)":`rgba(126,200,255,${.13+(idx%2)*.04})`;
  ctx.lineWidth=isEarth?1.5:1;
  ctx.setLineDash(isEarth?[]:[3,5]);
  ctx.stroke();
  ctx.setLineDash([]);
 });
 ctx.restore();
}
/* 太阳：中心恒星，光晕 + 日冕射线 + 双语标签 */
function drawSun(t){
 const o=BYID.sun; if(!visible(o)){o._vis=false;return;}
 const p=project(o);
 /* 高倍率下光晕封顶，避免放大到 12× 时糊满屏幕；核心仍随倍率温和放大 */
 const base=Math.max(11,Math.min(20*zoom*p.persp,Math.min(W,H)*.10));
 const pulse=1+.045*Math.sin(t*1.6);
 const gr=ctx.createRadialGradient(p.x,p.y,0,p.x,p.y,base*7);
 gr.addColorStop(0,"rgba(255,231,160,.46)"); gr.addColorStop(.18,"rgba(255,190,72,.22)");
 gr.addColorStop(.48,"rgba(255,150,40,.08)"); gr.addColorStop(1,"rgba(255,150,40,0)");
 ctx.fillStyle=gr; ctx.beginPath(); ctx.arc(p.x,p.y,base*7,0,6.283); ctx.fill();
 ctx.save(); ctx.translate(p.x,p.y); ctx.rotate(t*.045);
 for(let i=0;i<16;i++){
  const a=i/16*6.283, len=base*(1.75+.45*Math.sin(t*2+i));
  ctx.strokeStyle=`rgba(255,214,120,${.07+.05*Math.sin(t*1.7+i)})`;
  ctx.lineWidth=1.2; ctx.beginPath();
  ctx.moveTo(Math.cos(a)*base*1.15,Math.sin(a)*base*1.15);
  ctx.lineTo(Math.cos(a)*len,Math.sin(a)*len); ctx.stroke();
 }
 ctx.restore();
 const core=ctx.createRadialGradient(p.x-base*.25,p.y-base*.25,0,p.x,p.y,base*pulse);
 core.addColorStop(0,"#FFFCEB"); core.addColorStop(.45,"#FFE07A"); core.addColorStop(1,"#FF9B3D");
 ctx.fillStyle=core; ctx.beginPath(); ctx.arc(p.x,p.y,base*pulse,0,6.283); ctx.fill();
 if(selected==="sun"){ ctx.strokeStyle="#FFF"; ctx.lineWidth=1.8;
  ctx.beginPath(); ctx.arc(p.x,p.y,base*2.1+4+Math.sin(t*3)*2,0,6.283); ctx.stroke(); }
 pushLabel(lang==="en"?"SUN":"太阳",p.x,p.y+base+14,0,"rgba(255,226,160,.95)",{gap:14});
 o._sx=p.x;o._sy=p.y;o._sr=base*1.6;o._vis=true;
}
/* 星座：按真实 J2000 赤经赤纬把亮星投到天球，并连成 IAU 图案 */
function drawConstellations(t){
 if(hidden.has("constellation"))return;
 const cons=D.filter(o=>o.cat==="constellation"&&visible(o));
 /* ★ 2026-12-15：太阳系视图不再绘制星座图案（连线 + 亮星圆圈）。
    星座是「地球夜空的图案」，画在以太阳为中心的地图上会与行星、轨道线糊成一团：
    实测 9 座星座 45 颗亮星 + 38 条连线的屏幕包围盒（x 514–1143 / y 159–780）
    完全包住行星包围盒（x 682–1077 / y 249–753）→ 画面中央一团乱线乱圈，
    这与「crew 视图混入星座连线」是同一个老毛病的两种表现，上一轮只修了后者。
    现改为：完整的星座图案（IAU 连线 + 亮星圆圈）只由【天球视图】呈现——
    那才是它们的正确归属；太阳系视图只留每座星座中心的一个淡点，
    标示「那个方向上有一团亮星」，不再喧宾夺主。 */
 const full=(viewMode==="sky");
 cons.forEach(o=>{
  const stars=o.sky?.stars||[], lines=o.sky?.lines||[];
  const pts=stars.map(s=>projectXYZ(s.x,s.y,s.z,yaw,pitch,zoom,panX,panY));
  const on=stars.map(p=>p.z<=1.3);
  if(full){
   /* 连线 */
   ctx.strokeStyle="rgba(255,184,224,.42)"; ctx.lineWidth=1.2;
   lines.forEach(seg=>{
    if(!Array.isArray(seg))seg=[seg];
    for(let i=0;i<seg.length-1;i++){
     const a=seg[i],b=seg[i+1];
     if(!on[a]||!on[b])continue;
     ctx.beginPath(); ctx.moveTo(pts[a].x,pts[a].y); ctx.lineTo(pts[b].x,pts[b].y); ctx.stroke();
    }
   });
   /* 亮星：参考截图的圆圈标记样式 */
   pts.forEach((p,i)=>{
    if(!on[i])return;
    const tw=.75+.25*Math.sin(t*1.5+i);
    ctx.fillStyle=`rgba(255,240,210,${.85*tw})`;
    ctx.beginPath(); ctx.arc(p.x,p.y,2.4,0,6.28); ctx.fill();
    ctx.strokeStyle="rgba(255,184,224,.55)"; ctx.lineWidth=1;
    ctx.beginPath(); ctx.arc(p.x,p.y,6.5,0,6.28); ctx.stroke();
    if(zoom>=2.6){
     pushLabel(stars[i].n.split(" ")[0],p.x+9,p.y+2,0,"rgba(255,214,236,.9)",{align:"left",gap:9});
    }
   });
  } else {
   /* 太阳系视图：只画亮星本体的小点，不画圆圈、不画连线 */
   pts.forEach((p,i)=>{
    if(!on[i])return;
    const tw=.75+.25*Math.sin(t*1.5+i);
    ctx.fillStyle=`rgba(255,240,210,${.5*tw})`;
    ctx.beginPath(); ctx.arc(p.x,p.y,1.5,0,6.28); ctx.fill();
   });
  }
  /* 星座中心标签 */
  const c=project(o);
  if(c.z<=1.3&&zoom>=1.4){
   pushLabel(lang==="en"?o.en:o.n,c.x,c.y-16,0,"rgba(255,184,224,.95)",{gap:16});
  }
  o._sx=c.x; o._sy=c.y; o._vis=c.z<=1.3;
 });
 D.forEach(o=>{ if(o.cat==="constellation"&&!visible(o))o._vis=false; });
}

/* 近地轨道视图：地球本体标记（drawGeoOrbits 已绘制球体与经纬网，这里只加标签） */
function drawEarthMarker(t){
 const p=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 const r=Math.min(W,H)*.105;
 pushLabel(lang==="en"?"EARTH":"地球",p.x,p.y+r+12,1,"rgba(190,228,255,.98)",{gap:12});
}
/* ============================================================
   日地 L2 轨道视图：原点 = 日地 L2 点。
   L2 是引力鞍点，航天器不能停在点上，必须绕着它做大尺度盘旋。
   韦布 / 罗曼 / 欧几里得走晕轨道，盖亚走李萨如轨道——各按真实周期与振幅成轨，
   于是这四台望远镜在数据层就是四个互不重合的点，放大到任何倍率都能逐个点开。
   坐标约定：x = 沿日地连线（+x 背离太阳，地球在 −x 侧 1.5 单位 = 150 万 km），
             y = 黄道北极（渲染器竖直轴），z = 黄道面内切向。
   ============================================================ */
const L2_EARTH_X=-1.5;
function drawL2Scene(t){
 /* 地球 */
 const ep=projectXYZ(L2_EARTH_X,0,0,yaw,pitch,zoom,panX,panY);
 if(ep.z<=1.4){
  const eR=Math.min(W,H)*.045;
  const g0=ctx.createRadialGradient(ep.x-eR*.22,ep.y-eR*.22,2,ep.x,ep.y,eR);
  g0.addColorStop(0,"rgba(140,215,255,.62)"); g0.addColorStop(.6,"rgba(40,120,200,.46)"); g0.addColorStop(1,"rgba(20,70,140,.34)");
  ctx.fillStyle=g0; ctx.beginPath(); ctx.arc(ep.x,ep.y,eR,0,6.2832); ctx.fill();
  ctx.strokeStyle="rgba(150,210,255,.5)"; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(ep.x,ep.y,eR,0,6.2832); ctx.stroke();
  pushLabel(lang==="en"?"EARTH":"地球",ep.x,ep.y+eR+13,1,"rgba(190,228,255,.98)",{gap:12});
 }
 /* L2 点标记（十字） */
 const lp=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 if(lp.z<=1.4){
  ctx.strokeStyle="rgba(255,213,120,.9)"; ctx.lineWidth=1.4;
  ctx.beginPath();
  ctx.moveTo(lp.x-7,lp.y); ctx.lineTo(lp.x+7,lp.y);
  ctx.moveTo(lp.x,lp.y-7); ctx.lineTo(lp.x,lp.y+7);
  ctx.stroke();
  ctx.beginPath(); ctx.arc(lp.x,lp.y,11,0,6.2832);
  ctx.strokeStyle="rgba(255,213,120,.35)"; ctx.lineWidth=1; ctx.stroke();
  pushLabel(lang==="en"?"SUN–EARTH L2":"日地 L2 点",lp.x,lp.y-13,1,"rgba(255,213,120,.98)",{gap:12});
 }
 /* 太阳方向：沿 L2 → 地球 的屏幕投影方向指出去（地球之外再往外就是太阳）。
    这样无论相机怎么转，箭头方向都与「地球—L2 共线」的真实几何一致。 */
 const vx=ep.x-lp.x, vy=ep.y-lp.y, vl=Math.hypot(vx,vy)||1;
 const ux=vx/vl, uy=vy/vl;
 const axp=lp.x+ux*vl*0.60, ayp=lp.y+uy*vl*0.60;
 if(ep.z<=1.4&&lp.z<=1.4&&vl>30){
  ctx.strokeStyle="rgba(255,200,110,.62)"; ctx.lineWidth=1.4;
  ctx.beginPath(); ctx.moveTo(axp+ux*24,ayp+uy*24); ctx.lineTo(axp-ux*24,ayp-uy*24); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(axp-ux*24,ayp-uy*24);
  ctx.lineTo(axp-ux*24+(-uy)*5.5,ayp-uy*24+(ux)*5.5);
  ctx.lineTo(axp-ux*24-(-uy)*5.5,ayp-uy*24-(ux)*5.5);
  ctx.closePath();
  ctx.fillStyle="rgba(255,200,110,.62)"; ctx.fill();
  pushLabel(lang==="en"?"TO THE SUN":"太阳方向",axp-uy*16,ayp+ux*16-9,0,"rgba(255,200,110,.92)",{gap:10});
 }
 /* 太阳—地球—L2 共线关系：地球与 L2 之间画一条虚线引导 */
 const ep2=projectXYZ(L2_EARTH_X,0,0,yaw,pitch,zoom,panX,panY);
 if(ep2.z<=1.4&&lp.z<=1.4){
  ctx.strokeStyle="rgba(255,213,120,.22)"; ctx.lineWidth=1; ctx.setLineDash([2,5]);
  ctx.beginPath(); ctx.moveTo(ep2.x,ep2.y); ctx.lineTo(lp.x,lp.y); ctx.stroke(); ctx.setLineDash([]);
 }
 /* 四条真实轨道曲线 */
 D.forEach(o=>{
  if(!o.l2||!visible(o))return;
  const col=CATMAP[o.cat].color;
  ctx.beginPath(); let started=false;
  const cu=o.l2.curve;
  for(let k=0;k<cu.length;k++){
   const q=projectXYZ(cu[k][0],cu[k][1],cu[k][2],yaw,pitch,zoom,panX,panY);
   if(q.z>1.4){started=false;continue;}
   if(!started){ctx.moveTo(q.x,q.y);started=true;}else ctx.lineTo(q.x,q.y);
  }
  ctx.strokeStyle=hexA(col,.5); ctx.lineWidth=1.4; ctx.setLineDash([4,4]); ctx.stroke(); ctx.setLineDash([]);
 });
}
/* ============================================================
   中国航天员视图（crew 坐标系）
   原点 = 中国空间站所在的「中国航天」团簇中心；4 个同心环 = 4 个批次，
   环内按首次飞行年份顺时针排列。各批次用不同色环标出，
   环半径与弧长均按人数自适应，保证任意两人在数据层互不重合。
   ============================================================ */
const CREW_BATCH_COLOR={1:"#FFD98A",2:"#7EC8FF",3:"#C9A7FF",4:"#FF9B9B"};
const CREW_BATCH_EN={1:"Batch 1 · 1998",2:"Batch 2 · 2010",3:"Batch 3 · 2020",4:"Batch 4 · 2024"};
const CREW_BATCH_ZH={1:"第一批 · 1998",2:"第二批 · 2010",3:"第三批 · 2020",4:"第四批 · 2024"};
function drawCrewScene(t){
 const crew=D.filter(o=>o.cat==="crew"&&visible(o));
 /* 批次环：按 phys.ring_r 去重后画圆环 */
 const rings=[...new Set(crew.map(o=>o.phys.ring_r))].sort((a,b)=>a-b);
 rings.forEach(r=>{
  ctx.beginPath(); let started=false;
  for(let k=0;k<=180;k++){
   const a=k/180*6.2832;
   const q=projectXYZ(r*Math.cos(a),r*Math.sin(a),0,yaw,pitch,zoom,panX,panY);
   if(q.z>1.4){started=false;continue;}
   if(!started){ctx.moveTo(q.x,q.y);started=true;}else ctx.lineTo(q.x,q.y);
  }
  ctx.strokeStyle="rgba(255,201,120,.20)"; ctx.lineWidth=1; ctx.setLineDash([3,6]); ctx.stroke(); ctx.setLineDash([]);
 });
 /* 批次标签：画在环的【右侧外留白区】，按批次纵向排开，带半透明底衬。
    画在环上（90° 或起点）都会与航天员人名标签叠字——
    此前「第三批·2020」正好压住「张陆」。外留白区永远没有人名。 */
 const byB={};
 crew.forEach(o=>{(byB[o.phys.batch]=byB[o.phys.batch]||[]).push(o);});
 const maxR=Math.max(...Object.keys(byB).map(bk=>byB[bk][0].phys.ring_r));
 const bks=Object.keys(byB).sort();
 /* 窄屏时 3D 投影位置会把批次标签挤到边缘、互相重叠且超出视口，
    改为在画布左上角竖排一份固定清单（始终完整可见）。 */
 const narrow=W<760;
 bks.forEach((bk,i)=>{
  const o=byB[bk][0];
  const nm=lang==="en"?CREW_BATCH_EN[bk]:CREW_BATCH_ZH[bk];
  ctx.font="600 10.5px var(--font,system-ui)"; ctx.textAlign="center"; ctx.textBaseline="middle";
  const tw=ctx.measureText(nm).width;
  if(narrow){
   const x=Math.min(W-14,Math.max(14+tw/2,64)), y=262+i*20;
   ctx.fillStyle="rgba(8,18,28,.82)";
   ctx.beginPath();
   if(ctx.roundRect)ctx.roundRect(x-tw/2-7,y-9,tw+14,18,9);else ctx.rect(x-tw/2-7,y-9,tw+14,18);
   ctx.fill();
   ctx.fillStyle=hexA(CREW_BATCH_COLOR[bk],.95);
   ctx.fillText(nm,x,y);
   return;
  }
  /* 外留白区：x = maxR + 0.17，y 按批次序号错开（-0.10、0、+0.10…） */
  const off=(i-(bks.length-1)/2)*0.115;
  let q=projectXYZ(maxR+0.17,off,0,yaw,pitch,zoom,panX,panY);
  if(q.z>1.4)return;
  /* 若右侧放不下（窄屏），自动翻到左侧——此前标签被屏幕右缘裁掉一半 */
  if(q.x+tw/2+10>W){
   const q2=projectXYZ(-(maxR+0.17),off,0,yaw,pitch,zoom,panX,panY);
   if(q2.z<=1.4)q=q2;
  }
  if(q.x-tw/2-10<0)return;
  ctx.fillStyle="rgba(8,18,28,.78)";
  ctx.beginPath();
  if(ctx.roundRect)ctx.roundRect(q.x-tw/2-7,q.y-9,tw+14,18,9);else ctx.rect(q.x-tw/2-7,q.y-9,tw+14,18);
  ctx.fill();
  ctx.fillStyle=hexA(CREW_BATCH_COLOR[bk],.95);
  ctx.fillText(nm,q.x,q.y);
 });
}
/* 中心：天宫空间站（中国空间站）——31 名航天员的「家」 */
function drawCrewHub(t){
 const q=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 if(q.z>1.4)return;
 const eR=Math.min(W,H)*.042;
 const g0=ctx.createRadialGradient(q.x-eR*.22,q.y-eR*.22,2,q.x,q.y,eR);
 g0.addColorStop(0,"rgba(140,215,255,.60)");
 g0.addColorStop(.6,"rgba(40,120,200,.44)");
 g0.addColorStop(1,"rgba(20,70,140,.30)");
 ctx.fillStyle=g0; ctx.beginPath(); ctx.arc(q.x,q.y,eR,0,6.2832); ctx.fill();
 ctx.strokeStyle="rgba(150,210,255,.5)"; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(q.x,q.y,eR,0,6.2832); ctx.stroke();
 /* 空间站展开的「T」字剪影 */
 ctx.strokeStyle="rgba(190,228,255,.75)"; ctx.lineWidth=1.6;
 ctx.beginPath();
 ctx.moveTo(q.x-eR*.52,q.y); ctx.lineTo(q.x+eR*.52,q.y);
 ctx.moveTo(q.x,q.y); ctx.lineTo(q.x,q.y-eR*.55);
 ctx.stroke();
 pushLabel(lang==="en"?"TIAN GONG SPACE STATION":"中国空间站 · 天宫",q.x,q.y+eR+15,1,"rgba(190,228,255,.98)",{gap:14});
}
/* 层级连线：卫星→母行星、近地天体→地球 */
function drawHierarchy(pts){
 const byid=BYID;
 ctx.lineWidth=1;
 D.forEach(o=>{
  if(!visible(o)||o.id==="sun"||!o.helio||!o.helio.parent)return;
  const par=byid[o.helio.parent], a=pts[par?.id], b=pts[o.id];
  if(!a||!b||a.z>1.4||b.z>1.4)return;
  ctx.strokeStyle="rgba(255,217,138,.20)";
  ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke();
 });
}
function drawBG(t){
 const g=ctx.createRadialGradient(W*.5,H*.45,0,W*.5,H*.45,Math.max(W,H)*.8);
 g.addColorStop(0,"#0B1A2B"); g.addColorStop(.55,"#071120"); g.addColorStop(1,"#03060D");
 ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
 const aur=ctx.createLinearGradient(0,H*.15,W,H*.75);
 aur.addColorStop(0,"rgba(30,120,110,.045)"); aur.addColorStop(.5,"rgba(40,90,150,.03)"); aur.addColorStop(1,"rgba(20,60,120,.02)");
 ctx.fillStyle=aur; ctx.fillRect(0,0,W,H);
 for(const s of BG){
  const a=s.a*(.55+.45*Math.sin(t*s.sp+s.p));
  ctx.globalAlpha=a; ctx.fillStyle="#CFE8F5";
  ctx.beginPath(); ctx.arc(s.x*W,s.y*H,s.r,0,6.28); ctx.fill();
 }
 ctx.globalAlpha=1;
}
function drawLinks(pts){
 ctx.lineWidth=1;
 CATS.forEach(c=>{
  if(hidden.has(c.id))return;
  const arr=D.filter(o=>o.cat===c.id&&visible(o));
  if(countryFilter!=="all")return;
  ctx.strokeStyle=c.color+"26"; ctx.beginPath();
  for(let i=0;i<arr.length-1;i++){
   const a=pts[arr[i].id],b=pts[arr[i+1].id];
   if(!a||!b||a.z>1||b.z>1)continue;
   ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y);
  }
  ctx.stroke();
 });
}
/* ============================================================
   标签排布系统：收集 → 按优先级排序 → 矩形碰撞避让 → 绘制
   高倍率下天体密集，若不做避让，名称会互相压盖成一团（反复出现的视觉缺陷）。
   ============================================================ */
const labelQueue=[];
/* prio: 2=选中 1=已点亮 0=普通；constellation 名称用 0 但单独通道 */
/* 簇心天体：其他天体聚拢在其周围，名字必须优先显示 */
const LBL_HUB=new Set(['moon']);
function pushLabel(text,x,y,prio,color,opts){
 if(!text)return;
 labelQueue.push({text,x,y,prio:prio||0,color:color||"rgba(232,244,242,.92)",opt:opts||{}});
}
function labelRect(l,tw,fs){
 const h=fs*1.2;
 let x=l.x-tw/2,y=l.y-h/2;
 if(l.opt.align==="left")x=l.x;
 else if(l.opt.align==="right")x=l.x-tw;
 /* 四周留出额外安全间距，避免相邻标签视觉上贴在一起 */
 const pad=3;
 return {x:x-pad,y:y-pad,w:tw+6+pad*2,h:h+4+pad*2};
}
function rectsOverlap(a,b){
 return !(a.x+a.w<=b.x||b.x+b.w<=a.x||a.y+a.h<=b.y||b.y+b.h<=a.y);
}
/* 候选位置：正上方 → 正下方 → 右上 → 右下 → 左上 → 左下 → 右侧 → 左侧 → 上/下二格 → 三格 → 四角远置
   候选半径随字号放大（gap ∝ 字号），否则两星相距仅 20 px 时，宽标签无处可放、会被整条丢弃 */
const LBL_CANDS=[[0,-1],[0,1],[1,-1],[1,1],[-1,-1],[-1,1],[1,0],[-1,0],
                 [0,-2],[0,2],[1.6,-1],[-1.6,-1],[1.6,1],[-1.6,1],
                 [0,-3],[0,3],[2.4,-1],[-2.4,-1],[2.4,1],[-2.4,1],
                 [2.4,-2.6],[-2.4,-2.6],[2.4,2.6],[-2.4,2.6]];
/* 宽度感知候选位（居中标签用）：推出距离按「标签自身宽度」放大。
   旧方案只按字号定 gap，「阿耳忒弥斯 2 号」这类长标签宽约 100 px，
   在密集星簇里 24 个固定候选位全部落空 → 标签被整条丢弃（罗曼、阿耳忒弥斯都踩过）。 */
function labelCands(tw,fs){
 const g=Math.max(12,fs*1.3), hw=tw/2, hh=fs*0.72;
 return [[0,-(g+hh)],[0,(g+hh)],
         [(g+hw),0],[-(g+hw),0],
         [(g+hw*0.85),-(g+hh)],[(g+hw*0.85),(g+hh)],
         [-(g+hw*0.85),-(g+hh)],[-(g+hw*0.85),(g+hh)],
         [0,-(2*g+2*hh)],[0,(2*g+2*hh)],
         [(g+hw*1.45),-(g+hh)],[(g+hw*1.45),(g+hh)],
         [-(g+hw*1.45),-(g+hh)],[-(g+hw*1.45),(g+hh)],
         [0,-(3*g+3*hh)],[0,(3*g+3*hh)],
         /* 斜向候选位（2026-12-15 新增）：密集场景（如 crew 视图 31 个标签
            挤在半个屏幕里）正交候选位会被相邻标签全部占满，
            斜向 8 个方向能让标签钻进空隙，避免「重叠 2 组」这类残留。
            斜向距离比正交远一点，故排在正交候选位之后（优先级更低）。 */
         [(g*0.72+hw*0.72),-(g*0.72+hh*0.72)],[-(g*0.72+hw*0.72),-(g*0.72+hh*0.72)],
         [(g*0.72+hw*0.72),(g*0.72+hh*0.72)],[-(g*0.72+hw*0.72),(g*0.72+hh*0.72)],
         [(g*1.5+hw*0.6),-(g*1.5+hh*0.6)],[-(g*1.5+hw*0.6),-(g*1.5+hh*0.6)],
         [(g*1.5+hw*0.6),(g*1.5+hh*0.6)],[-(g*1.5+hw*0.6),(g*1.5+hh*0.6)],
         /* 更远一层的斜向位：极端密集时（如 crew 视图 3 人同区），
            上一层的斜向位也会被占满，故再给 8 个更远的点。 */
         [(g*2.3+hw*0.5),-(g*2.3+hh*0.5)],[-(g*2.3+hw*0.5),-(g*2.3+hh*0.5)],
         [(g*2.3+hw*0.5),(g*2.3+hh*0.5)],[-(g*2.3+hw*0.5),(g*2.3+hh*0.5)],
         [(g*3.2+hw*0.4),-(g*3.2+hh*0.4)],[-(g*3.2+hw*0.4),-(g*3.2+hh*0.4)],
         [(g*3.2+hw*0.4),(g*3.2+hh*0.4)],[-(g*3.2+hw*0.4),(g*3.2+hh*0.4)],
         /* 轴向阶梯位（2026-12-15 新增）：极密集簇（如登月任务簇 6 个天体
            在窄屏 2.2× 下全部挤在 15px 内）用任何「围绕星点」的候选位都会
            互相撞死——6 个 ~80px 宽的标签不可能塞进 15px。
            只有把标签沿 x 轴拉开成阶梯才放得下。
            步长必须 ≥ 标签宽度（k*(tw+g)），否则相邻阶梯仍会横向相撞。 */
         [(tw+g),-(g*0.4+hh*0.4)],[-(tw+g),-(g*0.4+hh*0.4)],
         [(tw+g),(g*0.4+hh*0.4)],[-(tw+g),(g*0.4+hh*0.4)],
         [(2*(tw+g)),-(g*0.4+hh*0.4)],[-(2*(tw+g)),-(g*0.4+hh*0.4)],
         [(2*(tw+g)),(g*0.4+hh*0.4)],[-(2*(tw+g)),(g*0.4+hh*0.4)],
         [(3*(tw+g)),-(g*0.4+hh*0.4)],[-(3*(tw+g)),-(g*0.4+hh*0.4)],
         [(3*(tw+g)),(g*0.4+hh*0.4)],[-(3*(tw+g)),(g*0.4+hh*0.4)],
         [(4*(tw+g)),-(g*0.4+hh*0.4)],[-(4*(tw+g)),-(g*0.4+hh*0.4)],
         [(4*(tw+g)),(g*0.4+hh*0.4)],[-(4*(tw+g)),(g*0.4+hh*0.4)]];
}
function flushLabels(){
 if(!labelQueue.length)return;
 const fam=getComputedStyle(document.body).fontFamily;
 /* 字号随倍率放大，高倍率下名称清晰可读 */
 const fs=Math.max(11,Math.min(19,11+Math.log2(Math.max(1,zoom))*.85));
 ctx.textBaseline="middle";
 const items=labelQueue.slice().sort((a,b)=>b.prio-a.prio);
 const placed=[];
 /* UI 面板占位：标签不得压在图例/顶栏/底栏/方向盘上 */
 const uiRects=[];
 document.querySelectorAll(".legend,.hud,.topbar,.pad,.card.on,.filters").forEach(el=>{
  if(!el.offsetParent&&getComputedStyle(el).position!=="fixed")return;
  const b=el.getBoundingClientRect();
  if(b.width>0&&b.height>0)uiRects.push({x:b.x-4,y:b.y-4,w:b.width+8,h:b.height+8});
 });
 for(const l of items){
  ctx.font="600 "+fs.toFixed(1)+"px "+fam;
  const tw=ctx.measureText(l.text).width;
  let done=false;
  const fixed=!!l.opt.align;
  const gap=(l.opt.gap||Math.max(12,fs*1.3));
  const cands=fixed?LBL_CANDS:labelCands(tw,fs);
  for(let ci=0;ci<cands.length;ci++){
   const c=cands[ci];
   let cx,cy,al=l.opt.align||null;
   if(fixed){ cx=l.x+c[0]*gap; cy=l.y+c[1]*gap; }
   else{
    cx=l.x+c[0]; cy=l.y+c[1];
    if(!al) al=c[0]<0?"right":c[0]>0?"left":"center";
   }
   const tmp={x:cx,y:cy,opt:{align:al}};
   const r=labelRect(tmp,tw,fs);
   if(r.x<2||r.y<2||r.x+r.w>W-2||r.y+r.h>H-2)continue;
   let hit=false;
   for(const p of placed){ if(rectsOverlap(r,p)){hit=true;break;} }
   if(!hit)for(const u of uiRects){ if(rectsOverlap(r,u)){hit=true;break;} }
   if(hit)continue;
   ctx.font="600 "+fs.toFixed(1)+"px "+fam;
   ctx.textAlign=al||"center";
   ctx.fillStyle=l.color;
   ctx.fillText(l.text,cx,cy);
   placed.push(r);
   done=true;
   break;
  }
  /* 无可用位置则跳过（宁可少一个标签，也不要糊成一团） */
  if(!done){ /* intentionally dropped */ }
 }
 labelQueue.length=0;
}
function drawStars(t,pts){
 /* 视图可见性：几何视图只显示属于该坐标系的对象。
    crew（航天员）有独立坐标系，只在「中国航天员」视图出现；
    反之 crew 视图只显示 crew，不混入天体。 */
 const order=[...D].filter(o=>visible(o)&&o.id!=="sun"
   &&!(viewMode==="geo"&&!o.geo)&&!(viewMode==="l2"&&!o.l2)
   &&!(viewMode==="crew"&&o.cat!=="crew")
   &&!(viewMode!=="crew"&&o.cat==="crew"))
  .sort((a,b)=>(pts[b.id]?.z??0)-(pts[a.id]?.z??0));
 for(const o of order){
  const p=pts[o.id]; if(!p||p.z>1.25)continue;
  const col=CATMAP[o.cat].color;
  /* 星点半径随缩放对数增长（有上限），高倍率下每个天体都能清楚分辨 */
  const zr=Math.min(1+Math.max(0,zoom-1)*.16,4.0)*(1+Math.log2(Math.max(1,zoom))*.10);
  const base=o.r*p.persp*zr*(.85+.15*Math.sin(t*o.sp+o.ph));
  /* 半径上限按视口比例，但高倍率下同步放宽，避免星点挤成一点 */
  const R0=Math.max(1.5,Math.min(base,Math.min(W,H)*(.045+Math.min(.06,Math.log2(Math.max(1,zoom))*.012))));
  const bright=o.lit?1:.62;
  /* 光晕半径不再随 R0 线性放大（会互相压盖），改为温和倍率并按视口绝对封顶 */
  const haloR=Math.min(R0*(o.star?3.0:2.2),Math.min(W,H)*.16);
  const gr=ctx.createRadialGradient(p.x,p.y,0,p.x,p.y,haloR);
  gr.addColorStop(0,hexA(col,(o.lit?.5:.28)*bright));
  gr.addColorStop(.35,hexA(col,(o.lit?.16:.09)*bright));
  gr.addColorStop(1,hexA(col,0));
  ctx.fillStyle=gr; ctx.beginPath(); ctx.arc(p.x,p.y,haloR,0,6.28); ctx.fill();
  ctx.fillStyle=o.lit?"#FFFFFF":col; ctx.globalAlpha=o.lit?1:.8;
  ctx.beginPath(); ctx.arc(p.x,p.y,R0*(o.lit?1.15:1),0,6.28); ctx.fill();
  ctx.globalAlpha=1;
  if(o.star){ ctx.strokeStyle=hexA(col,.5); ctx.lineWidth=1; ctx.beginPath(); ctx.arc(p.x,p.y,R0*1.75,0,6.28); ctx.stroke(); }
  if(selected===o.id){
   ctx.strokeStyle="#FFFFFF"; ctx.lineWidth=1.8;
   ctx.beginPath(); ctx.arc(p.x,p.y,R0*3+5+Math.sin(t*3)*2,0,6.28); ctx.stroke();
  }
  /* 名称标签交给统一避让系统排布（见 labelQueue / flushLabels）
     L2 视图与 crew 视图对象数很少，名称始终显示，不必等放大到 1.15× */
  if((viewMode==="l2"||viewMode==="crew"||zoom>=1.15)&&p.x>-60&&p.x<W+60&&p.y>0&&p.y<H){
   const nm=lang==="en"?(o.en||o.n):o.n;
   /* 地面台站贴在地球表面，标签向外偏移，避免压住地球本体 */
   const off=(viewMode==="geo"&&o.geo&&o.geo.alt_km<=0)?22:0;
   /* 标签优先级：被选中 > 簇心天体（月球——阿波罗/嫦娥/SLIM/阿耳忒弥斯全聚在它周围，
      月球名一丢，整簇就没有方位了）> 已点亮 > 普通。
      注意 prio 与 color 的位置此前写反：prio 恒为 0，且 fillStyle 被赋成非法数字而被浏览器忽略，
      标签既抢不到位置、颜色也沿用上一个星点。 */
   const prio=selected===o.id?3:(LBL_HUB.has(o.id)?2:(o.lit?1:0));
   pushLabel(nm,p.x,p.y-R0-6-off,prio,col);
  }
  o._sx=p.x; o._sy=p.y; o._sr=R0; o._vis=true;
 }
 D.forEach(o=>{ if(!visible(o))o._vis=false; });
}
function drawParticles(){
 for(let i=particles.length-1;i>=0;i--){
  const p=particles[i]; p.x+=p.vx; p.y+=p.vy; p.vx*=.96; p.vy*=.96; p.life-=.022;
  if(p.life<=0){particles.splice(i,1);continue;}
  ctx.globalAlpha=p.life; ctx.fillStyle=p.color;
  ctx.beginPath(); ctx.arc(p.x,p.y,2.2*p.life+.6,0,6.28); ctx.fill();
 }
 ctx.globalAlpha=1;
}
function hexA(hex,a){ const h=hex.replace("#",""),n=parseInt(h,16); return `rgba(${(n>>16)&255},${(n>>8)&255},${n&255},${a})`; }
let last=performance.now();
function loop(now){
 const dt=Math.min((now-last)/1000,.05); last=now;
 if(viewMode==="tl"){ requestAnimationFrame(loop); return; }
 if(!dragging){ yaw+=velY; pitch+=velP; velY*=.94; velP*=.94; }
 yaw+=(tYaw-yaw)*.09; pitch+=(tPitch-pitch)*.09;
 zoom+=(tZoom-zoom)*.09; panX+=(tPanX-panX)*.09; panY+=(tPanY-panY)*.09;
 pitch=Math.max(-1.35,Math.min(1.35,pitch));
 tZoom=Math.max(ZOOM_MIN,Math.min(ZOOM_MAX,tZoom));
 drawBG(now/1000);
 if(viewMode==="sun")drawOrbits(now/1000);
 if(viewMode==="geo")drawGeoOrbits(now/1000);
 if(viewMode==="l2")drawL2Scene(now/1000);
 if(viewMode==="crew")drawCrewScene(now/1000);
 const pts={}; D.forEach(o=>{pts[o.id]=project(o);});
 if(viewMode==="sun"){ drawHierarchy(pts); drawSun(now/1000); }
 else if(viewMode==="geo"){ drawEarthMarker(now/1000); }
 else if(viewMode==="crew"){ drawCrewHub(now/1000); }
 else if(viewMode!=="l2") drawLinks(pts);
 /* 星座只在日心/天球视图绘制：crew 视图有自己的坐标系，
    画天球星座会把连线拉过航天员环，视觉上像是错乱的连线。 */
 if(viewMode!=="geo"&&viewMode!=="l2"&&viewMode!=="crew")drawConstellations(now/1000);
 drawStars(now/1000,pts); flushLabels(); drawParticles();
 /* 倍率指示器每帧刷新 */
 const zl=document.getElementById("zoomLvl");
 if(zl)zl.textContent="×"+(zoom<10?zoom.toFixed(1):Math.round(zoom));
 requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

/* ============================================================
   INTERACTION — focus-anchored zoom
   ============================================================ */
function hit(x,y){
 let best=null,bd=1e9;
 for(const o of D){
  if(!visible(o)||!o._vis)continue;
  const d=Math.hypot(x-o._sx,y-o._sy);
  if(d<Math.max(o._sr*2.8,18)&&d<bd){bd=d;best=o;}
 }
 return best;
}
/* 自适应缩放步进：低倍率用小步长（精细），高倍率用大步长（快速抵达上限）。
   固定步长曾导致「从 1× 想到 60× 要点 26 次」，用户因此认为倍率不够用。 */
function zoomStep(dir){
 const z=Math.max(1,zoom);
 /* 步长随当前倍率的对数增长：每点一次约前进三分之一数量级 */
 const step=Math.pow(10,1/3);
 if(dir>0)return z<8?1.45:(z<80?1.9:2.6);
 return z>500?.30:(z>50?.45:(z>8?.62:.78));
}
function zoomAt(factor,ax,ay,instant){
 const old=tZoom;
 tZoom=Math.max(ZOOM_MIN,Math.min(ZOOM_MAX,tZoom*factor));
 if(tZoom===old)return;
 // 用当前渲染状态反推锚点世界坐标，避免平滑插值造成焦点漂移
 const wx=(ax-W/2-panX)/zoom, wy=(ay-H/2-panY)/zoom;
 tPanX=ax-W/2-wx*tZoom;
 tPanY=ay-H/2-wy*tZoom;
 if(instant){ zoom=tZoom; panX=tPanX; panY=tPanY; }
}
let lastTouchX=null,lastTouchY=null;
function rememberTouch(e){ if(e.touches&&e.touches.length){lastTouchX=e.touches[0].clientX;lastTouchY=e.touches[0].clientY;} }
function pointers(e){ return [...(e.touches?e.touches:[{clientX:e.clientX,clientY:e.clientY}])].map(t=>({x:t.clientX,y:t.clientY})); }
let pinchD=0,pinchMid=null;
/* ===== 统一手势状态机（真机可用） =====
   · 单指短按拖动 (<HOLD_MS) = 旋转星图
   · 单指长按 (>=HOLD_MS) 进入平移模式，之后拖动 = 上下左右平移画面
   · 双指捏合 = 以中点为锚缩放 + 跟随中点平移
   · 方向键 ✥ = 点击平移，宿主浏览器无法接管
   旧方案用 pointer 管旋转 / touch 管平移，真机上 pointerdown 早于 touchstart，
   第二指落下会把 dragging 复位，pointermove 抢先把双指当旋转——合成事件测不出。
   现在旋转与平移共用同一套 pointer 事件流，由 holdTimer / panMode 严格互斥。 */
const activePointers=new Set();
let pinching=false, panMode=false, holdTimer=null, holdPointer=null, panBadge=null;
const HOLD_MS=420;
function multiTouch(){ return pinching||activePointers.size>=2; }
function showPanBadge(on){
 if(!panBadge){
  panBadge=document.createElement("div"); panBadge.id="panBadge";
  panBadge.style.cssText="position:fixed;left:50%;top:58px;transform:translateX(-50%);z-index:9997;display:none;padding:7px 15px;border-radius:20px;border:1px solid var(--mint);background:rgba(10,26,38,.94);color:var(--mint);font-size:12.5px;font-weight:700;box-shadow:0 6px 20px rgba(0,0,0,.5);pointer-events:none";
  document.body.appendChild(panBadge);
 }
 panBadge.textContent=tx("panHint"); panBadge.style.display=on?"block":"none";
}
function clearHold(){ if(holdTimer){clearTimeout(holdTimer);holdTimer=null;} }
function enterPanMode(){
 panMode=true; dragging=false; velY=velP=0;
 cv.style.cursor="move"; showPanBadge(true); sfxClick();
}
function exitPanMode(){ panMode=false; cv.style.cursor="grab"; showPanBadge(false); }
cv.addEventListener("pointerdown",e=>{
 activePointers.add(e.pointerId);
 if(multiTouch()){ clearHold(); if(panMode)exitPanMode(); dragging=false; velY=velP=0; return; }
 dragging=true;moved=false;lastX=e.clientX;lastY=e.clientY;
 clearHold();
 holdPointer=e.pointerId;
 holdTimer=setTimeout(()=>{
  if(activePointers.size===1 && holdPointer===e.pointerId && dragging && !multiTouch()) enterPanMode();
 },HOLD_MS);
 cv.setPointerCapture?.(e.pointerId); AC();
});
cv.addEventListener("pointermove",e=>{
 if(activePointers.size!==1||multiTouch())return;
 const dx=e.clientX-lastX,dy=e.clientY-lastY;
 if(panMode){
  if(Math.abs(dx)+Math.abs(dy)>2)moved=true;
  panX+=dx;panY+=dy;tPanX+=dx;tPanY+=dy;
  lastX=e.clientX;lastY=e.clientY; return;
 }
 if(!dragging)return;
 if(Math.abs(dx)+Math.abs(dy)>3){ moved=true; clearHold(); }
 tYaw-=dx*.005; tPitch+=dy*.005; velY=-dx*.0016; velP=dy*.0016;
 lastX=e.clientX;lastY=e.clientY;
});
cv.addEventListener("pointerup",e=>{
 clearHold(); activePointers.delete(e.pointerId);
 const wasPan=panMode; if(wasPan)exitPanMode();
 if(!dragging)return; dragging=false;
 if(!moved&&!wasPan){ const o=hit(e.clientX,e.clientY); if(o)select(o); else closeCard(); }
});
/* 浏览器接管手势时必发 pointercancel。若不同时复位 pinch 状态，
   multiTouch() 会永远为 true，单指旋转 / 长按平移 / 双指捏合会全部失灵。 */
cv.addEventListener("pointercancel",e=>{
 clearHold(); activePointers.delete(e.pointerId);
 dragging=false; if(panMode)exitPanMode();
 if(pinching||!activePointers.size){ pinching=false; pinchD=0; pinchMid=null; }
});
/* 滚轮 / 触控板双指（三态：自动 / 平移 / 缩放）
   · ctrl+滚轮（触控板捏合）→ 焦点缩放，任何模式都生效
   · 「自动」= 按滚轮来源分流【本次修复的核心】：
       鼠标滚轮 → 缩放（deltaMode 0 且 |deltaY| 为 100 的整数倍，如 ±100/±120）
       触控板双指滑动 → 平移（delta 细小、常带小数或带 deltaX）
     此前默认恒为「平移」，导致鼠标用户滚轮只能平移、完全无法缩放——
     这正是「放大缩放失灵」被反复报障的根源。触控板仍保��平移（其双指滑动
     若一律当缩放处理，横向滑动 deltaY=0 会一路放大到几十倍，是老问题）。
   · 「平移 / 缩放」为手动锁定，供偏好固定者使用（写入 localStorage）。 */
let wheelMode=(()=>{try{return localStorage.getItem("cosmos_wheel_mode")||"auto";}catch(e){return "auto";}})();
/* 鼠标滚轮判定：行模式/页模式（Firefox/旧IE 的实体滚轮）→ 鼠标；
   像素模式下 |deltaY| 为 50 的整数倍（±100/±120/±50）→ 鼠标；否则为触控板。
   ★ 阈值不能只看 100：移动端（手机浏览器 / 触摸仿真）会把滚轮 delta 折半
     （实测 CDP 移动视口下 deltaY=-100 被折成 -50），阈值若卡在 100，
     真机上的鼠标滚轮会被误判成触控板 → 又变成「只能平移、不能缩放」。 */
function isMouseWheel(e){
 if(e.deltaMode===1||e.deltaMode===2) return true;
 return e.deltaMode===0 && Number.isInteger(e.deltaY) && Math.abs(e.deltaY)>=50 && !e.deltaX;
}
function effectiveWheelMode(e){
 if(wheelMode==="zoom"||wheelMode==="pan") return wheelMode;
 return isMouseWheel(e)?"zoom":"pan";
}
function applyWheelMode(){
 const b=document.getElementById("wheelMode"); if(!b)return;
 const label=tx(wheelMode==="pan"?"wheelPan":wheelMode==="zoom"?"wheelZoom":"wheelAuto");
 const v=document.getElementById("wheelModeVal"); if(v)v.textContent=label;
 b.title=label; b.setAttribute("aria-label",label);
}
/* 可滚动面板内部保留原生滚动（时间轴 / 真实尺度 / 档案卡 / 搜索结果） */
const SCROLLABLE_SEL=".tl-body,.sc-body,.cardBody,.results";
function inScrollable(t){ return !!(t&&t.closest&&t.closest(SCROLLABLE_SEL)); }
/* 滚轮监听挂在 document 而非 canvas：画布之外的界面（顶栏 / 图例 / 筛选条）
   同样能缩放，且覆盖层不再把滚轮事件截断——此前只有 canvas 收得到。 */
document.addEventListener("wheel",e=>{
 if(inScrollable(e.target)) return;             /* 面板内滚动优先，不劫持 */
 if(e.ctrlKey||e.metaKey){ e.preventDefault(); zoomAt(Math.exp(-e.deltaY*.01),e.clientX,e.clientY,true); return; }
 if(effectiveWheelMode(e)==="pan"){
  e.preventDefault();
  const k=e.deltaMode===1?16:(e.deltaMode===2?400:1);
  const dx=(e.deltaX||0)*k, dy=(e.deltaY||0)*k;
  if(dx||dy){ panX+=dx; panY+=dy; tPanX+=dx; tPanY+=dy; }
  return;
 }
 e.preventDefault();
 zoomAt(e.deltaY>0?zoomStep(-1):zoomStep(1),e.clientX,e.clientY,true);
},{passive:false});
/* 双指捏合：跟随双指中点平移，并以中点为锚点缩放；阻止浏览器整页缩放
   ★ 挂在 document（捕获阶段）而非 canvas：
     顶栏 / 视图标签页 / 图例 / 筛选条都是浮在画布之上的覆盖层，
     手指落在这些元素上时 canvas 收不到 touch 事件 → 捏合完全无响应（死区），
     用户表现为「双指集中某个区域放大，结果没反应」。现改为全页面生效，
     手指落点不再影响能否缩放。 */
document.addEventListener("touchstart",e=>{
 rememberTouch(e);
 if(e.touches.length===2&&!inScrollable(e.target)){
  e.preventDefault();
  clearHold(); if(panMode)exitPanMode();
  pinching=true;
  const p=pointers(e);
  pinchD=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
  pinchMid={x:(p[0].x+p[1].x)/2,y:(p[0].y+p[1].y)/2};
  dragging=false; velY=velP=0;
 }
},{passive:false,capture:true});
document.addEventListener("touchmove",e=>{
 rememberTouch(e);
 if(e.touches.length===2&&!inScrollable(e.target)){
  e.preventDefault();
  const p=pointers(e);
  const d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
  const m={x:(p[0].x+p[1].x)/2,y:(p[0].y+p[1].y)/2};
  if(!pinchD){
   /* 自愈：浏览器合并事件时可能漏掉 touchstart，pinchD 为 0 会让捏合完全无响应，
      浏览器随即接管手势 → 整页放大。这里补算基准，捏合立刻恢复。 */
   pinching=true; clearHold(); if(panMode)exitPanMode();
   dragging=false; velY=velP=0;
   pinchD=d; pinchMid=m; return;
  }
  const dx=m.x-pinchMid.x,dy=m.y-pinchMid.y;
  panX+=dx;panY+=dy;tPanX+=dx;tPanY+=dy;
  zoomAt(d/pinchD,m.x,m.y,true);
  pinchD=d; pinchMid=m;
 }
},{passive:false,capture:true});
function endPinch(e){ if(!e.touches||e.touches.length<2){pinchD=0;pinchMid=null;pinching=false;} rememberTouch(e); }
/* ★ endPinch 也挂 document：手指抬起时若落在覆盖层上，canvas 收不到 touchend，
   pinch 状态会卡住（pinching 恒真 → multiTouch() 恒真 → 单指旋转/长按平移全死）。
   这是历史上「捏合后其他手势失灵」的根因之一。 */
document.addEventListener("touchend",endPinch,{passive:true,capture:true});
document.addEventListener("touchcancel",endPinch,{passive:true,capture:true});
/* Safari 原生捏合手势：不让浏览器缩放整页，转为星图焦点缩放 */
let gestureBase=0;
document.addEventListener("gesturestart",e=>{
 e.preventDefault(); gestureBase=e.scale||1;
},{passive:false});
document.addEventListener("gesturechange",e=>{
 e.preventDefault();
 if(!gestureBase)return;
 zoomAt((e.scale||1)/gestureBase,lastTouchX??W/2,lastTouchY??H/2,true);
 gestureBase=e.scale||1;
},{passive:false});
document.addEventListener("gestureend",e=>{ e.preventDefault(); gestureBase=0; },{passive:false});
document.addEventListener("wheel",e=>{ if(e.ctrlKey&&!e.target.closest("canvas"))e.preventDefault(); },{passive:false});
window.addEventListener("keydown",e=>{
 if(e.target.tagName==="INPUT")return;
 if(e.key==="ArrowLeft")tYaw-=.12; if(e.key==="ArrowRight")tYaw+=.12;
 if(e.key==="ArrowUp")tPitch-=.12; if(e.key==="ArrowDown")tPitch+=.12;
 if(e.key==="+"||e.key==="=")zoomAt(1.12,W/2,H/2); if(e.key==="-")zoomAt(.89,W/2,H/2);
 if(e.code==="Space"){e.preventDefault();randomPick();}
 if(e.key==="Escape")closeCard();
});

/* ============================================================
   CARD / SELECT
   ============================================================ */
const card=document.getElementById("card");
function flyTo(o){
 const mobile=innerWidth<=760;
 if(viewMode==="geo"){
  /* 近地轨道视图：保持地球居中，平移到目标天体，并放大到可清楚分辨 */
  const g=o.geo;
  if(!g)return;
  tYaw=-.55; tPitch=-.42;
  tZoom=Math.max(tZoom,Math.min(ZOOM_MAX,3.2));
  const c=coord(o), base=projectXYZ(c[0],c[1],c[2],tYaw,tPitch,tZoom,0,0);
  tPanX=(mobile?W*.5:W*.36)-base.x;
  tPanY=(mobile?H*.42:H*.5)-base.y;
  return;
 }
 if(viewMode==="sun"){
  /* 日心视图保持俯视，只做平移与放大，避免轨道环被转乱 */
  tYaw=SUN_YAW; tPitch=SUN_PITCH; tZoom=Math.max(tZoom,2.0);
  const c=coord(o), base=projectXYZ(c[0],c[1],c[2],SUN_YAW,SUN_PITCH,tZoom,0,0);
  tPanX=(mobile?W*.5:W*.36)-base.x;
  tPanY=(mobile?H*.40:H*.5)-base.y;
  return;
 }
 if(viewMode==="l2"){
  /* L2 视图：保持地球—L2 的取景角度，平移到目标并放大到能单独点开 */
  const L=o.l2; if(!L)return;
  tYaw=0.5236; tPitch=-0.3142;
  tZoom=Math.max(tZoom,Math.min(ZOOM_MAX,5.5));
  const c=coord(o), base=projectXYZ(c[0],c[1],c[2],tYaw,tPitch,tZoom,0,0);
  tPanX=(mobile?W*.5:W*.36)-base.x;
  tPanY=(mobile?H*.42:H*.5)-base.y;
  return;
 }
 const x=o.x,y=o.y,z=o.z;
 let ty=Math.atan2(-x,z), tp=Math.atan2(y,Math.hypot(x,z));
 while(ty-tYaw>Math.PI)ty-=6.283; while(ty-tYaw<-Math.PI)ty+=6.283;
 tYaw=ty; tPitch=Math.max(-1.2,Math.min(1.2,tp));
 tZoom=Math.max(tZoom,1.9);
 /* leave room for the card: shift the focused star away from the panel */
 tPanX=mobile?0:-Math.min(W*.19,240);
 tPanY=mobile?-Math.min(H*.22,185):0;
}
function selectedIndex(){ return selected?D.findIndex(o=>o.id===selected):-1; }
function select(o){
 if(viewMode==="tl"||viewMode==="scale")switchView(o.geo?"geo":"sun");
 /* 日心视图里 L2 层的四台望远镜落在同一个点（物理上确实同处 L2），
    放大也分不开——所以点中它们时自动切到独立的 L2 视图，而不是把用户卡在原地 */
 else if(viewMode==="sun"&&o.l2)switchView("l2");
 /* 航天员同理：他们有自己的 crew 坐标系，在日心视图里落点重合 */
 else if(viewMode==="sun"&&o.cat==="crew")switchView("crew");
 selected=o.id; selectedIndex.cache=null;
 flyTo(o); sfxWhoosh(); renderCard(o);
 card.classList.add("on"); cardOpen=true;
 updateHUD();
}
function closeCard(){ card.classList.remove("on"); cardOpen=false; selected=null; }
function renderCard(o){
 const c=CATMAP[o.cat], ct=CTRYMAP[o.country];
 card.style.setProperty("--cc",c.color);
 document.getElementById("cCat").textContent=lang==="en"?c.en:`${c.name} · ${c.en}`;
 document.getElementById("cCat").style.color=c.color;
 document.getElementById("cCat").style.borderColor=c.color;
 const names=document.getElementById("cNames");
 if(lang==="en") names.innerHTML=`<div class="enOnly">${o.en}</div><div class="zhSub">${o.n}</div>`;
 else if(lang==="zh") names.innerHTML=`<h2>${o.n}</h2><div class="en2">${o.en}</div>`;
 else names.innerHTML=`<h2>${o.n}</h2><div class="en2">${o.en}</div>`;
 const yr=o.year||o.yr;
 document.getElementById("cMeta").innerHTML=`<span>◈ ${o.by}</span><span>◷ ${yr}</span><span style="color:${ct.color}">● ${lang==="en"?ct.en:ct.name}</span>`;
 const org=o.origin||{zh:"自然天体 · 全人类共享",en:"Natural body · shared by humanity"};
 const ob=document.getElementById("cOrigin"); ob.style.setProperty("--oc",ct.color);
 ob.innerHTML=`<span class="ol">${lang==="en"?"COUNTRY / AGENCY":"国家 / COUNTRY"}</span><span class="ov">${lang==="en"?org.en:lang==="zh"?org.zh:org.zh+'<span class="oe">'+org.en+'</span>'}</span>`;
 document.getElementById("cDesc").textContent=o.d;
 document.getElementById("cDescEn").innerHTML=lang==="zh"?"":`<p class="desc en">${o.dEn}</p>`;
 document.getElementById("cFacts").innerHTML=o.f.map(f=>`<li>${f}</li>`).join("")+(lang==="zh"?"":o.fEn.map(f=>`<li class="en">${f}</li>`).join(""));
 document.getElementById("cFun").textContent=o.fun;
 document.getElementById("cFunEn").textContent=lang==="zh"?"":o.funEn;
 const lb=document.getElementById("light"),lbl=lb.querySelector("[data-i18n]");
 lbl.textContent=o.lit?tx("litDone"):tx("lightUp");
 lb.style.opacity=o.lit?".6":"1";
 document.getElementById("litTag").textContent=o.lit?"★ "+(lang==="en"?"Lit":"已点亮"):"";
}
document.getElementById("close").onclick=closeCard;
document.getElementById("light").onclick=()=>{
 const o=BYID[selected]; if(!o)return;
 if(o.lit){ toast(tx("toastLit")); return; }
 o.lit=true; lit.add(o.id); save();
 spawn(o._sx,o._sy,CATMAP[o.cat].color); sfxLight();
 renderCard(o); updateHUD();
 if(lit.size===TOTAL){ sfxWin(); finale(); }
 else if([10,25,40].includes(lit.size)){ const m=I18N.toastMilestone(lit.size); toast(m[lang]??m.zh); }
};
document.getElementById("next").onclick=()=>{ const i=selectedIndex(),o=D[(i+1)%TOTAL]; select(o); };
document.getElementById("prev").onclick=()=>{ const i=selectedIndex(),o=D[(i-1+TOTAL)%TOTAL]; select(o); };
document.getElementById("nextLit").onclick=()=>{
 const pool=D.filter(visible); const next=pool.find(o=>!o.lit)||pool[0];
 if(next)select(next); else toast(tx("toastAll"));
};
function randomPick(){
 const pool=D.filter(o=>visible(o)&&!o.lit);
 const arr=pool.length?pool:D.filter(visible);
 if(arr.length)select(arr[Math.floor(Math.random()*arr.length)]);
}
document.getElementById("random").onclick=randomPick;
document.getElementById("reset").onclick=()=>{
 if(viewMode==="sun"){tYaw=SUN_YAW;tPitch=SUN_PITCH;}else{tYaw=-.55;tPitch=-.18;}
 tZoom=1;tPanX=0;tPanY=0;
};
document.getElementById("zoomIn").onclick=()=>zoomAt(zoomStep(1),W/2,H/2);
document.getElementById("zoomOut").onclick=()=>zoomAt(zoomStep(-1),W/2,H/2);
const wmBtn=document.getElementById("wheelMode");
if(wmBtn)wmBtn.onclick=()=>{
 /* 三态循环：自动 → 缩放 → 平移 → 自动
    「自动」按滚轮来源分流（鼠标滚轮缩放 / 触控板双指平移），
    手动锁定两态供偏好固定者使用。 */
 wheelMode=wheelMode==="auto"?"zoom":wheelMode==="zoom"?"pan":"auto";
 try{localStorage.setItem("cosmos_wheel_mode",wheelMode);}catch(e){}
 applyWheelMode(); sfxClick();
};
document.getElementById("sound").onclick=e=>{soundOn=!soundOn;e.currentTarget.querySelector("[data-i18n]").textContent=soundOn?tx("soundOn"):tx("soundOff");if(soundOn)sfxClick();};

/* ============================================================
   HUD / FILTERS / LEGEND / SEARCH
   ============================================================ */
function updateHUD(){
 const n=lit.size,pct=Math.round(n/TOTAL*100);
 document.getElementById("sTotal").textContent=TOTAL;
 document.getElementById("sLit").textContent=n;
 document.getElementById("sPct").textContent=pct+"%";
 document.getElementById("barTxt").textContent=`${n} / ${TOTAL}`;
 document.getElementById("fill").style.width=pct+"%";
 const zl=document.getElementById("zoomLvl");
 if(zl)zl.textContent="×"+(zoom<10?zoom.toFixed(1):Math.round(zoom));
 const zm=document.getElementById("zoomMax");
 if(zm)zm.textContent="/ ×"+ZOOM_MAX;
 document.querySelectorAll("#legend .chip").forEach(el=>{
  const id=el.dataset.id;
  /* 图例只列出当前视图里真实存在的分类：
     crew 视图只有航天员，其他视图没有航天员——
     否则会出现 9 个分类全是 0/0 的空图例。 */
  const inView=(viewMode==="crew")?(id==="crew"):(id!=="crew");
  el.style.display=inView?"":"none";
  if(!inView)return;
  el.querySelector(".n").textContent=D.filter(o=>o.cat===id&&o.lit).length+"/"+D.filter(o=>o.cat===id).length;
 });
 /* crew 视图的图例改为底部横排：左侧竖排会压住航天员姓名与标签 */
 const _lg=document.querySelector(".legend");
 if(_lg) _lg.classList.toggle("lg-crew",viewMode==="crew");
}
function renderLegend(){
 const legend=document.getElementById("legend"); legend.innerHTML="";
 CATS.forEach(c=>{
  const el=document.createElement("div");el.className="chip"+(hidden.has(c.id)?" off":"");el.dataset.id=c.id;
  const nm=lang==="en"?c.en:c.name;
  el.innerHTML=`<span class="dot" style="background:${c.color};color:${c.color}"></span><span>${nm}</span><span class="n">0/0</span>`;
  el.onclick=()=>{ if(hidden.has(c.id))hidden.delete(c.id);else hidden.add(c.id); el.classList.toggle("off",hidden.has(c.id)); if(selected&&!visible(BYID[selected]))closeCard(); updateHUD(); if(viewMode==="tl")renderTimeline(); };
  legend.appendChild(el);
 });
 /* 移动端：图例竖排会挡住左侧一整片星点（旧版实测 24 个天体点不到）。
    改为可折叠抽屉：默认收起成一条手柄（只占一行，不遮任何星点），
    点手柄展开完整分类列表，再点收起。 */
 const hnd=document.createElement("button");
 hnd.className="legend-handle"; hnd.type="button";
 hnd.innerHTML=`<span class="lh-dot"></span><span class="lh-t">${lang==="en"?"Legend":"图例"}</span><span class="lh-arrow">▾</span>`;
 hnd.onclick=()=>{
  const open=legend.classList.toggle("open");
  hnd.classList.toggle("on",open);
  hnd.querySelector(".lh-arrow").textContent=open?"▴":"▾";
  sfxClick();
 };
 legend.appendChild(hnd);
 legend.classList.toggle("open",false);
}
function renderFilters(){
 const box=document.getElementById("filters"); box.innerHTML="";
 COUNTRIES.forEach(c=>{
  const el=document.createElement("div");
  el.className="fchip"+(countryFilter===c.id?" on":"");
  const bg=countryFilter===c.id?c.color:"transparent";
  const dot=c.id==="all"?"var(--mint)":c.color;
  el.innerHTML=`<span class="dot" style="background:${dot};color:${dot}"></span>${lang==="en"?c.en:c.name}${countryFilter===c.id?` <b style="font-size:10px">${D.filter(o=>countryFilter==="all"||o.country===countryFilter).length}</b>`:""}`;
  el.style.background=bg;
  el.onclick=()=>{ countryFilter=c.id; sfxClick(); renderFilters(); updateHUD();
   if(selected&&!visible(BYID[selected]))closeCard();
   if(viewMode==="tl")renderTimeline();
  };
  box.appendChild(el);
 });
}
const q=document.getElementById("q"),res=document.getElementById("results");
q.oninput=()=>{
 const v=q.value.trim().toLowerCase();
 if(!v){res.classList.remove("on");return;}
 const m=D.filter(o=>o.n.includes(v)||o.en.toLowerCase().includes(v)||o.d.includes(v)||o.dEn.toLowerCase().includes(v)).slice(0,30);
 res.innerHTML=m.length?m.map(o=>`<div data-id="${o.id}"><span class="dot" style="background:${CATMAP[o.cat].color}"></span>${lang==="en"?o.en:o.n}<small>${lang==="en"?o.n:o.en}</small></div>`).join(""):`<div style="color:#8FA6B4">${lang==="en"?"No match":"没有找到相关星星"}</div>`;
 res.classList.add("on");
 res.querySelectorAll("[data-id]").forEach(el=>el.onclick=()=>{select(BYID[el.dataset.id]);res.classList.remove("on");q.value="";});
};
q.onkeydown=e=>{ if(e.key==="Enter"){const first=res.querySelector("[data-id]");if(first)first.click();} if(e.key==="Escape"){res.classList.remove("on");q.blur();} };
document.addEventListener("pointerdown",e=>{ if(!e.target.closest(".search"))res.classList.remove("on"); });

/* ============================================================
   TIMELINE VIEW
   ============================================================ */
const tl=document.getElementById("tl"),tlBody=document.getElementById("tlBody");
const sc=document.getElementById("sc"),scBody=document.getElementById("scBody");
function switchView(mode){
 viewMode=mode;
 const isTl=mode==="tl", isSc=mode==="scale", isGeo=mode==="geo", isL2=mode==="l2", isCrew=mode==="crew",
       isCanvas=(mode==="sky"||mode==="sun"||isGeo||isL2||isCrew), isSun=mode==="sun";
 tl.classList.toggle("on",isTl); sc.classList.toggle("on",isSc);
 cv.style.display=isCanvas?"block":"none";
 document.querySelectorAll(".vtab").forEach(b=>b.classList.toggle("on",b.dataset.view===mode));
 document.querySelector(".legend").style.display=isCanvas?"flex":"none";
 document.querySelector(".hud").style.display=isCanvas?"block":"none";
 document.getElementById("pad").classList.toggle("off",!isCanvas);
 if(isSun){
  closeCard(); tYaw=SUN_YAW; tPitch=SUN_PITCH; tZoom=1; tPanX=0; tPanY=0;
  yaw=tYaw; pitch=tPitch; zoom=tZoom; panX=0; panY=0;
 }
 if(isGeo){
  closeCard(); tYaw=-.55; tPitch=-.42; tZoom=1.9; tPanX=0; tPanY=0;
  yaw=tYaw; pitch=tPitch; zoom=tZoom; panX=0; panY=0;
 }
 if(isL2){
  /* L2 视图：原点 = 日地 L2 点，地球在 −x 侧 1.5 单位（150 万 km）。
     取景要让「地球 + 四条晕轨道 + 太阳方向」同框，因此整体略缩并右移（避开左侧图例栏）。 */
  closeCard();
  const l2pan=Math.min(140,Math.max(0,W*0.10));
  /* 取景角经数值寻优：四台望远镜在屏幕上最小间距 ≈216 px，
     同时地球在左、L2 点偏右、轨道曲线不压 HUD */
  tYaw=0.5236; tPitch=-0.3142; tZoom=1.25; tPanX=l2pan; tPanY=-20;
  yaw=tYaw; pitch=tPitch; zoom=tZoom; panX=l2pan; panY=-20;
 }
 if(isTl){ closeCard(); renderTimeline(); }
 if(isSc){ closeCard(); renderScale(); }
 if(isCrew){
  /* 中国航天员视图：原点 = 中国空间站所在的「中国航天」团簇中心，
     4 个同心环按批次分层（环内按首飞年份顺时针）。
     31 人若与中国空间站等天体共用日心坐标系就会在数据层重叠——
     放大再多倍也分不开、点不开；故单独一套坐标系。 */
  closeCard();
  /* 取景：31 人排成 4 个同心环，最外环半径 0.9（归一化单位）。
     实测人群在屏幕上占 y 186–768、x 566–1216 —— 偏右且顶端顶到顶栏，
     人名标签会被顶栏与底部 HUD 压住（用户看到「标签不见了」）。
     现：倍率降到 1.10×（人群略收紧），去掉向右的 panX（左侧图例栏不需要避让，
     crew 视图图例只有一项、在底部），并整体上移使人群中心落在画面中部安全区
     （顶栏下 215 ~ HUD 上 771，中心 ≈493）。 */
  tYaw=0.30; tPitch=-0.36; tZoom=0.95; tPanX=0;
  /* 人群纵向跨度约 570px；安全区（顶栏下 215 ~ HUD 上 771）只有 556px，
     故倍率取 0.95 让跨度收进安全区，并把中心对齐到安全区中心 y≈493。
     （实测：倍率 1.10 时人群占 148–720，顶部顶栏、底部压 HUD） */
  tPanY=Math.round(H*0.5-493)+26;
  yaw=tYaw; pitch=tPitch; zoom=tZoom; panX=tPanX; panY=tPanY;
 }
 applyTips();
 updateHUD();   /* 视图切换后图例的「当前视图过滤」需重算 */
}
["sun","sky","tl","scale"].forEach(v=>{
 const b=document.getElementById("v"+v[0].toUpperCase()+v.slice(1));
 if(b)b.onclick=()=>{sfxClick();switchView(v);};
});
document.getElementById("tlBack").onclick=()=>switchView("sun");
document.getElementById("scBack").onclick=()=>switchView("sun");
/* 视图标签按钮：直接切换到对应视图（此前未绑定事件，导致标签页点了没反应） */
document.querySelectorAll(".vtab").forEach(b=>{
 b.onclick=()=>{ sfxClick(); switchView(b.dataset.view); };
});
function renderScale(){
 /* fmt 输入统一为米(m)；太阳系对象在调用处把 km 转成 m */
 const LYm=9.4607304725808e15, AUm=1.495978707e11;
 const fmt=v=>v===0?"☉ 中心":v>=LYm?(v/LYm).toLocaleString(undefined,{maximumFractionDigits:1})+" ly":v>=1e11?(v/AUm).toFixed(v>=AUm*1000?0:2)+" AU":Math.round(v/1000).toLocaleString()+" km";
 const dly=o=>{const v=o.phys.dist_ly||((o.phys.dist_m||0)/LYm);return v>=1e9?(v/1e9).toFixed(2)+" Gly":v>=1e6?(v/1e6).toFixed(2)+" Mly":v>=1000?(v/1000).toFixed(2)+" kly":v.toFixed(2)+" ly";};
 const groups=[
  {t:{zh:"中心恒星 · 太阳系的主星",en:"Central star · the Sun"},
   s:"NASA Sun Fact Sheet · 太阳占太阳系总质量的 99.86%",
   f:o=>o.phys.frame==="star", k:o=>0,
   m:o=>`日心距 0 AU · G2V 主序星 · 直径约 139.2 万 km`},
  {t:{zh:"近地轨道 · 人造卫星与空间站",en:"Earth orbit · satellites & stations"},
   s:"CelesTrak GP 2026-12-03 · 地心距 = 地球半径 6,371 km + 轨道高度",
   f:o=>o.phys.frame==="geo", k:o=>o.phys.dist_km,
   m:o=>`倾角 ${o.phys.inc}° · ${o.phys.status==="active"?"在轨":"已退役"} · ${o.phys.epoch||""}`},
  {t:{zh:"日地 L2 轨道 · 绕 L2 点的大尺度盘旋",en:"Sun-Earth L2 orbits · wide loops around the L2 point"},
   s:"NASA / ESA 任务轨道数据 · L2 点距地球 1.5×10⁶ km · 轨道按真实类型、周期与振幅建模",
   f:o=>o.phys.frame==="l2", k:o=>o.l2.r,
   m:o=>`${o.phys.orbit_type==="lissajous"?"李萨如轨道":"晕轨道"} · 周期 ${o.phys.period_d} 天 · 距 L2 约 ${Math.round(o.l2.r*100)} 万 km`},
  {t:{zh:"太阳系行星 · 按轨道半长轴由近及远",en:"Solar-system planets · ordered by semi-major axis"},
   s:"NASA NSSDC Planetary Fact Sheet / JPL J2000 mean orbital elements",
   f:o=>o.phys.frame==="helio", k:o=>o.phys.a,
   m:o=>`a = ${o.phys.a.toFixed(3)} AU · e = ${o.phys.e.toFixed(3)} · i = ${o.phys.inc.toFixed(2)}° · 周期 ${Math.round(o.phys.period).toLocaleString()} 天`},
  {t:{zh:"天然卫星 · 绕母行星的真实轨道半径",en:"Natural moons · real orbital radius"},
   s:"NASA NSSDC · 轨道半径以 km 计",
   f:o=>o.phys.frame==="moon", k:o=>o.phys.orbit_km,
   m:o=>`绕 ${o.phys.parent} · ${Math.round(o.phys.orbit_km).toLocaleString()} km · i = ${o.phys.inc}°`},
  {t:{zh:"深空探测器与空间望远镜 · 按当前日心距",en:"Deep-space probes & telescopes · heliocentric distance"},
   s:"NASA/JPL mission status · 旅行者 1 号于 2026-11 越过 1 光日（≈173 AU）",
   f:o=>o.phys.frame==="deep", k:o=>-o.phys.dist_km,
   m:o=>`${o.phys.target} · ${o.phys.status} · RA ${o.phys.ra}° / Dec ${o.phys.dec}°`},
  {t:{zh:"地面天文台 · 地球表面",en:"Ground observatories · Earth surface"},
   s:"台址经纬度",
   f:o=>o.phys.frame==="ground", k:o=>o.id,
   m:o=>`${o.phys.site} · ${o.phys.lat}°, ${o.phys.lon}°`},
  {t:{zh:"太阳系外恒星 · 邻近的宇宙邻居",en:"Stars beyond the Solar System · our cosmic neighbours"},
   s:"SIMBAD / Yale Bright Star Catalogue (J2000 RA/Dec) / Gaia DR3 视差距离 · 以太阳为中心",
   f:o=>o.phys.frame==="sky"&&o.cat!=="scope", k:o=>o.phys.dist_m,
   m:o=>`距离 ${dly(o)} · RA ${o.phys.ra}° / Dec ${o.phys.dec}° · ${o.phys.src}`},
  {t:{zh:"星系与宇宙边界 · 从银心到可观测宇宙",en:"Galaxies & cosmic horizon · from the Galactic Centre to the observable universe"},
   /* 数量级跨度由数据实时算出，写死曾把 6.2 个数量级说成 8 个 —— 与真实参数不符 */
   s:()=>{const g2=D.filter(o=>o.phys.frame==="sky"&&o.cat==="scope").map(o=>o.phys.dist_m);
          const sp=(Math.log10(Math.max(...g2)/Math.min(...g2))).toFixed(1);
          return lang==="en"?`IAU / GRAVITY 2019 / EHT 2022 / Planck 2018 · distances span ${sp} orders of magnitude`
                            :`IAU / GRAVITY 2019 / EHT 2022 / Planck 2018 · 距离跨越 ${sp} 个数量级`;},
   f:o=>o.phys.frame==="sky"&&o.cat==="scope", k:o=>o.phys.dist_m,
   m:o=>`距离 ${dly(o)} · RA ${o.phys.ra}° / Dec ${o.phys.dec}°`},
  {t:{zh:"星座 · IAU 标准图案的亮星",en:"Constellations · bright stars of the IAU figures"},
   s:"SIMBAD / Yale BSC (J2000) · IAU WGSN 星座连线 · 每座按主要亮星中位距离定位",
   f:o=>o.phys.frame==="constellation", k:o=>o.phys.dist_m,
   m:o=>`${(o.sky?.stars||[]).length} 颗亮星 · 中位距 ${dly(o)} · ${o.phys.src}`},
 ];
 let html="";
 groups.forEach(g=>{
  const arr=D.filter(o=>visible(o)&&g.f(o)).sort((a,b)=>g.k(a)-g.k(b));
  if(!arr.length)return;
  html+=`<div class="sc-group"><h3>${lang==="en"?g.t.en:g.t.zh}</h3><div class="src">${typeof g.s==="function"?g.s():g.s}</div><div class="sc-axis">`;
  arr.forEach(o=>{
   const c=CATMAP[o.cat];
   const isCosmic=o.phys.frame==="sky"||o.phys.frame==="constellation";
   const dist=(o.phys.dist_m!==undefined)?o.phys.dist_m:(o.phys.dist_km||0)*1000;
   const barTxt=isCosmic?dly(o):fmt(dist);
   html+=`<div class="sc-row" data-id="${o.id}"><span class="bar">${barTxt}</span><span class="dot" style="background:${c.color};color:${c.color}"></span><span class="nm">${lang==="en"?(o.en||o.n):o.n}</span><span class="meta">${g.m(o)}</span><span class="num">${o.phys.src}</span></div>`;
  });
  html+=`</div></div>`;
 });
 scBody.innerHTML=html;
 scBody.querySelectorAll(".sc-row").forEach(el=>{ el.onclick=()=>select(BYID[el.dataset.id]); });
}
function renderTimeline(){
 const arr=D.filter(visible);
 const isNatural=o=>o.cat==="planet"||o.cat==="moon"||o.cat==="star";
 /* 航天员有自己的坐标系与档案，不混进「按年分组的天体」里，
    单独成组列出（点击进入 crew 视图查看档案）。 */
 const isCrew=o=>o.cat==="crew";
 const years=[...new Set(arr.filter(o=>o.year>0&&!isNatural(o)&&!isCrew(o)).map(o=>o.year))].sort((a,b)=>a-b);
 const ancient=arr.filter(isNatural);
 const crew=arr.filter(isCrew);
 let html="";
 /* —— 中国航天成就年表（独立权威年表，逐条附出处）—— */
 if(CN_MILESTONES&&(countryFilter==="all"||countryFilter==="cn")){
  const ms=CN_MILESTONES.items;
  const mtitle=lang==="en"?CN_MILESTONES.title.en:CN_MILESTONES.title.zh;
  const msub=lang==="en"?CN_MILESTONES.sub.en:CN_MILESTONES.sub.zh;
  html+=`<div class="tl-group tl-cn"><div class="tl-year">${lang==="en"?"China":"中国"}<small>${lang==="en"?"MILESTONES":"成就年表"}</small></div><div class="tl-dot" style="background:#FF8E8E;box-shadow:0 0 14px #FF8E8E"></div><div class="tl-items tl-ms">`;
  html+=`<div class="tl-mshead"><b>${mtitle}</b><span>${msub}</span></div>`;
  ms.forEach(m=>{
   const dt=m.date?`<em>${m.date}</em>`:"";
   html+=`<div class="tl-msitem" data-y="${m.y}"><div class="t"><i style="background:#FF8E8E"></i>${m.y}${dt} · ${lang==="en"?m.te:m.t}</div><div class="d">${lang==="en"?m.de:m.d}</div><div class="s">${lang==="en"?"SOURCE":"出处"}：${m.s}</div></div>`;
  });
  html+="</div></div>";
 }
 if(ancient.length){
  html+=`<div class="tl-group tl-ancient"><div class="tl-year">${lang==="en"?"Nature":"远古"}<small>${lang==="en"?"NATURAL BODIES":"自然天体"}</small></div><div class="tl-dot" style="background:#AEBEC8;box-shadow:0 0 14px #AEBEC8"></div><div class="tl-items">`;
  ancient.forEach(o=>html+=tlItem(o));
  html+="</div></div>";
 }
 if(crew.length){
  html+=`<div class="tl-group tl-crew"><div class="tl-year">${lang==="en"?"Crew":"航天员"}<small>${crew.length} ${lang==="en"?"astronauts":"位中国航天员"}</small></div><div class="tl-dot" style="background:#FFC978;box-shadow:0 0 14px #FFC978"></div><div class="tl-items">`;
  crew.forEach(o=>html+=tlItem(o));
  html+="</div></div>";
 }
 years.forEach(y=>{
  const items=arr.filter(o=>o.year===y);
  const c=CTRYMAP[items[0].country];
  html+=`<div class="tl-group"><div class="tl-year">${y}<small>${items.length} ${lang==="en"?"objects":"颗星"}</small></div><div class="tl-dot" style="background:${c.color};box-shadow:0 0 14px ${c.color}"></div><div class="tl-items">`;
  items.forEach(o=>html+=tlItem(o));
  html+="</div></div>";
 });
 tlBody.innerHTML=html||`<div style="text-align:center;color:#8FA6B4;padding:60px 0">${lang==="en"?"No objects match this filter":"当前筛选下没有星星"}</div>`;
 tlBody.querySelectorAll("[data-id]").forEach(el=>el.onclick=()=>select(BYID[el.dataset.id]));
 tlBody.scrollTop=0;
}
function tlItem(o){
 const c=CTRYMAP[o.country],cat=CATMAP[o.cat];
 const nm=lang==="en"?o.en:o.n, sub=lang==="en"?o.n:o.en;
 const cn=lang==="en"?c.en:c.name, ct=lang==="en"?cat.en:cat.name;
 /* 航天员条目：额外标注批次与飞行次数（点击进入 crew 视图看档案） */
 if(o.cat==="crew"){
  const bk=o.crew.batch, role=lang==="en"?o.crew.role_en:o.crew.role;
  const bt=lang==="en"?CREW_BATCH_EN[bk]:CREW_BATCH_ZH[bk];
  const fl=lang==="en"?`${o.crew.flights} flight${o.crew.flights>1?"s":""}`:`飞行 ${o.crew.flights} 次`;
  return `<div class="tl-item tl-crewitem" data-id="${o.id}"><div class="t"><i style="background:${cat.color}"></i>${nm}${o.lit?" ★":""}</div><div class="e">${sub}</div><div class="c">${bt} · ${role} · ${fl}</div></div>`;
 }
 const yr=o.year&&o.cat!=="planet"&&o.cat!=="moon"?` · ${o.year}`:"";
 return `<div class="tl-item" data-id="${o.id}"><div class="t"><i style="background:${c.color}"></i>${nm}${o.lit?" ★":""}</div><div class="e">${sub}</div><div class="c">${cn} · ${ct}${yr}</div></div>`;
}

/* ============================================================
   GUIDE / TOAST / FINALE
   ============================================================ */
const veil=document.getElementById("veil"),gBig=document.getElementById("gBig"),gTitle=document.getElementById("gTitle"),gText=document.getElementById("gText"),gBtn=document.getElementById("gBtn");
const steps=[
 ["🌌",()=>tx("guide1"),()=>{const m=I18N.guide1t(D.length);return m[lang]??m.zh;},"g1"],
 ["🖐️",()=>tx("guide2"),()=>tx("guide2t"),"g2"],
 ["✦",()=>tx("guide3"),()=>tx("guide3t"),"g3"]
];
let gi=0;
function showGuide(i){ const s=steps[i]; gBig.textContent=s[0];gTitle.innerHTML=s[1]();gText.innerHTML=s[2]();gBtn.textContent=tx(s[3]);
 document.getElementById("gDots").innerHTML=steps.map((_,k)=>`<i class="${k===i?'on':''}"></i>`).join(""); }
document.getElementById("help").onclick=()=>{gi=0;showGuide(0);veil.classList.add("on");};
gBtn.onclick=()=>{ sfxClick(); if(gi<steps.length-1){gi++;showGuide(gi);}else{veil.classList.remove("on");firstOpen=false;} };
if(firstOpen){ setTimeout(()=>{showGuide(0);veil.classList.add("on");},700); }
let toastT=null;
function toast(msg){ const el=document.getElementById("toast");el.textContent=msg;el.classList.add("on");clearTimeout(toastT);toastT=setTimeout(()=>el.classList.remove("on"),2600); }
function finale(){
 toast(tx("toastWin"));
 const box=document.getElementById("confetti");
 for(let i=0;i<90;i++){
  const d=document.createElement("div");
  const col=["#6EE7C8","#7EC8FF","#C9A7FF","#FFD27A","#FF9B9B"][Math.floor(R()*5)];
  d.style.cssText=`position:absolute;left:${R()*100}%;top:-20px;width:${4+R()*5}px;height:${8+R()*8}px;background:${col};opacity:.9;transform:rotate(${R()*360}deg)`;
  box.appendChild(d);
  const dur=2600+R()*2200, dx=(R()-.5)*220;
  d.animate([{transform:`translate(0,0) rotate(0deg)`,opacity:1},{transform:`translate(${dx}px,${H+60}px) rotate(${720+R()*720}deg)`,opacity:.2}],{duration:dur,easing:"ease-in"});
  setTimeout(()=>d.remove(),dur);
 }
}
/* ===== 方向控制盘：点击平移，长按连续平移 =====
   走 pointer/click，宿主浏览器无法把它当成整页缩放手势。 */
(function(){
 const pad=document.getElementById("pad"),toggle=document.getElementById("padToggle");
 if(!pad||!toggle)return;
 toggle.onclick=e=>{ e.stopPropagation(); sfxClick(); pad.classList.toggle("on"); };
 let hold=null,repeat=null;
 const step=dir=>{
  const S=64; let dx=0,dy=0;
  if(dir==="l")dx=-S; else if(dir==="r")dx=S;
  else if(dir==="u")dy=-S; else if(dir==="d")dy=S;
  panX+=dx;panY+=dy;tPanX+=dx;tPanY+=dy;
 };
 pad.querySelectorAll("[data-pad]").forEach(b=>{
  const go=e=>{
   e.preventDefault(); e.stopPropagation();
   step(b.dataset.pad);
   clearTimeout(hold);clearInterval(repeat);
   hold=setTimeout(()=>{repeat=setInterval(()=>step(b.dataset.pad),80);},360);
  };
  const stop=()=>{ clearTimeout(hold);clearInterval(repeat);hold=repeat=null; };
  b.addEventListener("pointerdown",go);
  ["pointerup","pointerleave","pointercancel","lostpointercapture"].forEach(ev=>b.addEventListener(ev,stop));
 });
})();

applyLang(); updateHUD(); renderFilters(); renderLegend();

/* ============================================================
   NATIVE ZOOM GUARD — 阻止宿主环境把双指变成整页缩放
   ============================================================ */
function blockNativeZoom(e){
 if(e.type==="wheel"){
  if(e.ctrlKey||e.metaKey)e.preventDefault();
  return;
 }
 if(e.type==="touchstart"||e.type==="touchmove"||e.type==="touchend"){
  /* canvas 是纯交互区：连第一根手指也拦，杜绝双击放大与原生手势接管 */
  if(e.target===cv||e.target.closest?.("canvas")){ e.preventDefault(); return; }
  if(e.touches&&e.touches.length>=2)e.preventDefault();
 }
}
["touchstart","touchmove","touchend"].forEach(t=>window.addEventListener(t,blockNativeZoom,{passive:false,capture:true}));
window.addEventListener("wheel",blockNativeZoom,{passive:false,capture:true});
["gesturestart","gesturechange","gestureend"].forEach(t=>window.addEventListener(t,e=>e.preventDefault(),{passive:false,capture:true}));
/* 宿主预览面板若仍强制整页缩放：先自动复位，仍异常则显示一键复位。
   点亮进度存在 localStorage，重载不丢；sessionStorage 标记防止无限重载。 */
(function(){
 const KEY="cosmos_auto_reset";
 let autoAllowed=true;
 try{ autoAllowed=!sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); }catch(e){}
 const btn=document.createElement("button");
 btn.id="zoomReset"; btn.textContent="↺";
 btn.title="整页被放大 · 点击复位"; btn.setAttribute("aria-label","整页被放大，点击复位视图");
 /* 复位按钮放在【左侧中部】：底部居中会被 HUD（进度条 / 提示语 / 按钮行）盖住，
    整页放大时又被一起放大 —— 用户根本找不到，困在放大状态里出不来。
    左侧中部是画布空白区，任何视口下都不会被其它控件压住。 */
 btn.style.cssText="position:fixed;left:14px;top:50%;transform:translateY(-50%);z-index:10000;display:none;"
  +"width:46px;height:46px;padding:0;border-radius:50%;border:1px solid var(--mint);"
  +"background:rgba(10,26,38,.92);color:var(--mint);font-size:22px;font-weight:700;cursor:pointer;"
  +"box-shadow:0 6px 24px rgba(0,0,0,.6);backdrop-filter:blur(8px)";
 /* 三路检测信号（2026-12-15 修：只看 visualViewport.scale 是检测盲区）——
    ① visualViewport.scale ≠ 1        —— 宿主/浏览器做了整页捏合缩放
    ② html/body 的 CSS zoom ≠ 1        —— 宿主用 zoom 放大
    ③ 根元素布局宽度超出视口 15%       —— 宿主用 transform 放大
    原实现只查 ①，而 ②③ 这两种整页放大完全不触发 → 复位按钮不显示 → 用户被困，
    这正是「双指集中某个区域放大 → 变成整个页面放大」反复复发的真正原因。 */
 const _zoomOf=(el)=>{ try{ return parseFloat(getComputedStyle(el).zoom)||1; }catch(e){ return 1; } };
 const _layoutZoomed=()=>{
  try{
   const r=document.documentElement.getBoundingClientRect();
   return r.width>innerWidth*1.15||r.height>innerHeight*1.15;
  }catch(e){ return false; }
 };
 const isAbnormal=()=>{
  const s=window.visualViewport?.scale||1;
  return Math.abs(s-1)>.02 || Math.abs(_zoomOf(document.documentElement)-1)>.02
      || Math.abs(_zoomOf(document.body)-1)>.02 || _layoutZoomed();
 };
 const forceReset=()=>{
  const m=document.querySelector('meta[name="viewport"]');
  if(m)m.setAttribute('content','width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no');
  try{document.documentElement.style.zoom='';document.body.style.zoom='';}catch(e){}
  try{document.documentElement.style.transform='';document.body.style.transform='';}catch(e){}
  try{window.scrollTo(0,0);}catch(e){}
  /* 强制重排，让 zoom 复位立刻生效（否则要等下一次布局才生效） */
  try{ void document.documentElement.offsetHeight; }catch(e){}
 };
 btn.onclick=()=>{
  try{sessionStorage.removeItem(KEY);}catch(e){}
  forceReset();
  /* 复位后仍异常（宿主强制缩放，页面侧无法编程复位）→ 重载一次，
     多数宿主在重载后会以 1:1 重新布局。 */
  setTimeout(()=>{ try{location.reload();}catch(e){} },80);
 };
 document.body.appendChild(btn);
 let bad=0, reloading=false;
 const check=()=>{
  const abnormal=isAbnormal();
  /* 一旦检测到异常就立刻显示复位按钮（原来要等 bad>=6 才 reload，
     按钮却只在异常时显示——等于「知道坏了却不给出口」） */
  btn.style.display=abnormal?"block":"none";
  if(abnormal){
   bad++; forceReset();
   if(bad>=12&&autoAllowed&&!reloading){
    reloading=true;
    try{sessionStorage.setItem(KEY,'1');}catch(e){}
    location.reload();
   }
  }else bad=0;
 };
 window.visualViewport?.addEventListener("resize",check);
 window.visualViewport?.addEventListener("scroll",check);
 window.addEventListener("resize",check);
 setInterval(check,120); check();
})();
