# -*- coding: utf-8 -*-
"""缩放回归测试：每次改完星图都必须跑，防止「双指变成整页放大」「倍率不够用」
「标签互相压盖」三类问题复发。

用法：python3 _verify_zoom.py [html路径]
依赖：agent-browser（WorkBuddy 内置）。
检查：拦截代码存在 / 双指焦点缩放 / 锚点零漂移 / 页面比例恒 1 / 自动复位守卫在 /
      能放大到 1000× / 标签避让系统存在 / 近地轨道视图可用。
"""
import json, subprocess, sys
from pathlib import Path

HTML = str(Path(sys.argv[1] if len(sys.argv) > 1 else str(Path.home()/'Desktop'/'写作'/'宇宙探索星图.html')).resolve())
AB = '/Users/evania/.workbuddy/binaries/node/workspace/node_modules/agent-browser/bin/agent-browser-darwin-arm64'

JS = r"""
(()=>{
 document.getElementById('veil').style.display='none';
 var c=document.querySelector('canvas');
 var T=(id,x,y)=>new Touch({identifier:id,target:c,clientX:x,clientY:y,pageX:x,pageY:y});
 var F=(t,pts)=>{var a=pts.map(function(p,i){return T(i+1,p[0],p[1])});
  c.dispatchEvent(new TouchEvent(t,{touches:a,targetTouches:a,changedTouches:a,bubbles:true,cancelable:true}))};
 var ax=195, ay=422;                       // 锚点固定在画布中心附近
 var wx0=(ax-innerWidth/2-panX)/zoom;      // 锚点的世界坐标（严格锚定判据）
 var wy0=(ay-innerHeight/2-panY)/zoom;
 var z0=zoom, target=BYID.earth, before=[target._sx,target._sy];
 // 连续捏合 12 次，每次距离翻倍：1→2→4→…→1024(封顶 1000)
 var d=80;
 for(var i=0;i<12;i++){
  F('touchstart',[[ax-d/2,ay],[ax+d/2,ay]]);
  F('touchmove',[[ax-d,ay],[ax+d,ay]]);
  F('touchend',[]);
  d*=2;
 }
 var wx1=(ax-innerWidth/2-panX)/zoom, wy1=(ay-innerHeight/2-panY)/zoom;
 return JSON.stringify({
  zoomBefore:z0, zoomAfter:zoom,
  zoomMax:ZOOM_MAX,
  pageScale:window.visualViewport?.scale||1,
  anchorDrift:Math.round(Math.hypot(target._sx-before[0],target._sy-before[1])),
  anchorWorldDrift:+Math.hypot(wx1-wx0,wy1-wy0).toFixed(6),
  capAtMax:Math.abs(zoom-ZOOM_MAX)<1e-6,
  guard:typeof blockNativeZoom==='function',
  autoReset:!!document.getElementById('zoomReset'),
  labelOn:zoom>=1.15,
  labelSystem:typeof flushLabels==='function'&&typeof pushLabel==='function',
  starScale:Math.min(1+Math.max(0,zoom-1)*.16,4.0)*(1+Math.log2(Math.max(1,zoom))*.10),
  zoomStep:typeof zoomStep==='function',
  zoomIndicator:!!document.getElementById('zoomLvl'),
  total:TOTAL, mode:viewMode
 });
})()
"""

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

def _eval(js, viewport=('390','844')):
    subprocess.run([AB,'open','file://'+HTML], capture_output=True, check=True)
    try:
        subprocess.run([AB,'set','viewport',viewport[0],viewport[1]], capture_output=True, check=True)
        raw = subprocess.run([AB,'eval',js], capture_output=True, text=True, check=True).stdout.strip()
        data = json.loads(raw)
        while isinstance(data, str):
            data = json.loads(data)
        return data
    finally:
        subprocess.run([AB,'close'], capture_output=True)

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

    data = _eval(JS)
    geo = _eval(JS_GEO, ('1440','900'))
    l2 = _eval(JS_L2, ('1440','900'))

    ok = True
    print('=== 缩放回归测试 ===')
    print('文件:', HTML)
    for k in guards: print(f'  护栏 {k:<20} ✓')
    print(f"  双指连续缩放          {data['zoomBefore']} → {data['zoomAfter']}（上限 {data['zoomMax']}）")
    print(f"  放大到上限            {'是' if data['capAtMax'] else '否'}")
    print(f"  页面缩放比例          {data['pageScale']}")
    print(f"  锚点屏幕漂移          {data['anchorDrift']} px")
    print(f"  锚点世界坐标漂移      {data['anchorWorldDrift']}")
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
    if data['anchorDrift'] > 2:
        print('FAIL 焦点屏幕漂移'); ok = False
    if data['anchorWorldDrift'] > 1e-4:
        print('FAIL 焦点世界坐标漂移'); ok = False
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
    if geo['tabs'] != 6:
        print('FAIL 视图标签页数量异常（应为 6，含 L2 轨道）'); ok = False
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
    print('结果:', 'PASS ✅' if ok else 'FAIL ❌')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(run())
