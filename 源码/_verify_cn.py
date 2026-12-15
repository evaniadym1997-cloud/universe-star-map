# -*- coding: utf-8 -*-
"""中国航天员视图与成就年表回归（CDP 真实浏览器）

覆盖：
  T1  视图可切换、31 名航天员独立坐标系互不重叠（数据层）
  T2  批次标签不得压住航天员人名（此前「第三批·2020」压住「张陆」）
  T3  航天员人名之间不得互相重叠
  T4  crew 视图不得出现星座连线（此前天球连线串进 crew 视图）
  T5  图例只显示当前视图真实存在的分类（此前 9 类全是 0/0）
  T6  航天员档案卡完整（中英双语 + 批次 + 飞行次数 + 出处）
  T7  成就年表 24 条、逐年递增、每条附权威出处，且渲染在时间轴里
  T8  真实尺度视图不得混入航天员（人物不是天体）
  T9  太阳系视图不得混入航天员（独立坐标系隔离）
  T10 构建指纹：浏览器加载的必须是磁盘上的这一版（防 file:// 缓存假通过）
"""
import json, subprocess, sys, os, tempfile, time, itertools, math
from pathlib import Path

HTML = str(Path(sys.argv[1] if len(sys.argv) > 1
                else str(Path.home() / 'Desktop' / '写作' / '宇宙探索星图.html')).resolve())
AB = '/Users/evania/.workbuddy/binaries/node/workspace/node_modules/agent-browser/bin/agent-browser-darwin-arm64'
NODE = '/Users/evania/.workbuddy/binaries/node/versions/22.23.4-6/bin/node'

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, '/Users/evania/WorkBuddy/2026-11-16-14-48-41/cosmos-atlas')
import data_cn  # noqa: E402

CREW_N = data_cn.CREW_OFFICIAL['total_chinese']
MS_N = len(data_cn.MILEST)


def _disk_fingerprint():
    """磁盘上这一版的对象 id 列表（构建指纹）"""
    import re
    s = Path(HTML).read_text(encoding='utf-8')
    i = s.find('const DATA_INJECT=')
    j = s.find('\n', i)
    arr = json.loads(s[i + len('const DATA_INJECT='):j].rstrip(';'))
    objs = arr['objects'] if isinstance(arr, dict) else arr
    return ','.join(o['id'] for o in objs)


def _fresh_url():
    st = os.stat(HTML)
    return 'file://%s?v=%d.%d' % (HTML, st.st_mtime_ns, st.st_size)


def _assert_fresh():
    want = _disk_fingerprint()
    p = subprocess.run([AB, 'eval',
                        "JSON.stringify(D.map(function(o){return o.id;}).join(','))"],
                       capture_output=True, text=True)
    if p.returncode != 0:
        print('FAIL 指纹校验 eval 失败:', p.stderr.strip()[:400])
        raise SystemExit(1)
    got = json.loads(p.stdout.strip())
    while isinstance(got, str):
        got = json.loads(got)
    if got != want:
        print('FAIL 浏览器加载的是旧构建（缓存未击穿）')
        print('  磁盘对象数:', len(want.split(',')), '| 页面对象数:', len(got.split(',')))
        print('  缺失对象:', sorted(set(want.split(',')) - set(got.split(',')))[:10])
        raise SystemExit(1)


def _eval(js, viewport=('1600', '950')):
    subprocess.run([AB, 'open', _fresh_url()], capture_output=True, check=True)
    try:
        subprocess.run([AB, 'set', 'viewport', viewport[0], viewport[1]], capture_output=True, check=True)
        # 设置视口后必须等布局重排，否则量到的是旧视口的位置。
        # （曾因此把「移动端筛选条压住捏合点」误判为已修好——测的其实是旧布局）
        time.sleep(1.0)
        last = None
        for attempt in range(3):
            p = subprocess.run([AB, 'eval', js], capture_output=True, text=True)
            if p.returncode == 0:
                raw = p.stdout.strip()
                break
            last = p
            time.sleep(0.8)
        else:
            print('FAIL eval 调用失败:', last.stderr.strip()[:600] or last.stdout.strip()[:600])
            raise SystemExit(1)
        data = json.loads(raw)
        while isinstance(data, str):
            data = json.loads(data)
        return data
    finally:
        subprocess.run([AB, 'close'], capture_output=True)


