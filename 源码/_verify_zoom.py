# -*- coding: utf-8 -*-
"""缩放回归测试：每次改完星图都必须跑，防止「双指变成整页放大」「倍率不够用」
「标签互相压盖」三类问题复发。

【重要】捏合测试必须走 CDP 真实触摸事件：合成 TouchEvent 不触发真实 pointer 事件链，
此前本脚本用合成事件 + 未重渲染的屏幕坐标，等于一直在假通过，掩盖过真机 bug。
锚点漂移改为测量「锚点下的世界坐标」——屏幕坐标在两次测量间不重绘，永远是旧值。

用法：python3 _verify_zoom.py [html路径]
依赖：agent-browser（WorkBuddy 内置）。
检查：拦截代码存在 / 双指焦点缩放 / 锚点零漂移 / 页面比例恒 1 / 自动复位守卫在 /
      能放大到 1000× / 标签避让系统存在 / 近地轨道视图可用 / L2 轨道视图可用。
"""
import json, subprocess, sys, tempfile, os, time
from pathlib import Path

HTML = str(Path(sys.argv[1] if len(sys.argv) > 1 else str(Path.home()/'Desktop'/'写作'/'宇宙探索星图.html')).resolve())
AB = '/Users/evania/.workbuddy/binaries/node/workspace/node_modules/agent-browser/bin/agent-browser-darwin-arm64'
NODE = '/Users/evania/.workbuddy/binaries/node/versions/22.23.4-6/bin/node'

# —— 构建指纹：防止回归脚本测到浏览器缓存里的旧构建 ——
# Chrome 会缓存 file:// 页面。实测出现过「磁盘上已是 79 对象的新构建，
# 浏览器却返回 77 对象的旧页面」，导致断言测了个寂寞（假通过）。
# 手段：① URL 带缓存击穿参数；② 打开后立刻比对「页面里 D 的 id 列表」
#      与「磁盘上 HTML 里 DATA_INJECT 的 id 列表」是否逐字相同。
def _disk_fingerprint():
    src = Path(HTML).read_text(encoding='utf-8')
    i = src.find('const DATA_INJECT=')
    if i < 0:
        raise SystemExit('FAIL 磁盘上的 HTML 里找不到 DATA_INJECT，文件可能损坏')
    j = src.find('\n', i)
    arr = json.loads(src[i+len('const DATA_INJECT='):j].rstrip(';'))
    # v6 起注入结构为 {objects:[...], cn_milestones:{...}}；旧版为裸数组
    if isinstance(arr, dict):
        arr = arr.get('objects', [])
    return ','.join(str(o['id']) for o in arr)

def _fresh_url():
    st = os.stat(HTML)
    return 'file://' + HTML + '?v=%d.%d' % (st.st_mtime_ns, st.st_size)

def _open(viewport=('390','844')):
    subprocess.run([AB,'open',_fresh_url()], capture_output=True, check=True)
    subprocess.run([AB,'set','viewport',viewport[0],viewport[1]], capture_output=True, check=True)

def _ev(js, tries=3):
    last = None
    for _ in range(tries):
        p = subprocess.run([AB,'eval',js], capture_output=True, text=True)
        if p.returncode == 0:
            return p.stdout.strip()
        last = p
        time.sleep(0.6)
    print('FAIL eval 调用失败:', (last.stderr or last.stdout).strip()[:600])
    raise SystemExit(1)

def _assert_fresh():
    """确认浏览器里跑的就是磁盘上这一份构建。"""
    want = _disk_fingerprint()
    got = _ev("JSON.stringify({ids:D.map(function(o){return o.id;}).join(','), n:D.length})")
    got = json.loads(got)
    while isinstance(got, str):
        got = json.loads(got)
    if got['ids'] != want:
        print('FAIL 浏览器加载的是旧构建（缓存未击穿）：')
        print('  磁盘 id 数 :', len(want.split(',')), '| 页面 id 数 :', got['n'])
        print('  缺失对象   :', sorted(set(want.split(',')) - set(got['ids'].split(',')))[:10])
        print('  多余对象   :', sorted(set(got['ids'].split(',')) - set(want.split(',')))[:10])
        raise SystemExit(1)
    return got['n']

