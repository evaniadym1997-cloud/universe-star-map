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
              'id="vGeo"']:
        if g not in src:
            print('FAIL 高倍率/标签/近地护栏缺失:', g)
            return 1

    data = _eval(JS)
    geo = _eval(JS_GEO, ('1440','900'))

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
    print('结果:', 'PASS ✅' if ok else 'FAIL ❌')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(run())