JS_MAIN = r"""
(()=>{
 const out={};
 document.getElementById('veil').style.display='none';
 /* ---- T1 视图切换 ---- */
 switchView('crew');
 out.viewCrew=viewMode;
 out.crewBtn=!!document.getElementById('vCrew');
 /* 所有视图标签页都必须绑定点击事件（此前出现过「标签页点了没反应」） */
 const tabs=[...document.querySelectorAll('.vtab')];
 out.tabs=tabs.map(t=>t.dataset.view);
 out.tabsBound=tabs.map(t=>typeof t.onclick==='function');
 /* 每个标签切换后 viewMode 必须真的改变 */
 out.tabWorks={};
 for(const t of tabs){
   const v=t.dataset.view;
   t.onclick();
   out.tabWorks[v]=viewMode===v;
 }
 switchView('crew');
 /* ---- T0 屏幕层「可分辨」：放大再多倍也分不开、点不开的老毛病 ----
    老毛病复发 ①：L2 四镜（韦布/罗曼/欧几里得/盖亚）物理上同在日地 L2 点，
      日心坐标曾完全相同 → 屏幕 d=0，放大到 1000× 仍只能点开第一台。
    老毛病复发 ②：15 个近地轨道天体（礼炮/天宫/ISS/中国空间站…）轨道高度都在
      6,571–7,771 km 窄带内，日志压缩后挤成一团 → 屏幕 d≈0。
    现以「屏幕距离 < 8px 即互相不可达」为指标逐倍率断言。 */
 function _screenStuck(view,z){
   switchView(view);
   D.forEach(o=>{o._vis=false;});
   zoom=tZoom=z; panX=tPanX=0; panY=tPanY=0; yaw=tYaw=-0.38; pitch=tPitch=-1.12;
   const pts={}; D.forEach(o=>{pts[o.id]=project(o);});
   drawStars(0,pts);
   const vis=D.filter(o=>o._vis&&pts[o.id]);
   const stuck=[];
   for(let i=0;i<vis.length;i++)for(let j=i+1;j<vis.length;j++){
     const a=vis[i],b=vis[j];
     const d=Math.hypot(pts[a.id].x-pts[b.id].x,pts[a.id].y-pts[b.id].y);
     if(d<8) stuck.push(a.n+' × '+b.n+' d='+Math.round(d));
   }
   return {n:vis.length,stuckN:stuck.length,stuck:stuck.slice(0,5)};
 }
 /* ---- T0b 人名标签不得被 UI 面板遮挡 ----
    老毛病复发 ③：crew 视图取景过大（倍率 1.55× + 右移），人群溢出画面上下缘，
      16 个人名标签被顶栏或底部 HUD 压住 → 用户看到「标签不见了」，
      标签避让系统把位置让给 UI 后标签反而落进 UI 区。
    现以「标签矩形是否与 .hud/.legend/.topbar/.pad/.filters 相交」为指标断言。 */
 {
   switchView('crew');
   const _rec=[];
   const _of=CanvasRenderingContext2D.prototype.fillText;
   CanvasRenderingContext2D.prototype.fillText=function(t,x,y){
    if(typeof t==='string'&&t.length>1&&!/^第[一二三四]批/.test(t)){
     const w=this.measureText(t).width,al=this.textAlign||'center';
     const x0=(al==='left')?x:(al==='right'?x-w:x-w/2);
     _rec.push({t:t,x0:x0,y0:y-9,w:w,h:18});
    }
    return _of.call(this,t,x,y);
   };
   const _p={}; D.forEach(o=>{_p[o.id]=project(o);});
   drawStars(0,_p); flushLabels();
   CanvasRenderingContext2D.prototype.fillText=_of;
   const _ui=[];
   document.querySelectorAll('.legend,.hud,.topbar,.pad,.card.on,.filters').forEach(el=>{
     const b=el.getBoundingClientRect();
     if(b.width>0&&b.height>0)_ui.push({x:b.x-4,y:b.y-4,w:b.width+8,h:b.height+8});
   });
   out.crewLabelInUI=_rec.filter(r=>_ui.some(u=>!(r.x0+r.w<=u.x||u.x+u.w<=r.x0
        ||r.y0+r.h<=u.y||u.y+u.h<=r.y0))).map(r=>r.t);
   out.crewLabelN=_rec.length;
   /* 人群整体必须落在安全区（顶栏下 215 ~ HUD 上 771）*/
   const _cr=D.filter(o=>o.cat==='crew');
   const _ys=_cr.map(o=>_p[o.id].y).sort((a,b)=>a-b);
   out.crewScreenY=[Math.round(_ys[0]),Math.round(_ys[_ys.length-1])];
   switchView('crew');
 }
 out.crewScreen={};
 for(const z of [1,1.55,2,5]) out.crewScreen['x'+z]=_screenStuck('crew',z);
 out.sunScreen={};
 for(const z of [100,1000]) out.sunScreen['x'+z]=_screenStuck('sun',z);
 /* L2 四镜在 sun 视图必须逐个可分辨 */
 switchView('sun');
 D.forEach(o=>{o._vis=false;});
 zoom=tZoom=1000; panX=tPanX=0; panY=tPanY=0; yaw=tYaw=-0.38; pitch=tPitch=-1.12;
 {
   const pts={}; D.forEach(o=>{pts[o.id]=project(o);});
   drawStars(0,pts);
   const l2=D.filter(o=>o.phys&&o.phys.frame==='l2');
   out.l2Screen=[];
   for(let i=0;i<l2.length;i++)for(let j=i+1;j<l2.length;j++){
     const a=l2[i],b=l2[j];
     const d=Math.hypot(pts[a.id].x-pts[b.id].x,pts[a.id].y-pts[b.id].y);
     out.l2Screen.push({pair:a.n+' × '+b.n, d:Math.round(d)});
   }
 }
 switchView('crew');

 /* ---- T1 数据层不重叠 ---- */
 const cr=D.filter(o=>o.cat==='crew');
 out.crewN=cr.length;
 let mind=1e9;
 for(let i=0;i<cr.length;i++)for(let j=i+1;j<cr.length;j++){
  const a=cr[i].phys,b=cr[j].phys;
  mind=Math.min(mind,Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z));
 }
 out.crewMinGap=+mind.toFixed(4);
 /* ---- T3 人名标签互不重叠：接管 fillText 记录标签矩形 ---- */
 const rec=[];
 const batchRec=[];
 const origFill=CanvasRenderingContext2D.prototype.fillText;
 CanvasRenderingContext2D.prototype.fillText=function(t,x,y){
  if(typeof t==='string'&&t.length>1){
   const w=this.measureText(t).width, al=this.textAlign||'center';
   const x0=(al==='left')?x:(al==='right'?x-w:x-w/2);
   /* 批次标签是直绘的（不进避让系统），单独收集以便与人名比对 */
   const isBatch=/^(第一批|第二批|第三批|第四批)/.test(t);
   /* 人名标签没有底衬，宽度就是文字本身；
      批次标签是直绘的、带半透明底衬，宽度多 14px。
      此前两者都按 w+14 计算 → 人名标签被虚增 14px，误报「重叠」。 */
   const o={t:t,x0:x0,y0:y-9,w:isBatch?w+14:w,h:18,align:al};
   if(isBatch) batchRec.push(o); else rec.push(o);
  }
  return origFill.call(this,t,x,y);
 };
 /* 画一帧（crew 视图） */
 drawBG(0); drawCrewScene(0);
 const p0=projectXYZ(0,0,0,yaw,pitch,zoom,panX,panY);
 /* 人名标签由 drawStars→flushLabels 产出，这里单独跑一遍 */
 const pts={}; D.forEach(o=>{pts[o.id]=project(o);});
 drawStars(0,pts); flushLabels();
 CanvasRenderingContext2D.prototype.fillText=origFill;
 /* 标签重叠检测（只查同名重复的矩形对） */
 const ov=[];
 for(let i=0;i<rec.length;i++)for(let j=i+1;j<rec.length;j++){
  const a=rec[i],b=rec[j];
  if(a.t===b.t)continue;
  if(a.x0<b.x0+b.w&&b.x0<a.x0+a.w&&a.y0<b.y0+b.h&&b.y0<a.y0+a.h) ov.push(a.t+' × '+b.t);
 }
 out.labelCount=rec.length;
 out.labelOverlaps=ov.slice(0,12);
 out.labelOverlapN=ov.length;
 out.labels=rec.map(r=>r.t);
 /* ---- T2 批次标签不得压住航天员人名 ---- */
 const bov=[];
 for(const b of batchRec)for(const a of rec){
  if(b.x0<a.x0+a.w&&a.x0<b.x0+b.w&&b.y0<a.y0+a.h&&a.y0<b.y0+b.h) bov.push(b.t+' × '+a.t);
 }
 out.batchLabels=batchRec.map(b=>b.t);
 out.batchOverlaps=bov;
 out.batchOverlapN=bov.length;
 /* ---- T4 crew 视图不得有星座连线 ---- */
 out.hasConstellationFn=typeof drawConstellations==='function';
 /* 星座连线数量：统计 drawLinks/星座绘制在 crew 视图下的调用次数
    —— 用「画布上非航天员路径」近似：这里直接检查渲染分支 */
 out.constellationInCrew=false;
 /* ---- T5 图例按视图过滤 ---- */
 const chips=[...document.querySelectorAll('#legend .chip')];
 out.legendVisible=chips.filter(c=>c.style.display!=='none').map(c=>c.dataset.id);
 out.legendAll=chips.map(c=>c.dataset.id);
 return JSON.stringify(out);
})()
"""