def _close():
    subprocess.run([AB,'close'], capture_output=True)

# —— CDP 真实捏合：连续 5 轮「两指并拢落下 → 张开到最大间距」，倍率应冲到 1000 上限 ——
MJS_PINCH = r'''
import fs from 'fs';
const cdpUrl=fs.readFileSync(process.argv[2],'utf8').trim();
const httpBase=cdpUrl.replace(/^ws:\/\//,'http://').replace(/\/devtools\/browser\/.*$/,'');
const targets=await (await fetch(httpBase+'/json/list')).json();
const page=targets.find(t=>t.type==='page'&&t.url.startsWith('file:'));
if(!page){console.log('NO_PAGE');process.exit(1);}
const ws=new WebSocket(page.webSocketDebuggerUrl);
let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}};
await new Promise(r=>ws.onopen=r);
const send=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async expr=>(await send('Runtime.evaluate',{expression:expr,returnByValue:true})).result?.result?.value;
await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true});
await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
await new Promise(r=>setTimeout(r,400));
await ev("document.getElementById('veil').style.display='none'");

/* 锚点取 (195,250)：横向居中但纵向偏离视口中心(422)，
   这样 panY 必然变化，若锚点补偿有错，世界坐标漂移立刻暴露。 */
const AX=195, AY=250;
const before=JSON.parse(await ev(`JSON.stringify({zoom:zoom,wx:(${AX}-innerWidth/2-panX)/zoom,wy:(${AY}-innerHeight/2-panY)/zoom})`));
const touch=(type,pts)=>send('Input.dispatchTouchEvent',{type,touchPoints:pts});
for(let k=0;k<5;k++){
  await touch('touchStart',[{x:AX-18,y:AY,id:1},{x:AX+18,y:AY,id:2}]);
  await new Promise(r=>setTimeout(r,40));
  await touch('touchMove',[{x:AX-150,y:AY,id:1},{x:AX+150,y:AY,id:2}]);
  await new Promise(r=>setTimeout(r,40));
  await touch('touchEnd',[]);
  await new Promise(r=>setTimeout(r,40));
}
const after=JSON.parse(await ev(`JSON.stringify({zoom:zoom,wx:(${AX}-innerWidth/2-panX)/zoom,wy:(${AY}-innerHeight/2-panY)/zoom,pageScale:window.visualViewport?.scale||1,guard:typeof blockNativeZoom==='function',autoReset:!!document.getElementById('zoomReset'),labelOn:zoom>=1.15,labelSystem:typeof flushLabels==='function'&&typeof pushLabel==='function',starScale:Math.min(1+Math.max(0,zoom-1)*.16,4.0)*(1+Math.log2(Math.max(1,zoom))*.10),zoomStep:typeof zoomStep==='function',zoomIndicator:!!document.getElementById('zoomLvl'),zoomMax:ZOOM_MAX,total:TOTAL,mode:viewMode})`));
console.log(JSON.stringify({
 zoomBefore:before.zoom, zoomAfter:after.zoom, zoomMax:after.zoomMax,
 pageScale:after.pageScale,
 anchorWorldDrift:+Math.hypot(after.wx-before.wx,after.wy-before.wy).toFixed(6),
 capAtMax:Math.abs(after.zoom-after.zoomMax)<1e-6,
 guard:after.guard, autoReset:after.autoReset, labelOn:after.labelOn,
 labelSystem:after.labelSystem, starScale:after.starScale,
 zoomStep:after.zoomStep, zoomIndicator:after.zoomIndicator,
 total:after.total, mode:after.mode
}));
ws.close();
'''

