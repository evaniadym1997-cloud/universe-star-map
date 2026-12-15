# -*- coding: utf-8 -*-
"""构建 v2 单文件：模板 + 数据 + 应用 JS + E.D.STUDIO 保护

【重要】构建前必须重跑整条数据流水线。
否则 data_v*.json 里残留的旧数据会绕过数据层的断言直接进入构建——
曾出现「把航天员人数从 31 改成 30，构建仍通过」的假象：
断言写在 data_cn.py / data_v6.py 里，但构建读的是上一步生成的产物文件。
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent

# ---------- 先重跑数据流水线（数据层断言在此生效）----------
for _stage in ('data_v2.py', 'data_v3.py', 'data_v4.py', 'data_v5.py', 'data_cn.py', 'data_v6.py'):
    _r = subprocess.run([sys.executable, str(ROOT/_stage)], cwd=str(ROOT),
                        capture_output=True, text=True)
    if _r.returncode != 0:
        print('FAIL 数据层 %s 构建失败：' % _stage)
        print((_r.stderr or _r.stdout)[-1200:])
        raise SystemExit(1)

tpl = (ROOT/'template_v2.html').read_text(encoding='utf-8')
_v6 = json.load(open(ROOT/'data_v6.json', encoding='utf-8'))
# v6：主数据 + 中国航天员档案 + 中国航天成就年表
data = _v6['objects']
cn_milestones = _v6['cn_milestones']
app = (ROOT/'app_v2.js').read_text(encoding='utf-8')
protect = Path('/Users/evania/WorkBuddy/2026-11-16-14-48-41/leo3d/protect.js').read_text(encoding='utf-8')

data_js = ('const DATA_INJECT=' + json.dumps({'objects': data, 'cn_milestones': cn_milestones},
                                           ensure_ascii=False, separators=(',', ':')) + ';')
app = app.replace('__DATA__', 'DATA_INJECT')
assert '__DATA__' not in app, 'data placeholder not substituted'
assert 'DATA_INJECT' in app

out = tpl.replace('/*__DATA__*/', data_js + '\n' + app)
out = out.replace('/*__PROTECT__*/', protect)

# 自检
assert out.count('E.D.STUDIO') >= 2, 'watermark missing'
assert 'Produced by E.D.STUDIO' in out
assert len(data) == 110, 'expected 110 objects (79 celestial + 31 Chinese astronauts)'
assert data[0]['id'] == 'sun' and data[0]['helio']['hr'] == 0
assert sum(1 for o in data if o['cat']=='constellation') == 9
assert sum(1 for o in data if o['phys']['frame']=='sky') == 8
assert all(o['sky'].get('stars') and o['sky'].get('lines') for o in data if o['cat']=='constellation')
# 近地轨道视图护栏：19 个近地天体必须有独立坐标，且互不重合（否则放大也分不开）
geo=[o for o in data if o.get('geo')]
assert len(geo) == 19, 'expected 19 near-Earth objects with geo coords, got '+str(len(geo))
import math, itertools
_gp=[(o['id'],o['geo']['x'],o['geo']['y'],o['geo']['z']) for o in geo]
_mind=min(math.dist(a[1:],b[1:]) for a,b in itertools.combinations(_gp,2))
assert _mind > 0.015, 'near-Earth objects overlap too closely: '+str(_mind)
# 轨道高度必须保序（越高 → 环半径越大）
_galt=sorted([(o['geo']['alt_km'],o['geo']['r']) for o in geo if o['geo']['alt_km']>0])
for i in range(1,len(_galt)):
    assert _galt[i][1] > _galt[i-1][1], 'orbit radius must increase with altitude'
assert 'function drawGeoOrbits' in out and 'function drawEarthMarker' in out
assert 'id="vGeo"' in out and 'data-view="geo"' in out
# ---------- 日地 L2 轨道层护栏 ----------
# L2 是引力鞍点，航天器必须绕着它盘旋；韦布/罗曼/欧几里得走晕轨道，盖亚走李萨如轨道。
# 这四台望远镜在日心视图里物理上确实同处 L2 点，所以在数据层另开一套 L2 坐标系
# （原点 = L2 点，1 单位 = 100 万 km），保证各自独立、放大到任何倍率都能逐个点开。
l2 = [o for o in data if o.get('phys',{}).get('frame') == 'l2']
assert len(l2) == 4, 'expected 4 L2 telescopes (jwst/roman/euclid/gaia), got '+str(len(l2))
assert {o['id'] for o in l2} == {'jwst','roman','euclid','gaia'}, 'L2 membership wrong'
for o in l2:
    assert o['l2'] and len(o['l2']['curve']) == 181, 'L2 orbit curve missing: '+o['id']
    assert o['phys']['orbit_type'] in ('halo','lissajous'), 'bad orbit type: '+o['id']
    assert o['phys']['period_d'] > 0 and o['l2']['r'] > 0.1, 'bad L2 orbit params: '+o['id']
_l2p=[(o['id'],o['l2']['x'],o['l2']['y'],o['l2']['z']) for o in l2]
_l2min=min(math.dist(a[1:],b[1:]) for a,b in itertools.combinations(_l2p,2))
assert _l2min > 0.30, 'L2 telescopes overlap too closely: '+str(_l2min)
assert 'function drawL2Scene' in out and 'drawL2Scene(now/1000)' in out
assert 'id="vL2"' in out and 'data-view="l2"' in out and 'tabL2' in out
assert 'L2_EARTH_X=-1.5' in out, 'L2 earth anchor missing'
# ---------- 全库「数据层重叠」护栏（防止同类问题复发）----------
# 原则：同一坐标系内任两个天体都不得重合，否则放大再多倍也分不开、点不开。
def _coords(o):
    if o.get('geo'):  return (o['geo']['x'], o['geo']['y'], o['geo']['z'])
    if o.get('l2'):   return (o['l2']['x'], o['l2']['y'], o['l2']['z'])
    if o.get('phys') and o['phys'].get('frame')=='crew':
        return (o['phys']['x'], o['phys']['y'], o['phys']['z'])
    if o.get('helio'):return (o['helio']['hx'], o['helio']['hy'], o['helio']['hz'])
    return None
_byframe={}
for o in data:
    if o['id']=='sun': continue
    c=_coords(o)
    if c is None: continue
    _byframe.setdefault(o['phys']['frame'], []).append((o['id'], c))
for _fr, _arr in _byframe.items():
    if len(_arr) < 2: continue
    _m=min(math.dist(a[1], b[1]) for a,b in itertools.combinations(_arr,2))
    assert _m > 0.015, 'objects overlap in frame '+_fr+': '+str(_m)
# ★ 2026-12-15：上述护栏按 phys.frame 分组，而 L2 四镜在 sun 视图实际用的是
#   helio 日心坐标——它们物理上同在日地 L2 点，日心距与黄经完全相同，
#   于是四者屏幕距离恒为 0：放大到 1000× 仍 d=0，只能点开第一台，
#   其余三台永远点不开（「放大再多倍也分不开、点不开」的老毛病）。
#   现按各自真实轨道面/相位错开日心位置，此处断言 sun 坐标下四者两两分离。
_l2h=[(o['id'],(o['helio']['hx'],o['helio']['hy'],o['helio']['hz'])) for o in l2]
_l2hmin=min(math.dist(a[1],b[1]) for a,b in itertools.combinations(_l2h,2))
assert _l2hmin > 0.02, 'L2 telescopes coincide in sun(helio) frame: '+str(_l2hmin)
# ★ 通用护栏：日心坐标系（helio）下任两天体都不得重合。
#   上一条只查了 L2 四镜，漏掉了「近地轨道天体挤成一团」这一类：
#   15 个 LEO 天体轨道高度都在 6,571–7,771 km 窄带内，日志压缩后
#   「礼炮 1 号 × 天宫一号」日心距仅 0.00046 → 屏幕 d=0，叠加在一起点不开。
#   这类问题的通用解法：日心坐标必须逐对可分辨。
_helio=[(o['id'],(o['helio']['hx'],o['helio']['hy'],o['helio']['hz']))
        for o in data if o.get('helio') and o['id']!='sun'
        and not (o.get('phys') and o['phys'].get('frame')=='crew')]
_heliomin=min(math.dist(a[1],b[1]) for a,b in itertools.combinations(_helio,2))
assert _heliomin > 0.004, \
    'objects coincide in sun(helio) frame: min='+str(_heliomin)+' — they can never be told apart'
# 罗曼与欧几里得必须在场（NASA / ESA 的 L2 双雄）
_ids={o['id'] for o in data}
assert 'roman' in _ids and 'euclid' in _ids, 'Roman / Euclid missing'
_r=next(o for o in data if o['id']=='roman')
assert _r['cat']=='scope' and _r['country']=='us' and _r['phys']['frame']=='l2'
assert 'NASA' in _r['origin']['zh'] and _r['origin']['en'], 'Roman origin/agency missing'
assert _r['dEn'] and _r['fEn'] and _r['funEn'], 'Roman English content missing'
assert len(_r['f']) >= 4, 'Roman facts too few'
# 盖亚已于 2025-03 退役，状态不得再写 active
_g=next(o for o in data if o['id']=='gaia')
assert _g['phys']['status'] != 'active', 'Gaia retired in 2025-03, status must not be active'
# 阿耳忒弥斯：Artemis I（2022 无人绕月试飞）与 Artemis II（2026 载人绕月）必须在场，
# 都属登月任务坐标系且落点互不重叠（与阿波罗 11 号 / 嫦娥五号 / SLIM 错开）。
_A={o['id']:o for o in data}
for _k in ('artemis1','artemis2'):
    assert _k in _A, 'Artemis missing: '+_k
    assert _A[_k]['phys']['frame']=='deep', 'Artemis must sit in the lunar-mission frame'
    assert _A[_k]['phys']['site']['body']=='moon', 'Artemis site must be on the Moon'
    assert len(_A[_k]['f']) >= 4, 'Artemis facts too few: '+_k
    assert _A[_k]['dEn'] and _A[_k]['fEn'] and _A[_k]['funEn'], 'Artemis English content missing: '+_k
    assert 'NASA' in _A[_k]['origin']['zh'], 'Artemis origin/agency missing: '+_k
assert _A['artemis1']['yr']=='2022' and _A['artemis2']['yr']=='2026', 'Artemis years wrong'
assert _A['artemis2']['country']=='us' and _A['artemis1']['country']=='us', 'Artemis country wrong'
# Artemis II 必须写明 2026-04 载人绕月与载人最远纪录
assert '40.7' in _A['artemis2']['d'] or '252,756' in ''.join(_A['artemis2']['f']), \
    'Artemis II must carry the human distance record'
# 月球网关已于 2026-03-24 被 NASA 取消，绝不能当成在轨空间站收录
assert 'gateway' not in _A, 'Gateway was cancelled by NASA in 2026-03; must not be listed as an orbiting station'
# ---------- 中国载人航天：航天员档案 + 成就年表护栏 ----------
# 官方口径（cmse.gov.cn，2026-11-25 神舟二十四号发射后）：
# 「已有 31 名中国航天员、1 名外籍航天员，共 50 人次进入太空执行飞行任务」
_CREW=[o for o in data if o['cat']=='crew']
assert len(_CREW)==31, 'expected 31 Chinese astronauts, got '+str(len(_CREW))
assert sum(o['crew']['flights'] for o in _CREW)==49, 'Chinese person-missions must be 49 (+1 foreign = 50)'
assert len({o['id'] for o in _CREW})==31, 'duplicate crew id'
assert len({o['n'] for o in _CREW})==31, 'duplicate crew name'
# 每位航天员必须有完整中英双语档案 + 机构归属 + 批次/类型/任务
for _c in _CREW:
    assert _c['d'] and _c['dEn'], _c['id']+' missing bilingual description'
    assert _c['fun'] and _c['funEn'], _c['id']+' missing bilingual fun fact'
    assert len(_c['f'])>=4 and len(_c['fEn'])>=4, _c['id']+' facts too few'
    assert _c['origin']['zh'] and _c['origin']['en'], _c['id']+' missing origin/agency'
    assert _c['crew']['batch'] in (1,2,3,4), _c['id']+' bad batch'
    assert _c['crew']['role'] and _c['crew']['missions'], _c['id']+' missing role/missions'
    assert _c['year']>=2003 and _c['year']<=2026, _c['id']+' bad year'
    assert 'cmse.gov.cn' in _c['phys']['src'] or 'cnsa.gov.cn' in _c['phys']['src'], _c['id']+' missing source'
# 四批次齐全（官方：共选拔四批航天员）
assert sorted({o['crew']['batch'] for o in _CREW})==[1,2,3,4], 'all four astronaut batches must be present'
# 首位进入太空者必须是杨利伟（2003 神舟五号）
assert next(o for o in _CREW if o['crew']['first_year']==2003)['id']=='yangliwei', \
    'first astronaut in space must be Yang Liwei (2003)'
# 首飞最晚的必须是 2026 年首批飞天的神舟二十三/二十四号乘组
assert max(o['crew']['first_year'] for o in _CREW)==2026, 'latest first flight year must be 2026'
# ★ 2026-12-15：crew 坐标系必须保证「缩到最低倍率仍能逐个点开」
#   老毛病复发：仅保证三维弧长间隔 > CREW_MIN_GAP，不足以保证屏幕层可点击——
#   实测 crew 视图 1× 时「张陆 × 武飞」屏幕间距 32px < 可点击阈值 36px，
#   两人挤成一个点，放大前根本点不开。护栏要求三维最小间距 ≥ CREW_MIN_GAP_SCREEN。
_CR=[(o['phys']['x'],o['phys']['y'],o['phys']['z']) for o in _CREW]
_crmin=1e9
for _i in range(len(_CR)):
    for _j in range(_i+1,len(_CR)):
        _d=math.dist(_CR[_i],_CR[_j])
        if _d<_crmin: _crmin=_d
assert _crmin>=0.074, 'crew members too close in 3D (min='+str(round(_crmin,4))+') — they would overlap at 1x zoom'
# 同时要求环半径足够大：crew 视图 1× 时相邻两人屏幕间距需 > 36px
assert max(o['phys']['ring_r'] for o in _CREW)>=0.6, 'crew outer ring too small to separate members at 1x'
# 成就年表：24 条、逐年递增、每条附权威出处
_MS=cn_milestones['items']
assert len(_MS)==24, 'expected 24 China milestones, got '+str(len(_MS))
assert [m['y'] for m in _MS]==sorted(m['y'] for m in _MS), 'milestones must be sorted by year'
assert len({m['y'] for m in _MS})==len(_MS), 'duplicate milestone year'
assert _MS[0]['y']==1956 and _MS[-1]['y']==2026, 'milestone year range must be 1956-2026'
for _m in _MS:
    assert _m['t'] and _m['te'] and _m['d'] and _m['de'], 'milestone '+str(_m['y'])+' missing bilingual content'
    assert _m['s'], 'milestone '+str(_m['y'])+' missing source'
# 关键里程碑必须在场（事实性锚点）
_msy={m['y']:(m['t']+' '+m['d']) for m in _MS}
for _y,_kw in [(1970,'东方红一号'),(2003,'神舟五号'),(2011,'交会对接'),(2019,'嫦娥四号'),
               (2020,'嫦娥五号'),(2021,'空间站'),(2024,'嫦娥六号'),(2025,'应急发射'),(2026,'神舟二十四号')]:
    assert any(_kw in t for t in _msy.values()), 'missing milestone '+str(_y)+' '+_kw
# 每条年表必须带日期（1958 建场为「年初」，允许留空但要显式为空串）
for _m in _MS:
    assert 'date' in _m, 'milestone '+str(_m['y'])+' missing date field'
# 年表首尾锚点
assert _MS[0]['y']==1956 and _MS[0]['t'].startswith('国防部第五研究院'), 'first milestone must be 1956 第五研究院'
assert _MS[-1]['y']==2026 and '神舟二十四号' in _MS[-1]['d'], 'last milestone must be 2026 神舟二十四号'
# 前端护栏：crew 独立坐标系 / 独立视图 / 时间轴分组
for _g in ['function drawCrewScene','function drawCrewHub','CREW_BATCH_COLOR',
           'viewMode==="crew"&&o.phys&&o.phys.frame==="crew"',
           '!(viewMode==="crew"&&o.cat!=="crew")','!(viewMode!=="crew"&&o.cat==="crew")',
           'id="vCrew"','data-view="crew"','tabCrew','CN_MILESTONES','tl-msitem',
           'viewMode==="crew"||zoom>=1.15']:
    assert _g in out, 'crew guard missing: '+_g
# 航天员不得出现在日心/近地/L2/真实尺度视图里
assert 'f:o=>o.phys.frame==="crew"' not in out, 'crew must not appear in the true-scale view'
# 宇宙尺度保序：可观测宇宙边界必须比银心远，银心比比邻星远
hr={o['id']:o['helio']['hr'] for o in data}
assert hr['proxima'] < hr['galactic_center'] < hr['andromeda'] < hr['observable_edge']
assert 'function drawConstellations' in out and 'drawConstellations(now/1000)' in out
assert 'cosmos_explorer_lit_v2' in out
assert 'function zoomAt' in out and 'function renderTimeline' in out
assert 'function drawOrbits' in out and 'function drawSun' in out and 'SUN_YAW' in out
# 回归护栏：双指整页放大是反复出现过的问题，任何改动都不得移除这些防护
for guard in ['blockNativeZoom','cosmos_auto_reset','gesturestart','gesturechange',
              'gestureend','maximum-scale=1','user-scalable=no','touch-action:none',
              'visualViewport','passive:false']:
    assert guard in out, 'zoom guard missing: '+guard
# 缩放上限护栏：上限必须集中为常量且 =1000（放大不够用曾反复出现），禁止散写魔数
assert 'const ZOOM_MIN=.2, ZOOM_MAX=1000;' in out, 'zoom bounds constant missing'
assert out.count('Math.max(ZOOM_MIN,Math.min(ZOOM_MAX,') == 2, 'zoom clamp must reference constants twice'
for stale in ['Math.min(3.4','Math.max(.55','ZOOM_MAX=12;','ZOOM_MAX=60;','ZOOM_MAX=100;']:
    assert stale not in out, 'stale zoom magic number回流: '+stale
assert 'Math.min(W,H)*.10' in out, 'sun glow cap missing at high zoom'
# 高倍率标签护栏：必须有统一避让系统（名称互相压盖是反复出现的视觉缺陷）
for guard in ['function pushLabel','function flushLabels','function rectsOverlap',
              'labelQueue','LBL_CANDS','flushLabels()']:
    assert guard in out, 'label guard missing: '+guard
# 标签系统加固（2026-12-07）：pushLabel 的 prio/color 曾写反 → 标签 prio 恒为 0、颜色非法，
# 天体名被整条丢弃（罗曼、阿耳忒弥斯）。必须保证参数顺序正确 + 宽度感知候选位 + 簇心优先。
for guard in ['function labelCands','const LBL_HUB=new Set','LBL_HUB.has(o.id)',
              'const prio=selected===o.id?3:','pushLabel(nm,p.x,p.y-R0-6-off,prio,col)']:
    assert guard in out, 'label upgrade guard missing: '+guard
assert 'pushLabel(nm,p.x,p.y-R0-6-off,0,(selected===o.id?2:' not in out, \
    'pushLabel prio/color arguments are swapped again (labels would be dropped)'
# 星点/光晕护栏：高倍率下星点要能变大，光晕必须封顶防止互相压盖
assert 'Math.min(1+Math.max(0,zoom-1)*.16,4.0)' in out, 'star radius zoom scaling missing'
assert 'Math.min(R0*(o.star?3.0:2.2),Math.min(W,H)*.16)' in out, 'halo cap missing'
# 自适应步进护栏：固定步长导致「难以到达上限」，必须有 zoomStep
assert 'function zoomStep' in out and 'zoomStep(1)' in out and 'zoomStep(-1)' in out, 'zoomStep missing'
# 倍率指示器：用户需知道当前倍率与上限
assert 'id="zoomLvl"' in out and 'id="zoomMax"' in out, 'zoom indicator missing'
# 平移护栏：单指长按平移 + 方向键兜底，防止真机上双指被宿主接管导致平移失效（反复出现）
for guard in ['const activePointers=new Set()','let pinching=false','function multiTouch()',
              'pinching=true','panX+=dx;panY+=dy;tPanX+=dx;tPanY+=dy;',
              'const HOLD_MS=420','function clearHold()','function enterPanMode()','function exitPanMode()',
              'holdTimer=setTimeout','if(panMode){','if(panMode)exitPanMode()',
              'id="pad"','id="padToggle"','data-pad="u"','data-pad="d"',
              'pad.classList.toggle("on")','clearTimeout(hold);clearInterval(repeat)']:
    assert guard in out, 'pan guard missing: '+guard
# —— 手势分流护栏（2026-12-07 新增）——
# 旧问题复发：触控板双指滑动被当成缩放（横向滑动 deltaY=0 一路放大到 33 倍），
# 「双指放大缩小 + 左右上下移动」全部失灵。必须保证滚轮通道有 ctrl/普通两条明确分流。
for guard in ['let wheelMode=','function applyWheelMode()','cosmos_wheel_mode',
              'if(e.ctrlKey||e.metaKey)','wheelMode==="pan"','id="wheelMode"','id="wheelModeVal"',
              'wheelPan','wheelZoom','panX+=dx;panY+=dy;tPanX+=dx;tPanY+=dy;']:
    assert guard in out, 'gesture split guard missing: '+guard
# —— 2026-12-15 新增护栏：滚轮自动分流 + 捏合全页面生效 ——
# 老毛病复发 ①：滚轮默认恒为「平移」，鼠标用户滚轮只能平移、完全无法缩放
#   （触控板需要平移是对的，但把鼠标滚轮一并挡掉就等于「放大缩小失灵」）。
#   现在三态：自动（按滚轮来源分流）/ 缩放 / 平移，且自动态要能识别鼠标滚轮。
for guard in ['function isMouseWheel','function effectiveWheelMode','"auto"',
              'wheelMode==="auto"?"zoom"','wheelMode==="zoom"?"pan"','"wheelAuto"',
              'Number.isInteger(e.deltaY)','Math.abs(e.deltaY)>=50']:
    assert guard in out, 'wheel auto-split guard missing: '+guard
# ★ 移动端会把滚轮 delta 折半（实测 CDP 移动视口 deltaY=-100 → -50）。
#   阈值若卡在 100，真机上的鼠标滚轮会被误判成触控板 → 又变成「只能平移不能缩放」。
assert 'Math.abs(e.deltaY)>=50' in out, 'mouse-wheel threshold must accept halved deltas (>=50)'
# 老毛病复发 ②：捏合只挂在 canvas 上，顶栏 / 视图标签页 / 图例 / 筛选条这些
#   浮层挡住的地方双指完全无响应（死区）→ 用户表现为「双指集中某个区域放大，没反应」。
#   捏合状态机必须挂在 document 捕获阶段，且 endPinch 同理（否则 pinch 状态卡死，
#   multiTouch() 恒真 → 单指旋转与长按平移全死）。
for guard in ['document.addEventListener("touchstart"','document.addEventListener("touchmove"',
              'document.addEventListener("touchend"','document.addEventListener("touchcancel"',
              'capture:true']:
    assert guard in out, 'pinch-must-be-document-level guard missing: '+guard
assert 'cv.addEventListener("touchstart"' not in out, \
    'pinch must not be canvas-only (UI overlays create a dead zone)'
# 浏览器接管手势时会发 pointercancel；若不复位 pinch 状态，
# multiTouch() 永远为 true，单指旋转/长按平移/双指捏合会全部失灵。
assert 'if(pinching||!activePointers.size){ pinching=false; pinchD=0; pinchMid=null; }' in out, \
    'pointercancel must reset pinch state'
assert 'pinchD=0;pinchMid=null;pinching=false;' in out, 'endPinch must reset pinch state'
# 浏览器合并事件可能漏掉 touchstart，pinchD=0 会让捏合完全无响应 → 浏览器接管 → 整页放大。
# 必须有自愈分支。
assert 'if(!pinchD){' in out, 'pinch self-heal missing (pinchD==0)'
assert 'pinching=true; clearHold(); if(panMode)exitPanMode();' in out, 'pinch self-heal must reset pan state'
# —— 回归脚本自身的护栏：构建指纹 ——
# Chrome 会缓存 file:// 页面。实测出现过「磁盘上已是 79 对象的新构建，
# 浏览器却返回 77 对象的旧页面」，回归脚本于是在测一个旧版本 —— 断言等于没测。
# 三个回归脚本都必须带缓存击穿 URL + 打开后逐字比对 D 的 id 列表。
for _vf in ('_verify_zoom.py','_verify_pan.py','_verify_gesture.py'):
    _vp = ROOT/_vf
    assert _vp.exists(), 'missing regression script: '+_vf
    _vs = _vp.read_text(encoding='utf-8')
    for _g in ('_fresh_url','_assert_fresh','_disk_fingerprint'):
        assert _g in _vs, _vf+' 缺少构建指纹护栏 '+_g+'（回归可能测到浏览器缓存的旧构建）'
    assert '?v=' in _vs, _vf+' 缺少缓存击穿参数'
# —— 文案里的数字护栏：硬编码的计数/数量级会随数据漂移 ——
# 新手引导曾写死「75 颗星」（实际 79），真实尺度说明曾写死「8 个数量级」（实际 6.2），
# 提示语曾写死「17 个数量级」（实际 19.8）。这些数字必须由数据实算。
assert '这里藏着 <b>${n} 颗星</b>' in out, 'guide1t count must be computed from data'
assert '75 颗星' not in out, 'stale hardcoded star count in guide text'
assert 'I18N.guide1t(D.length)' in out, 'guide1t must be called with the live object count'
assert '距离跨越 ${sp} 个数量级' in out, 'true-scale group span must be computed from data'
assert '距离跨越 8 个数量级' not in out, 'stale hardcoded order-of-magnitude claim'
assert 'function scaleOrders' in out and '{ORD}' in out, 'tips order-of-magnitude must be computed'
assert '约 17 个数量级' not in out, 'stale hardcoded order-of-magnitude in tips'
# —— 2026-12-15 新增护栏：整页放大守卫的检测盲区 + 星座只在天球视图 ——
# 老毛病复发 ⑦：整页放大守卫只查 visualViewport.scale，
#   宿主用 CSS zoom / transform 放大时完全不触发 → 复位按钮不显示，
#   用户被困在放大状态里出不来（这才是「双指放大变成整页放大」反复复发的真正原因）。
#   三路检测信号 + 复位按钮必须放在不被 HUD 遮挡处（原来在底部居中，被 HUD 压住）。
for _g in ['const isAbnormal=','_zoomOf(document.documentElement)','_layoutZoomed',
           'left:14px;top:50%','btn.textContent="↺"']:
    assert _g in out, 'page-zoom guard missing: '+_g
assert 'Math.abs(s-1)>.02' in out, 'visualViewport scale check missing'
# 老毛病复发 ⑧：星座图案（45 颗亮星圆圈 + 38 条 IAU 连线）画进太阳系视图，
#   屏幕包围盒完全包住行星 → 画面中央糊成一团（与 crew 视图混入连线同一老毛病）。
#   完整星座图案只允许出现在天球视图。
assert 'const full=(viewMode==="sky");' in out, 'constellation must be drawn only in sky view'
# —— 2026-12-15 新增护栏：整页放大守卫的检测盲区 + 星座只在天球视图 ——
# 老毛病复发 ⑦：整页放大守卫只查 visualViewport.scale，
#   宿主用 CSS zoom / transform 放大时完全不触发 → 复位按钮不显示，
#   用户被困在放大状态里出不来（这才是「双指放大变成整页放大」反复复发的真正原因）。
#   三路检测信号 + 复位按钮必须放在不被 HUD 遮挡处（原来在底部居中，被 HUD 压住）。
for _g in ['const isAbnormal=','_zoomOf(document.documentElement)','_layoutZoomed',
           'left:14px;top:50%','btn.textContent="↺"']:
    assert _g in out, 'page-zoom guard missing: '+_g
assert 'Math.abs(s-1)>.02' in out, 'visualViewport scale check missing'
# 老毛病复发 ⑧：星座图案（45 颗亮星圆圈 + 38 条 IAU 连线）画进太阳系视图，
#   屏幕包围盒完全包住行星 → 画面中央糊成一团（与 crew 视图混入连线同一老毛病）。
#   完整星座图案只允许出现在天球视图。
assert 'const full=(viewMode==="sky");' in out, 'constellation must be drawn only in sky view'
# —— 2026-12-15 新增护栏：屏幕层可分辨 + 标签阶梯位 ——
# 老毛病复发 ④：数据层分开 ≠ 屏幕上分得开（三维分离方向若沿视轴，投影后位移≈0），
#   用户看到的仍是叠在一起的光点（点不开第二个）。构建期无法测屏幕距离，
#   故由 _verify_cn.py 实测断言；此处只保证「分离后处理」代码在场，
#   防止有人删掉后处理、重引入「放大再多倍也分不开」。
for _g in ['MIN_HELIO_GAP = 0.012', 'def _sep_dir', '_sep_dir(_a,_b)',
           'L2_SEP', 'L2_BEARING', 'CREW_MIN_GAP_SCREEN']:
    assert _g in out or _g in (ROOT/'data_v4.py').read_text(encoding='utf-8') \
        or _g in (ROOT/'data_v6.py').read_text(encoding='utf-8'), \
        'separation guard missing: '+_g
# 标签避让：密集簇必须能沿轴向拉开成阶梯，否则极密集处标签会被整条丢弃
# （实测登月任务簇 6 个天体在窄屏 2.2× 挤在 15px 内 → 阿耳忒弥斯 2 号标签消失）
assert '(tw+g)' in out and '4*(tw+g)' in out, \
    'label candidates must include axial staircase positions (dense clusters drop labels)'
assert 'function labelCands' in out
print('zoom guard: OK  |  zoom bounds: 0.2–1000  OK  |  label avoidance OK  |  long-press pan guard OK'
      '  |  gesture split guard OK  |  cosmos scale OK  |  build-fingerprint guard OK'
      '  |  dynamic-count guard OK')

p = ROOT/'index_v2.html'
p.write_text(out, encoding='utf-8')
print('built', p.name, round(len(out.encode())/1024,1),'KB')
print('watermark count', out.count('E.D.STUDIO'))
print('objects', len(data))