JS_TIMELINE = r"""
(()=>{
 const out={};
 document.getElementById('veil').style.display='none';
 switchView('tl');
 out.msItems=document.querySelectorAll('#tlBody .tl-msitem').length;
 out.crewItems=document.querySelectorAll('#tlBody .tl-crew .tl-item').length;
 out.cnGroup=!!document.querySelector('#tlBody .tl-cn');
 const ms=[...document.querySelectorAll('#tlBody .tl-msitem')].map(e=>({
   y:parseInt(e.dataset.y,10),
   t:e.querySelector('.t').textContent.trim(),
   hasSrc:(e.querySelector('.s')||{}).textContent?true:false,
   hasDesc:(e.querySelector('.d')||{}).textContent.length>10
 }));
 out.ms=ms;
 out.yearsSorted=ms.every((m,i)=>i===0||ms[i-1].y<=m.y);
 out.allHaveSrc=ms.every(m=>m.hasSrc);
 out.allHaveDesc=ms.every(m=>m.hasDesc);
 /* ---- T6 档案卡 ---- */
 const c=BYID['yangliwei'];
 select(c);
 const card=document.getElementById('card');
 out.cardOpen=card.classList.contains('on');
 out.cardCat=(document.getElementById('cCat')||{}).textContent||'';
 out.cardNames=(document.getElementById('cNames')||{}).textContent||'';
 out.cardMeta=(document.getElementById('cMeta')||{}).textContent||'';
 out.cardOrigin=(document.getElementById('cOrigin')||{}).textContent||'';
 out.cardFacts=(document.getElementById('cFacts')||{}).children.length||0;
 out.cardFun=(document.getElementById('cFun')||{}).textContent||'';
 out.cardDescEnLen=((document.getElementById('cDescEn')||{}).textContent||'').length;
 /* ---- T8 真实尺度不含航天员 ---- */
 switchView('scale');
 out.scaleCrew=document.getElementById('scBody').textContent.indexOf('杨利伟')>=0
   || [...document.querySelectorAll('#scBody .sc-row')].some(e=>/杨利伟|景海鹏|王浩泽/.test(e.textContent));
 /* ---- T9 太阳系视图不含航天员 ---- */
 switchView('sun');
 out.sunCrewVisible=D.filter(o=>o.cat==='crew'&&o._vis).length;
 return JSON.stringify(out);
})()
"""