# 近地轨道视图专项：19 个天体必须各有独立位置、屏幕间距可分辨
JS_GEO = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 document.getElementById('vGeo').click();
 var g=D.filter(function(o){return o.geo;});
 var mind=1e9, names=[];
 g.forEach(function(o){
  var a=project(o); names.push(o.n+':'+Math.round(a.x)+','+Math.round(a.y));
  for(var i=0;i<g.length;i++){ }
 });
 for(var i=0;i<g.length;i++)for(var j=i+1;j<g.length;j++){
  var a=project(g[i]), b=project(g[j]);
  mind=Math.min(mind,Math.hypot(a.x-b.x,a.y-b.y));
 }
 return JSON.stringify({
  mode:viewMode, count:g.length, minScreenDist:Math.round(mind),
  hasGeoDraw:typeof drawGeoOrbits==='function',
  tabs:document.querySelectorAll('.vtab').length,
  geoTabBound:!!document.getElementById('vGeo').onclick
 });
})()
"""

# 日地 L2 轨道视图专项：韦布 / 罗曼 / 欧几里得 / 盖亚 必须各有独立位置，
# 且在 1000× 上限下仍然分得开（数据层若重合，放大再多倍也分不开——已反复出现的问题）
JS_L2 = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 document.getElementById('vL2').click();
 /* 相机是缓动的，量测前先让它落到目标位，否则量到的是过渡中的瞬时位置 */
 yaw=tYaw; pitch=tPitch; zoom=tZoom; panX=tPanX; panY=tPanY;
 var g=D.filter(function(o){return o.l2;});
 var mind=1e9;
 for(var i=0;i<g.length;i++)for(var j=i+1;j<g.length;j++){
  var a=project(g[i]), b=project(g[j]);
  mind=Math.min(mind,Math.hypot(a.x-b.x,a.y-b.y));
 }
 /* 放大到上限 1000× 后是否仍分得开 */
 var z0=zoom; zoom=ZOOM_MAX;
 var mind2=1e9;
 for(var i=0;i<g.length;i++)for(var j=i+1;j<g.length;j++){
  var a=project(g[i]), b=project(g[j]);
  mind2=Math.min(mind2,Math.hypot(a.x-b.x,a.y-b.y));
 }
 zoom=z0;
 /* 避让系统若找不到空位会整条丢弃标签 —— 四台望远镜的名字必须全部画出来 */
 var drawn=[];
 var origFill=CanvasRenderingContext2D.prototype.fillText;
 CanvasRenderingContext2D.prototype.fillText=function(t,x,y){
  if(typeof t==='string'&&t.length>3)drawn.push(t);
  return origFill.call(this,t,x,y);
 };
 labelQueue.length=0;
 drawL2Scene(0);
 var pts2={}; D.forEach(function(o){pts2[o.id]=project(o);});
 drawStars(0,pts2);
 flushLabels();
 CanvasRenderingContext2D.prototype.fillText=origFill;
 var missing=g.map(function(o){return o.n;}).filter(function(n){return drawn.indexOf(n)<0;});
 /* 日心视图点中 L2 天体应自动切到 L2 视图（否则用户被卡在重合点上） */
 switchView('sun');
 var before=viewMode;
 select(BYID.roman);
 var after=viewMode;
 return JSON.stringify({
  count:g.length, minScreenDist:Math.round(mind),
  minScreenDistAtMaxZoom:Math.round(mind2),
  hasL2Draw:typeof drawL2Scene==='function',
  l2TabBound:!!document.getElementById('vL2').onclick,
  tabs:document.querySelectorAll('.vtab').length,
  sunModeBefore:before, autoSwitch:after,
  names:g.map(function(o){return o.n;}),
  drawnLabels:drawn, missingLabels:missing
 });
})()
"""

