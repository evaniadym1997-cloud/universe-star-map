# -*- coding: utf-8 -*-
"""构建 v2 单文件：模板 + 数据 + 应用 JS + E.D.STUDIO 保护"""
import json, re
from pathlib import Path

ROOT = Path(__file__).parent
tpl = (ROOT/'template_v2.html').read_text(encoding='utf-8')
data = json.load(open(ROOT/'data_v5.json', encoding='utf-8'))
app = (ROOT/'app_v2.js').read_text(encoding='utf-8')
protect = Path('/Users/evania/WorkBuddy/2026-11-16-14-48-41/leo3d/protect.js').read_text(encoding='utf-8')

data_js = 'const DATA_INJECT=' + json.dumps(data, ensure_ascii=False, separators=(',',':')) + ';'
app = app.replace('const D=__DATA__;', 'const D=DATA_INJECT;')
assert 'DATA_INJECT' in app

out = tpl.replace('/*__DATA__*/', data_js + '\n' + app)
out = out.replace('/*__PROTECT__*/', protect)

# 自检
assert out.count('E.D.STUDIO') >= 2, 'watermark missing'
assert 'Produced by E.D.STUDIO' in out
assert len(data) == 75, 'expected 75 objects (58 v4 + 8 extra-solar + 9 constellations)'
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
print('zoom guard: OK  |  zoom bounds: 0.2–1000  OK  |  label avoidance OK  |  long-press pan guard OK  |  cosmos scale OK')

p = ROOT/'index_v2.html'
p.write_text(out, encoding='utf-8')
print('built', p.name, round(len(out.encode())/1024,1),'KB')
print('watermark count', out.count('E.D.STUDIO'))
print('objects', len(data))