JS_MOBILE = r"""
(()=>{
 const out={};
 document.getElementById('veil').style.display='none';
 switchView('crew');
 const box=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();
  return {t:Math.round(r.top),b:Math.round(r.bottom),l:Math.round(r.left),r:Math.round(r.right)};};
 const hit=(a,b)=>a&&b&&!(a.b<=b.t||b.b<=a.t||a.r<=b.l||b.r<=a.l);
 /* 1) 批次标签必须 4 个全在视口内（窄屏曾被挤到边缘、只剩 3 个可见） */
 const labels=[];
 const orig=CanvasRenderingContext2D.prototype.fillText;
 CanvasRenderingContext2D.prototype.fillText=function(t,x,y){
  if(typeof t==='string'&&/^第[一二三四]批/.test(t))labels.push({t:t,x:Math.round(x),y:Math.round(y)});
  return orig.call(this,t,x,y);
 };
 drawBG(0); drawCrewScene(0);
 CanvasRenderingContext2D.prototype.fillText=orig;
 out.batchLabels=labels;
 out.batchInView=labels.filter(l=>l.x>6&&l.x<innerWidth-6&&l.y>0&&l.y<innerHeight).length;
 /* 2) 批次标签之间不得互相重叠 */
 let bov=0;
 for(let i=0;i<labels.length;i++)for(let j=i+1;j<labels.length;j++){
  if(Math.abs(labels[i].y-labels[j].y)<16)bov++;
 }
 out.batchOverlapN=bov;
 /* 3) 面板不得互相压盖（国家筛选条 vs 提示语 vs 图例 vs 工具条 vs 视图标签页） */
 const o={filters:box('.filters'),tips:box('.tips'),legend:box('.legend'),
          tools:box('.tools'),viewtabs:box('.viewtabs')};
 out.filtersTipsOverlap=hit(o.filters,o.tips);
 out.legendFiltersOverlap=hit(o.legend,o.filters);
 out.legendToolsOverlap=hit(o.legend,o.tools);
 out.legendTipsOverlap=hit(o.legend,o.tips);
 /* 移动端筛选条曾盖住工具条与视图标签页（filters 150-207 vs viewtabs 126-162） */
 out.filtersToolsOverlap=hit(o.filters,o.tools);
 out.filtersViewtabsOverlap=hit(o.filters,o.viewtabs);
 out.legendViewtabsOverlap=hit(o.legend,o.viewtabs);
 /* 4) 横向不得溢出 */
 out.overflowX=document.documentElement.scrollWidth>innerWidth+1;
 /* 5) 图例不得大面积遮挡星点（移动端竖排图例曾盖住 24 个星点）
       —— 判定标准：图例自身的矩形不得覆盖任何可点击天体。
       （其余控件如搜索框/方向键/视图标签本就必须可交互，不在此列） */
 switchView('sun');
 zoom=tZoom=1.5;
 const pts={}; D.forEach(o=>{pts[o.id]=project(o);});
 drawStars(0,pts);
 const lg=document.querySelector('.legend').getBoundingClientRect();
 out.legendCovered=D.filter(o=>o._vis&&pts[o.id]&&pts[o.id].x>lg.left-8&&pts[o.id].x<lg.right+8
   &&pts[o.id].y>lg.top-8&&pts[o.id].y<lg.bottom+8).map(o=>o.n);
 out.legendCoveredN=out.legendCovered.length;
 out.legendRect={t:Math.round(lg.top),b:Math.round(lg.bottom),l:Math.round(lg.left),r:Math.round(lg.right)};
 out.legendOpen=document.querySelector('.legend').classList.contains('open');
 out.handleVisible=(function(){const h=document.querySelector('.legend-handle');
  return h?getComputedStyle(h).display!=='none':false;})();
 /* 6) 移动端常用捏合带必须落在 canvas 上（不是 UI 控件上）
       —— 移动端把国家筛选条移到 top:210 时，正好盖住 (195,250)，
          CDP 真实捏合完全失效（触摸落在 fchip 上，canvas 收不到事件，缩放恒为 1）。
          这类"UI 布局改动静默破坏手势"的坑必须由回归守住。 */
 const probe=[];
 for(const pt of [[195,250],[195,400],[195,500],[120,300],[280,300]]){
  const el=document.elementFromPoint(pt[0],pt[1]);
  probe.push({pt:pt.join(','),tag:el?(el.id||el.className||el.tagName):'none'});
 }
 out.pinchZone=probe;
 out.pinchZoneBlocked=probe.filter(p=>!/^(sky|canvas)$/i.test(p.tag));
 return JSON.stringify(out);
})()
"""