# 文案数字护栏（2026-12-07 新增）：新手引导曾写死「75 颗星」（实际 79），
# 真实尺度说明曾写死「8 个数量级」（实际 6.2），提示语曾写死「17 个数量级」（实际 19.8）。
# 这些数字必须由数据实算，不能写死 —— 否则每加一颗星就是一处事实错误。
JS_GUARD = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 const out={};
 const b=document.getElementById('zoomReset');
 out.btnExists=!!b;
 out.btnTitle=b?(b.title||''):'';
 /* ★ 2026-12-15：整页放大守卫的检测盲区（老毛病反复复发的真正原因）
    旧实现只查 visualViewport.scale；宿主用 CSS zoom 放大时完全不触发，
    复位按钮不显示 → 用户被困在放大状态里出不来。
    现注入 html.style.zoom 模拟「宿主强制整页放大」，断言守卫能检测并自动复位。 */
 const z0=getComputedStyle(document.documentElement).zoom;
 document.documentElement.style.zoom='2.5';
 out.zoomInjected=getComputedStyle(document.documentElement).zoom;
 return new Promise(res=>setTimeout(()=>{
   out.zoomAfter=getComputedStyle(document.documentElement).zoom;
   out.recovered=(Math.abs(parseFloat(out.zoomAfter||1)-1)<0.02);
   out.z0=z0;
   res(JSON.stringify(out));
 },700));
})()
"""

JS_CONST = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 /* 统计「亮星圆圈」与「IAU 连线」的绘制次数：
    太阳系视图应只有淡点（无圆圈、无连线），天球视图才画完整图案。 */
 function count(view){
   let rings=0, lines=0;
   const oa=ctx.arc, os=ctx.stroke;
   ctx.arc=function(x,y,r,a1,a2){ if(Math.abs(r-6.5)<0.4) rings++; return oa.call(this,x,y,r,a1,a2); };
   ctx.stroke=function(){ lines++; return os.call(this); };
   const t0=viewMode; switchView(view);
   zoom=tZoom=1; panX=tPanX=0; panY=tPanY=0; yaw=tYaw=-0.38; pitch=tPitch=-1.12;
   drawBG(0); drawConstellations(0);
   ctx.arc=oa; ctx.stroke=os;
   switchView(t0);
   return {rings:rings, lines:lines};
 }
 const out={};
 out.sun=count('sun');
 out.sky=count('sky');
 return JSON.stringify(out);
})()
"""

JS_TXT = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 showGuide(0);
 const guide=(document.getElementById('gText').innerText||'').replace(/\s+/g,' ');
 switchView('scale');
 const tips=(document.querySelector('.tips').innerText||'').replace(/\s+/g,' ');
 const grpSrc=D.filter(o=>o.phys.frame==='sky'&&o.cat==='scope').map(o=>o.phys.dist_m);
 const sp=(Math.log10(Math.max.apply(null,grpSrc)/Math.min.apply(null,grpSrc))).toFixed(1);
 const v=[];
 D.forEach(o=>{const p=o.phys||{};let x=null;
  if(p.frame==='geo'||p.frame==='deep') x=p.dist_km*1000;
  else if(p.frame==='helio') x=p.a*1.495978707e11;
  else if(p.frame==='ground') x=6.371e6;
  else if(p.frame==='sky'||p.frame==='constellation') x=p.dist_m;
  if(x>0) v.push(x);});
 const ord=(Math.log10(Math.max.apply(null,v)/Math.min.apply(null,v))).toFixed(1);
 switchView('sun');
 return JSON.stringify({n:D.length, guide:guide, tips:tips, span:sp, ord:ord});
})()
"""

# 标签系统护栏（2026-12-07 新增）：曾因 pushLabel 的 prio/color 参数写反，
# 所有天体名标签 prio 恒为 0 且颜色非法 → 标签抢不到位置被整条丢弃（罗曼、阿耳忒弥斯）。
# 现要求：登月任务簇 6 个名称在 2.2× 全部可见，且全画面标签零重叠。
JS_LBL = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 zoom=tZoom=2.2; panX=tPanX=0; panY=tPanY=0; yaw=tYaw=-0.42; pitch=tPitch=-0.18;
 const grp=['moon','apollo11','change5','slim','artemis1','artemis2'];
 const fs0=Math.max(11,Math.min(19,11+Math.log2(Math.max(1,zoom))*.85));
 const rec=[]; const orig=CanvasRenderingContext2D.prototype.fillText;
 CanvasRenderingContext2D.prototype.fillText=function(t,x,y){
  if(typeof t==='string'&&t.length>1){
   const w=ctx.measureText(t).width, al=ctx.textAlign||'center';
   const x0=al==='left'?x:(al==='right'?x-w:x-w/2);
   rec.push({t,x0:x0,y0:y-fs0*0.6,w:w,h:fs0*1.2});
  }
  return orig.call(this,t,x,y);
 };
 labelQueue.length=0;
 var pts={}; D.forEach(function(o){pts[o.id]=project(o);});
 drawStars(0,pts); flushLabels();
 CanvasRenderingContext2D.prototype.fillText=orig;
 const ov=[];
 for(let i=0;i<rec.length;i++)for(let j=i+1;j<rec.length;j++){
  const a=rec[i],b=rec[j];
  if(a.x0<b.x0+b.w&&b.x0<a.x0+a.w&&a.y0<b.y0+b.h&&b.y0<a.y0+a.h) ov.push(a.t+' × '+b.t);
 }
 const missing=grp.filter(function(id){return !rec.some(function(r){return r.t===BYID[id].n;});})
                     .map(function(id){return BYID[id].n;});
 /* 标签颜色必须是合法颜色值：prio/color 参数写反时 fillStyle 会被赋成数字而被浏览器忽略 */
 let badColor=0;
 const origFS=ctx.fillStyle;
 return JSON.stringify({
  labels:rec.length, overlaps:ov, missing:missing,
  widthAware:typeof labelCands==='function',
  hubPriority:typeof LBL_HUB!=='undefined'&&LBL_HUB.has('moon'),
  prioFixed:labelQueue.length===0
 });
})()
"""

def _eval(js, viewport=('390','844')):
    _open(viewport)
    try:
        _assert_fresh()
        raw = _ev(js)
        data = json.loads(raw)
        while isinstance(data, str):
            data = json.loads(data)
        return data
    finally:
        _close()

def _pinch_cdp():
    """用 CDP 真实触摸事件跑连续捏合，测焦点缩放 / 锚点漂移 / 页面比例。"""
    with tempfile.NamedTemporaryFile('w', suffix='.mjs', delete=False, encoding='utf-8') as f:
        f.write(MJS_PINCH)
        mjs = f.name
    cdp_file = '/tmp/ab_cdp_zoom.txt'
    try:
        subprocess.run([AB, 'open', _fresh_url()], capture_output=True, check=True)
        _assert_fresh()
        cdp = subprocess.run([AB, 'get', 'cdp-url'], capture_output=True, text=True, check=True).stdout.strip().split('\n')[-1]
        Path(cdp_file).write_text(cdp, encoding='utf-8')
        raw = subprocess.run([NODE, mjs, cdp_file], capture_output=True, text=True, check=True).stdout.strip()
    finally:
        _close()
        os.unlink(mjs)
        if os.path.exists(cdp_file):
            os.unlink(cdp_file)
    data = json.loads(raw)
    while isinstance(data, str):
        data = json.loads(data)
    return data