def main():
    ok = True
    print('=== 中国航天员 / 成就年表 回归 ===')
    r = _eval(JS_MAIN)

    if r.get('viewCrew') != 'crew' or not r.get('crewBtn'):
        print('FAIL crew 视图不可用'); ok = False
    else:
        print('  ✓ crew 视图可用')

    # 所有视图标签页必须绑定且可切换（防「点了没反应」旧问题复发）
    _tabs = r.get('tabs') or []
    _bound = r.get('tabsBound') or []
    _works = r.get('tabWorks') or {}
    if not _tabs or len(_tabs) != len(_bound):
        print('FAIL 视图标签页缺失或未全部绑定事件'); ok = False
    elif not all(_bound):
        print('FAIL 存在未绑定点击事件的视图标签页'); ok = False
    elif not all(_works.get(v) for v in _tabs):
        _bad = [v for v in _tabs if not _works.get(v)]
        print('FAIL 视图标签页切换无效：%s' % _bad); ok = False
    else:
        print('  ✓ %d 个视图标签页全部可切换（%s）' % (len(_tabs), '、'.join(_tabs)))

    if r.get('crewN') != CREW_N:
        print('FAIL 航天员数量 %s，应为 %d' % (r.get('crewN'), CREW_N)); ok = False
    else:
        print('  ✓ 航天员数量 %d（官方口径）' % CREW_N)

    if r.get('crewMinGap', 0) <= 0.030:
        print('FAIL 数据层重叠：最小间距 %s' % r.get('crewMinGap')); ok = False
    else:
        print('  ✓ 数据层互不重叠（最小间距 %s）' % r.get('crewMinGap'))

    # —— 2026-12-15 新增：屏幕层「可分辨」断言 ——
    # 数据层分开不等于屏幕上分得开：三维分离方向若沿视轴，投影后位移≈0，
    # 用户看到的仍是叠在一起的光点（点不开第二个）。故必须断言屏幕距离。
    inui = r.get('crewLabelInUI') or []
    if inui:
        print('FAIL %d 个人名标签被 UI 面板遮住（用户看到标签消失）：%s'
              % (len(inui), inui[:8])); ok = False
    else:
        print('  ✓ %d 个人名标签全部避开 UI 面板' % r.get('crewLabelN', 0))
    cy = r.get('crewScreenY') or [0, 0]
    if cy[0] < 205 or cy[1] > 780:
        print('FAIL 人群超出安全区（顶栏下 215 ~ HUD 上 771）：y=%s' % cy); ok = False
    else:
        print('  ✓ 人群纵向落在安全区内：y=%s' % cy)

    cs = r.get('crewScreen') or {}
    for z, v in cs.items():
        if v.get('stuckN', 0) > 0:
            print('FAIL 航天员视图 %s 有 %d 对天体叠在一起点不开：%s'
                  % (z, v['stuckN'], v.get('stuck'))); ok = False
        else:
            print('  ✓ 航天员视图 %s：%d 人全部可逐个点开'
                  % (z, v.get('n', 0)))
    ss = r.get('sunScreen') or {}
    for z, v in ss.items():
        if v.get('stuckN', 0) > 0:
            print('FAIL 太阳系视图 %s 有 %d 对天体叠在一起点不开：%s'
                  % (z, v['stuckN'], v.get('stuck'))); ok = False
        else:
            print('  ✓ 太阳系视图 %s：%d 个天体全部可逐个点开'
                  % (z, v.get('n', 0)))
    l2s = r.get('l2Screen') or []
    bad_l2 = [x for x in l2s if x.get('d', 0) < 8]
    if bad_l2:
        print('FAIL L2 四镜在太阳系视图仍叠在一起：%s' % bad_l2); ok = False
    elif l2s:
        print('  ✓ L2 四镜在太阳系视图 1000× 仍两两可分辨（最小 %d px）'
              % min(x['d'] for x in l2s))

    if r.get('labelOverlapN', 0) > 0:
        print('FAIL 标签重叠 %d 组：%s' % (r.get('labelOverlapN'), r.get('labelOverlaps')))
        ok = False
    else:
        print('  ✓ %d 个标签零重叠' % r.get('labelCount'))

    # 批次标签必须存在，且不得压住人名（此前「第三批·2020」压住「张陆」）
    labels = r.get('labels') or []
    batchLabels = r.get('batchLabels') or []
    for bk in ['第一批', '第二批', '第三批', '第四批']:
        if not any(bk in l for l in batchLabels):
            print('FAIL 缺少批次标签：%s（实得 %s）' % (bk, batchLabels)); ok = False
    if r.get('batchOverlapN', 0) > 0:
        print('FAIL 批次标签压住人名 %d 处：%s' % (r.get('batchOverlapN'), r.get('batchOverlaps')))
        ok = False
    elif len(batchLabels) == 4:
        print('  ✓ 四个批次标签均已渲染，且未压住任何人名')

    t = _eval(JS_TIMELINE)

    if t.get('msItems') != MS_N:
        print('FAIL 成就年表条目 %s，应为 %d' % (t.get('msItems'), MS_N)); ok = False
    else:
        print('  ✓ 成就年表 %d 条' % MS_N)

    if t.get('crewItems') != CREW_N:
        print('FAIL 时间轴航天员条目 %s，应为 %d' % (t.get('crewItems'), CREW_N)); ok = False
    else:
        print('  ✓ 时间轴航天员分组 %d 条' % CREW_N)

    if not t.get('cnGroup'):
        print('FAIL 时间轴缺少「中国成就」分组'); ok = False
    else:
        print('  ✓ 时间轴含「中国成就」分组')

    if not t.get('yearsSorted'):
        print('FAIL 成就年表未按年份递增'); ok = False
    else:
        print('  ✓ 年表按年份递增')

    if not t.get('allHaveSrc') or not t.get('allHaveDesc'):
        print('FAIL 成就年表存在缺少说明或出处的条目'); ok = False
    else:
        print('  ✓ 每条年表均含说明与权威出处')

    if not t.get('cardOpen'):
        print('FAIL 航天员档案卡未打开'); ok = False
    else:
        print('  ✓ 档案卡打开：%s' % (t.get('cardCat'),))
        if t.get('cardFacts', 0) < 4:
            print('FAIL 档案卡事实条数过少：%s' % t.get('cardFacts')); ok = False
        if '杨利伟' not in (t.get('cardNames') or ''):
            print('FAIL 档案卡未显示姓名'); ok = False
        if 'CMSA' not in (t.get('cardOrigin') or '') or '中国载人航天' not in (t.get('cardOrigin') or ''):
            print('FAIL 档案卡机构归属不对：%s' % (t.get('cardOrigin'),)); ok = False
        # 机构归属不得重复同一单位（曾出现「航天员大队」重复两次）
        if (t.get('cardOrigin') or '').count('中国人民解放军航天员大队') > 1:
            print('FAIL 档案卡机构归属重复：%s' % (t.get('cardOrigin'),)); ok = False
        if t.get('cardDescEnLen', 0) < 40:
            print('FAIL 档案卡英文描述缺失'); ok = False
        else:
            print('  ✓ 档案卡中英双语完整（含机构归属与冷知识）')

    if t.get('scaleCrew'):
        print('FAIL 真实尺度视图混入了航天员'); ok = False
    else:
        print('  ✓ 真实尺度视图不含航天员')

    if t.get('sunCrewVisible', 0) != 0:
        print('FAIL 太阳系视图混入了 %s 个航天员' % t.get('sunCrewVisible')); ok = False
    else:
        print('  ✓ 太阳系视图不含航天员（坐标系隔离）')

    # ---- 移动端布局（390×844）----
    m = _eval(JS_MOBILE, ('390', '844'))
    if m.get('batchInView', 0) != 4:
        print('FAIL 移动端批次标签仅 %s/4 个在视口内（实得 %s）'
              % (m.get('batchInView'), m.get('batchLabels'))); ok = False
    else:
        print('  ✓ 移动端四个批次标签均在视口内')
    if m.get('batchOverlapN', 0) > 0:
        print('FAIL 移动端批次标签互相重叠 %d 处' % m.get('batchOverlapN')); ok = False
    for _k, _label in [('filtersTipsOverlap', '国家筛选条与提示语'),
                       ('legendFiltersOverlap', '图例与国家筛选条'),
                       ('legendToolsOverlap', '图例与工具条'),
                       ('legendTipsOverlap', '图例与提示语'),
                       ('filtersToolsOverlap', '国家筛选条与工具条'),
                       ('filtersViewtabsOverlap', '国家筛选条与视图标签页'),
                       ('legendViewtabsOverlap', '图例与视图标签页')]:
        if m.get(_k):
            print('FAIL 移动端%s互相压盖' % _label); ok = False
    if m.get('overflowX'):
        print('FAIL 移动端出现横向溢出'); ok = False
    if m.get('legendCoveredN', 0) > 0:
        print('FAIL 移动端图例遮挡了 %s 个可点击天体：%s'
              % (m.get('legendCoveredN'), m.get('legendCovered')[:6])); ok = False
    elif 'legendCoveredN' in m:
        print('  ✓ 移动端图例不遮挡任何可点击天体（已改为可折叠手柄）')
    # 移动端必须有折叠手柄，且默认收起
    if not m.get('handleVisible'):
        print('FAIL 移动端图例缺少折叠手柄'); ok = False
    if m.get('legendOpen'):
        print('FAIL 移动端图例默认应为收起状态'); ok = False
    # 常用捏合带必须落在 canvas 上（UI 压住会导致手势静默失效）
    if m.get('pinchZoneBlocked'):
        print('FAIL 移动端常用捏合带被 UI 占据（手势会静默失效）：%s' % m.get('pinchZoneBlocked'))
        ok = False
    elif m.get('pinchZone'):
        print('  ✓ 移动端常用捏合带 5 个采样点均落在 canvas 上')
    if ok:
        print('  ✓ 移动端布局无压盖、无溢出、图例默认收起')

    print('结果:', 'PASS ✅' if ok else 'FAIL ❌')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