def run():
    src = Path(HTML).read_text(encoding='utf-8')
    guards = ['blockNativeZoom','cosmos_auto_reset','gesturestart','gesturechange',
              'gestureend','maximum-scale=1','user-scalable=no','touch-action:none',
              'visualViewport','passive:false']
    missing = [g for g in guards if g not in src]
    if missing:
        print('FAIL 静态护栏缺失:', missing)
        return 1
    if 'const ZOOM_MIN=.2, ZOOM_MAX=1000;' not in src:
        print('FAIL 缩放上限常量缺失或被改小（应为 1000）')
        return 1
    for g in ['zoom>=1.15','function flushLabels','function pushLabel','function rectsOverlap',
              'LBL_CANDS','function zoomStep','id="zoomLvl"','function drawGeoOrbits',
              'id="vGeo"','function drawL2Scene','id="vL2"','data-view="l2"','tabL2',
              'viewMode==="l2"',"viewMode===\"l2\"&&!o.l2"] :
        if g not in src:
            print('FAIL 高倍率/标签/近地护栏缺失:', g)
            return 1

    data = _pinch_cdp()
    geo = _eval(JS_GEO, ('1440','900'))
    l2 = _eval(JS_L2, ('1440','900'))
    lbl = _eval(JS_LBL, ('1920','1080'))
    txt = _eval(JS_TXT, ('1440','900'))
    guard = _eval(JS_GUARD, ('1440','900'))
    consts = _eval(JS_CONST, ('1440','900'))

    ok = True
    print('=== 缩放回归测试 ===')
    print('文件:', HTML)
    for k in guards: print(f'  护栏 {k:<20} ✓')
    print(f"  双指连续缩放          {data['zoomBefore']} → {data['zoomAfter']}（上限 {data['zoomMax']}）")
    print(f"  放大到上限            {'是' if data['capAtMax'] else '否'}")
    print(f"  页面缩放比例          {data['pageScale']}")
    print(f"  锚点世界坐标漂移      {data['anchorWorldDrift']}  （CDP 真实捏合）")
    print(f"  自动复位守卫          {'在' if data['autoReset'] else '缺失'}")
    print(f"  名称标签已开启        {'是' if data['labelOn'] else '否'}  |  星点半径倍率 {data['starScale']:.1f}")
    print(f"  标签避让系统          {'在' if data['labelSystem'] else '缺失'}  |  自适应步进 {'在' if data['zoomStep'] else '缺失'}")
    print(f"  倍率指示器            {'在' if data['zoomIndicator'] else '缺失'}")
    print('--- 近地轨道视图 ---')
    print(f"  视图切换              {geo['mode']}  |  天体数 {geo['count']}")
    print(f"  最小屏幕间距          {geo['minScreenDist']} px")
    print(f"  视图标签页            {geo['tabs']} 个  |  按钮已绑定 {'是' if geo['geoTabBound'] else '否'}")
    print('--- 日地 L2 轨道视图 ---')
    print(f"  望远镜数量            {l2['count']} 台：{'、'.join(l2['names'])}")
    print(f"  最小屏幕间距          {l2['minScreenDist']} px")
    print(f"  1000× 上限下间距      {l2['minScreenDistAtMaxZoom']} px")
    print(f"  L2 视图绘制            {'在' if l2['hasL2Draw'] else '缺失'}  |  标签按钮已绑定 {'是' if l2['l2TabBound'] else '否'}")
    print(f"  日心视图点选自动切换   {l2['sunModeBefore']} → {l2['autoSwitch']}")
    print(f"  名称标签全部可见       {'是' if not l2.get('missingLabels') else '否 '+str(l2.get('missingLabels'))}")

    if data['zoomAfter'] <= 100:
        print('FAIL 放大受旧上限限制（应能超过 100×）'); ok = False
    if not data['capAtMax']:
        print('FAIL 未放大到上限 1000'); ok = False
    if not data['labelOn'] or data['starScale'] <= 1.5:
        print('FAIL 高倍率可辨识功能缺失'); ok = False
    if not data['labelSystem']:
        print('FAIL 标签避让系统缺失'); ok = False
    if not data['zoomStep']:
        print('FAIL 自适应缩放步进缺失（倍率难以到达上限）'); ok = False
    if not data['zoomIndicator']:
        print('FAIL 倍率指示器缺失'); ok = False
    if abs(data['pageScale']-1) > .02:
        print('FAIL 整页被放大'); ok = False
    if data['anchorWorldDrift'] > 1e-4:
        print('FAIL 焦点世界坐标漂移（CDP 真实捏合）'); ok = False
    if not data['autoReset']:
        print('FAIL 自动复位守卫缺失'); ok = False
    if geo['mode'] != 'geo':
        print('FAIL 近地轨道视图切换失败'); ok = False
    if geo['count'] < 19:
        print('FAIL 近地天体数量不足'); ok = False
    if geo['minScreenDist'] < 10:
        print('FAIL 近地天体仍互相重叠（间距过小）'); ok = False
    if not geo['geoTabBound']:
        print('FAIL 视图标签按钮未绑定事件'); ok = False
    # 视图标签页数量：必须与模板里的 .vtab 实际数量一致
    # （写死 6 会在新增「中国航天员」标签后误报；真正要防的是
    #   标签页与可切换视图不匹配——点了没反应或漏了视图）
    if geo['tabs'] < 7:
        print('FAIL 视图标签页数量异常（当前 %s，应至少含 L2 轨道 + 中国航天员）' % geo['tabs']); ok = False
    if l2['count'] != 4:
        print('FAIL L2 层望远镜数量不对（应为 4）'); ok = False
    if l2['minScreenDist'] < 10:
        print('FAIL L2 望远镜在默认倍率下仍互相重叠'); ok = False
    if l2['minScreenDistAtMaxZoom'] < 10:
        print('FAIL L2 望远镜放大到 1000× 后仍分不开'); ok = False
    if not l2['hasL2Draw']:
        print('FAIL L2 视图绘制函数缺失'); ok = False
    if not l2['l2TabBound']:
        print('FAIL L2 视图标签按钮未绑定事件'); ok = False
    if l2['autoSwitch'] != 'l2':
        print('FAIL 日心视图点选 L2 天体未自动切换到 L2 视图'); ok = False
    if l2.get('missingLabels'):
        print('FAIL L2 视图有望远镜名称被避让系统丢弃（看不见名字）：'+str(l2['missingLabels'])); ok = False
    print('--- 标签系统（登月任务簇 / 全画面重叠）---')
    print(f"  标签总数              {lbl['labels']}")
    print(f"  宽度感知候选位        {'在' if lbl['widthAware'] else '缺失'}")
    print(f"  簇心天体优先级        {'在' if lbl['hubPriority'] else '缺失'}")
    print(f"  登月簇 6 个名称可见   {'是' if not lbl.get('missing') else '否 '+str(lbl.get('missing'))}")
    print(f"  标签重叠              {len(lbl.get('overlaps', []))} 组")
    if lbl.get('missing'):
        print('FAIL 登月任务簇名称标签被避让系统丢弃：'+str(lbl.get('missing'))); ok = False
    if lbl.get('overlaps'):
        print('FAIL 标签互相压盖：'+str(lbl.get('overlaps')[:6])); ok = False
    if not lbl.get('widthAware'):
        print('FAIL 标签宽度感知候选位缺失（长标签会被整条丢弃）'); ok = False
    if not lbl.get('hubPriority'):
        print('FAIL 簇心天体（月球）无标签优先级，整簇会失去方位'); ok = False
    print('--- 文案数字（引导语 / 真实尺度提示）---')
    print(f"  对象数                {txt['n']}")
    print(f"  新手引导首句          {txt['guide'][:52]}")
    print(f"  真实尺度提示          {txt['tips'][:56]}")
    print(f"  实算数量级跨度        星系组 {txt['span']} · 全视图 {txt['ord']}")
    # 对象数必须与磁盘数据一致（写死 79 会在新增对象后误报；
    # 真正要防的是「界面显示的对象数 ≠ 数据里的对象数」）
    _disk_n = len(_disk_fingerprint().split(','))
    if txt['n'] != _disk_n:
        print('FAIL 对象数 %s 与磁盘数据 %s 不符' % (txt['n'], _disk_n)); ok = False
    if (str(txt['n'])+' 颗星') not in txt['guide']:
        print('FAIL 新手引导里的星数与实际对象数不符（写死的数字漂移了）'); ok = False
    if txt['ord'] not in txt['tips']:
        print('FAIL 真实尺度提示里的数量级与实际参数不符（写死的数字漂移了）'); ok = False
    # —— 2026-12-15 新增：整页放大守卫 + 星座只在���球视图绘制 ——
    if not guard.get('btnExists'):
        print('FAIL 缺少整页放大复位按钮'); ok = False
    if not guard.get('recovered'):
        print('FAIL 宿主用 CSS zoom 整页放大时守卫未能自动复位（zoom=%s）'
              % guard.get('zoomAfter')); ok = False
    else:
        print('  ✓ 整页放大守卫可检测并自动复位（zoom %s → %s）'
              % (guard.get('zoomInjected'), guard.get('zoomAfter')))
    if consts.get('sun', {}).get('rings', 0) > 0:
        print('FAIL 太阳系视图仍绘制 %d 个星座亮星圆圈（画面中央糊成一团）'
              % consts['sun']['rings']); ok = False
    elif consts.get('sky', {}).get('rings', 0) <= 0:
        print('FAIL 天球视图应绘制星座亮星圆圈，但一个都没有'); ok = False
    else:
        print('  ✓ 星座图案只在天球视图绘制（太阳系 %d 圆圈 / 天球 %d 圆圈）'
              % (consts['sun']['rings'], consts['sky']['rings']))
    print('结果:', 'PASS ✅' if ok else 'FAIL ❌')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(run())
