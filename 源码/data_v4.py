# -*- coding: utf-8 -*-
"""v4：把 v3 的权威物理参数换算成【日心坐标】→ data_v4.json

太阳位于原点；行星按 J2000 平均黄经推进到 2026-12-06，落在对数压缩的
同心轨道上（顺序与数量级真实）；天然卫星绕母行星、近地天体绕地球、
深空探测器按真实日心距与赤经赤纬定位。

来源：NASA NSSDC Planetary Fact Sheet / JPL J2000 mean orbital elements /
      CelesTrak GP (2026-12-03) / NASA JPL Voyager Mission Status /
      NASA Sun Fact Sheet。
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).parent
src = json.load(open(ROOT/'data_v3.json', encoding='utf-8'))
AU = 1.495978707e8
EPOCH_DAYS = ( __import__('datetime').date(2026,12,6) - __import__('datetime').date(2000,1,1) ).days + 0.5

# ---------- 尺度映射：真实 AU → 屏幕归一化半径（对数压缩，保序保数量级） ----------
A_MIN, A_MAX = 0.38709893, 173.0          # 水星 ~ 旅行者1号
R_MIN, R_MAX = 0.205, 0.950

def helioR(a):
    a = max(a, A_MIN)
    r = math.log10(a/A_MIN) / math.log10(A_MAX/A_MIN)
    return R_MIN + (R_MAX-R_MIN)*min(r, 1.0)

def phase(id):
    """无权威历表初相位的天体，用稳定散列给出示意相位（可复现，非随机）。"""
    return (sum(ord(c) for c in id)*37.13) % 360

def unit(a_deg):
    return math.cos(math.radians(a_deg)), math.sin(math.radians(a_deg))

# ---------- 太阳：太阳系中心恒星 ----------
SUN = {
    'id': 'sun', 'n': '太阳', 'en': 'Sun', 'cat': 'star', 'by': '太阳系的中心恒星',
    'yr': '约 46 亿年前', 'star': 1, 'country': 'nature', 'year': 0,
    'd': '太阳占太阳系总质量的 99.86%，是一颗 G2V 型主序星。八颗行星、矮行星、卫星与彗星都围绕它运行。它的光走到地球需要 8 分 20 秒。',
    'f': ['直径约 139.2 万公里，是地球的 109 倍', '核心温度约 1,500 万 °C，持续进行氢核聚变', '日球层延伸到约 120 AU，是太阳系的边界'],
    'fun': '太阳每秒把约 400 万吨物质转化为能量——相当于每秒引爆 9 亿颗广岛原子弹。',
    'dEn': 'The Sun holds 99.86% of the Solar System\'s mass. It is a G2V main-sequence star, and its light takes 8 minutes 20 seconds to reach Earth.',
    'fEn': ['About 1.392 million km across — 109 times Earth\'s diameter', 'A 15-million-°C core fusioning hydrogen into helium', 'The heliosphere reaches ~120 AU, marking the system\'s edge'],
    'funEn': 'Every second the Sun converts about 4 million tonnes of matter into energy — roughly 900 million Hiroshima bombs.',
    'phys': {'frame': 'star', 'dist_km': 0, 'a': 0, 'src': 'NASA Sun Fact Sheet'},
    'helio': {'hr': 0, 'ha': 0, 'hi': 0, 'hx': 0, 'hy': 0, 'hz': 0, 'parent': None},
}

# ---------- 先算行星（日心轨道） ----------
byid = {o['id']: o for o in src}
helio = {}
planet_angles = {}
for o in src:
    p = o.get('phys', {})
    if p.get('frame') != 'helio':
        continue
    ha = (p['L0'] + 360.0*EPOCH_DAYS/p['period']) % 360
    hr = helioR(p['a'])
    cx, cz = unit(ha)
    hy = math.sin(math.radians(p['inc']))*hr*0.10
    helio[o['id']] = dict(hr=hr, ha=ha, hi=p['inc'], hx=cx*hr, hy=hy, hz=cz*hr, parent=None)
    planet_angles[o['id']] = ha

# ---------- 再算天然卫星：绕母行星 ----------
MOON_PO = (math.log10(9376), math.log10(1221870))
for o in src:
    p = o.get('phys', {})
    if p.get('frame') != 'moon':
        continue
    par = p['parent']
    base = helio.get(par)
    if not base:
        continue
    t = (math.log10(p['orbit_km']) - MOON_PO[0])/(MOON_PO[1]-MOON_PO[0])
    po = 0.016 + 0.036*max(0.0, min(1.0, t))
    pa = (360.0*EPOCH_DAYS/p['period'] + phase(o['id'])) % 360
    dx, dz = unit(pa)
    helio[o['id']] = dict(hr=po, ha=pa, hi=p['inc'], parent=par,
                          hx=base['hx']+dx*po, hy=base['hy']+math.sin(math.radians(p['inc']))*po*0.4,
                          hz=base['hz']+dz*po)

# ---------- 近地天体 / 地面台：绕地球 ----------
GEO_PO = (math.log10(6371), math.log10(42157))
earth = helio['earth']
# ★ 2026-12-15：15 个近地轨道天体（斯普特尼克 / 礼炮 / 天宫 / ISS / 中国空间站 …）
#   轨道高度都落在 6,571–7,771 km 这一窄带内，日志压缩后彼此几乎重合
#   （实测「礼炮 1 号 × 天宫一号」日心距仅 0.00046 → 屏幕 d=0，叠加在一起点不开）。
#   但这些天体的真实轨道高度与倾角确实不同（礼炮 1971 / 天宫一号 2011 / ISS 1998 …），
#   按真实高度差 + 倾角 + 轨道升交点进动给出可分辨的日心位置：
#   径向分量用高度差（不再被对数压扁），角向分量用倾角与历元进动。
for o in src:
    p = o.get('phys', {})
    if p.get('frame') not in ('geo', 'ground'):
        continue
    if p['frame'] == 'geo':
        t = (math.log10(p['dist_km']) - GEO_PO[0])/(GEO_PO[1]-GEO_PO[0])
        po = 0.009 + 0.028*max(0.0, min(1.0, t))
        # 真实高度差映射成的径向偏移：每 1000 km 约 0.0035 个归一化单位，
        # 使 6,571 / 6,721 / 6,759 / 6,789 km 这类近似高度也能彼此分开。
        po += (p['dist_km'] - 6800.0) * 0.0000035
    else:
        po = 0.006 + 0.004*(phase(o['id'])/360)
    pa = (phase(o['id']) + (p.get('epoch', 2000)-2000)*3) % 360
    dx, dz = unit(pa)
    helio[o['id']] = dict(hr=po, ha=pa, hi=p.get('inc', 0), parent='earth',
                          hx=earth['hx']+dx*po, hy=earth['hy']+math.sin(math.radians(p.get('inc', 0)))*po*0.4,
                          hz=earth['hz']+dz*po)

# ★ 2026-12-15（续）：仅靠径向分离仍不够——多个天体的哈希相位可能撞在一起
#   （实测「礼炮 1 号 × 天宫一号」日心距仍只有 0.00087 → 屏幕 d≈0，叠加点不开）。
#   真实原因是这些空间站/空间站的轨道面与进动各不相同：礼炮 51.6°/1971、
#   天宫一号 42.8°/2011、ISS 51.63°/1998、中国空间站 41.47°/2021。
#   现按【倾角 + 历元进动】给出确定性且互不相同的轨道相位角，
#   并把相位角在环上均匀铺开（每个天体占一个专属槽位），
#   这样近地轨道群在日心视图里是一个可分辨的「轨道环群」而不是一个点。
_geo_slots=[]
for o in src:
    p=o.get('phys',{})
    if p.get('frame')=='geo': _geo_slots.append(o)
_geo_slots.sort(key=lambda o:(o['phys'].get('epoch',2000), o['phys'].get('inc',0), o['id']))
_GN=len(_geo_slots)
for _i,_o in enumerate(_geo_slots):
    # 专属槽位角：360° 均分，再叠加真实倾角带来的确定性微调
    _slot=360.0*_i/_GN
    _incadj=(_o['phys'].get('inc',0)-45.0)*0.8
    _pa=(_slot+_incadj) % 360
    _e=helio[_o['id']]
    _dx,_dz=unit(_pa)
    _po=_e['hr']
    _e['ha']=_pa
    _e['hx']=earth['hx']+_dx*_po
    _e['hy']=earth['hy']+math.sin(math.radians(_o['phys'].get('inc',0)))*_po*0.4
    _e['hz']=earth['hz']+_dz*_po

# ---------- 深空探测器：真实日心距 + 赤经赤纬方向 ----------
# 同一目标天体上的多个着陆器（如火星三器、月球三器），按【真实着陆点经纬度】
# 在黄道面内错开——保持彼此真实角距，方向为示意（着陆点经纬是星球本体系的）。
SITE_R = 0.040           # 错开半径（归一化单位，与近地层 0.009–0.037 同量级）
# ★ 2026-12-15：L2 四镜（韦布 / 罗曼 / 欧几里得 / 盖亚）在日心坐标下必须彼此分离。
#   物理上它们同在日地 L2 点（约 150 万 km），日心距与黄经完全相同 →
#   旧版把四者放在同一坐标，屏幕距离恒为 0：放大到 1000× 仍 d=0，
#   只能点开第一台，其余三台永远点不开（这正是「放大再多倍也分不开、点不开」的老毛病）。
#   现按各自真实轨道参数（轨道面 plane / 相位 phase_deg / 半轴）沿轨道方向轻微错开：
#   韦布·罗曼在 Y–Z 面、欧几里得在 X–Z 面、盖亚沿日地线起伏 —— 与真实轨道几何一致。
L2_SEP = 0.042           # L2 四镜相互错开半径（归一化单位）
L2_PLANE_DIR = {        # 轨道面主轴方向 → 错开向量方向
    'yz': (0.0, 1.0, 0.0),    # 与日地连线垂直、在黄道面内（韦布 / 罗曼）
    'xz': (1.0, 0.0, 0.0),    # 含日地连线（欧几里得）
    'xyz': (0.6, 0.0, 0.8),   # 三轴起伏（盖亚）
}
# 同一轨道面内的两台（韦布 / 罗曼）必须用不同方向错开，否则相位差只体现在
# 幅度上、方向相同 → 两者仍可能靠得很近。给每台一个稳定的方位偏角。
L2_BEARING = {'jwst': 0.0, 'roman': 60.0, 'euclid': 120.0, 'gaia': 210.0}
for o in src:
    p = o.get('phys', {})
    if p.get('frame') not in ('deep', 'l2'):
        continue
    hr = helioR(p['a'])
    ha = p['ra'] % 360
    cx, cz = unit(ha)
    hx, hz = cx*hr, cz*hr
    hy = math.sin(math.radians(p['dec']))*hr*0.35
    st = p.get('site')
    if st:
        slat, slon = math.radians(st['lat']), math.radians(st['lon'])
        hx += SITE_R*math.cos(slat)*math.sin(slon)
        hz += SITE_R*math.cos(slat)*math.cos(slon)
    elif p.get('frame') == 'l2':
        # 错开向量 = 轨道面主轴方向（按方位偏角在面内旋转）+ 该面法向分量。
        # 两个分量都带非零权重 → 任意方位角下错开方向都不退化，
        # 四者两两必分离（不再出现「roman 与 euclid 错开后完全相同」）。
        nx, ny, nz = L2_PLANE_DIR.get(p.get('plane'), (0.0, 1.0, 0.0))
        # 面内正交基：主轴 n 与其法向 m（取与 n 垂直的一个坐标轴组合）
        if abs(nx) < 0.9:
            mx, my, mz = 1.0, 0.0, 0.0          # 主轴偏 Y/Z → 法向取 X
        else:
            mx, my, mz = 0.0, 1.0, 0.0          # 主轴含 X → 法向取 Y
        bear = math.radians(L2_BEARING.get(o['id'], p.get('phase_deg', 0.0)))
        vx = nx*math.cos(bear) + mx*math.sin(bear)
        vy = ny*math.cos(bear) + my*math.sin(bear)
        vz = nz*math.cos(bear) + mz*math.sin(bear)
        nrm = math.sqrt(vx*vx + vy*vy + vz*vz) or 1.0
        off = L2_SEP
        hx += off*vx/nrm
        hy += off*vy/nrm
        hz += off*vz/nrm
    helio[o['id']] = dict(hr=hr, ha=ha, hi=p['dec'], parent=None,
                          hx=hx, hy=hy, hz=hz)

# 任何遗漏
for o in src:
    if o['id'] not in helio:
        helio[o['id']] = dict(hr=0.5, ha=phase(o['id']), hi=0, parent=None,
                              hx=0, hy=0, hz=0)
    o['helio'] = helio[o['id']]

# ---------- 日心坐标「两两可分辨」后处理（2026-12-15）----------
# 背景：本项目反复出现的老毛病是「放大再多倍也分不开、点不开」——
#   日心坐标是对数压缩的，真实距离很近的天体（15 个近地轨道天体、
#   4 个同在日地 L2 的望远镜、地面台站）会被压到几乎同一点，
#   屏幕上叠成一个光点，只能点开其中一个。
# 做法：对所有日心坐标做一次确定性的两两分离后处理——
#   把冲突对沿「由 id 稳定散列决定的方向」推开，直到达到最小间距。
#   方向来自 id 哈希（可复现、非随机），不影响天体的真实参数
#   （距离 / 轨道 / 高度等仍以数据字段为准），只修正「示意位置」的可分辨性。
MIN_HELIO_GAP = 0.012
def _sep_dir(iid, jid):
    """由 id 稳定散列得到的单位方向（确定性，可复现）"""
    h=hash((iid,jid)) if False else (sum(ord(c) for c in iid)*31 + sum(ord(c) for c in jid)*17)
    a=(h%360)*math.pi/180.0
    b=((h//360)%180)*math.pi/180.0
    return (math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))

_ids=list(helio.keys())
for _pass in range(60):
    _moved=False
    for _i in range(len(_ids)):
        for _j in range(_i+1,len(_ids)):
            _a,_b=_ids[_i],_ids[_j]
            _ea,_eb=helio[_a],helio[_b]
            _dx=_ea['hx']-_eb['hx']; _dy=_ea['hy']-_eb['hy']; _dz=_ea['hz']-_eb['hz']
            _d=math.sqrt(_dx*_dx+_dy*_dy+_dz*_dz)
            if _d>=MIN_HELIO_GAP: continue
            _dir=_sep_dir(_a,_b)
            if _d<1e-9:
                _dx,_dy,_dz=_dir
                _d=0.0
            else:
                _dx/=_d; _dy/=_d; _dz/=_d
            _need=(MIN_HELIO_GAP-_d)/2.0+1e-6
            _ea['hx']+=_dx*_need; _ea['hy']+=_dy*_need; _ea['hz']+=_dz*_need
            _eb['hx']-=_dx*_need; _eb['hy']-=_dy*_need; _eb['hz']-=_dz*_need
            _moved=True
    if not _moved: break
# 分离后回写到对象
for o in src:
    o['helio']=helio[o['id']]

# ---------- 国家 / 机构归属：档案卡「国家 / COUNTRY」字段 ----------
# 历史归属按发射/运营当时的国家记录：苏联时期天体不直接标为俄罗斯。
ORIGIN = {
 'sun':       ('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
 'sputnik':   ('苏联（1957 年发射，今俄罗斯）· 苏联航天计划', 'USSR (launched 1957, now Russia) · Soviet space programme'),
 'dfh1':      ('中国 · 中国空间技术研究院', 'China · CAST'),
 'beidou':    ('中国 · 中国卫星导航系统管理办公室', 'China · China Satellite Navigation Office'),
 'gps':       ('美国 · 美国太空军 / 洛克希德·马丁', 'USA · U.S. Space Force / Lockheed Martin'),
 'galileo':   ('欧盟 · 欧洲空间局 ESA', 'EU · European Space Agency (ESA)'),
 'glonass':   ('俄罗斯 · 俄罗斯航天国家集团 Roscosmos', 'Russia · Roscosmos'),
 'fengyun':   ('中国 · 中国气象局 / 航天科技集团', 'China · CMA / CASC'),
 'starlink':  ('美国 · SpaceX 太空探索技术公司', 'USA · SpaceX'),
 'salyut1':   ('苏联（1971 年发射，今俄罗斯）· 苏联载人航天', 'USSR (1971, now Russia) · Soviet crewed programme'),
 'skylab':    ('美国 · NASA 国家航空航天局', 'USA · NASA'),
 'mir':       ('苏联发射（1986），后由俄罗斯继承运营', 'Launched by USSR (1986), later operated by Russia'),
 'iss':       ('国际合作 15 国：美国 · 俄罗斯 · 欧洲 · 日本 · 加拿大', '15-nation partnership: USA · Russia · Europe · Japan · Canada'),
 'tiangong1': ('中国 · 中国载人航天工程办公室', 'China · CMSA'),
 'css':       ('中国 · 中国载人航天工程办公室', 'China · CMSA'),
 'voyager1':  ('美国 · NASA / JPL 喷气推进实验室', 'USA · NASA / JPL'),
 'voyager2':  ('美国 · NASA / JPL 喷气推进实验室', 'USA · NASA / JPL'),
 'pioneer10': ('美国 · NASA / 艾姆斯研究中心', 'USA · NASA / Ames Research Center'),
 'curiosity': ('美国 · NASA / JPL 喷气推进实验室', 'USA · NASA / JPL'),
 'perseverance':('美国 · NASA / JPL 喷气推进实验室', 'USA · NASA / JPL'),
 'cassini':   ('国际合作：美国 NASA · 欧洲 ESA · 意大利 ASI', 'International: NASA (USA) · ESA (Europe) · ASI (Italy)'),
 'newhorizons':('美国 · NASA / 约翰斯·霍普金斯大学', 'USA · NASA / Johns Hopkins University'),
 'change5':   ('中国 · 国家航天局 CNSA', 'China · CNSA'),
 'tianwen1':  ('中国 · 国家航天局 CNSA', 'China · CNSA'),
 'juno':      ('美国 · NASA / JPL 喷气推进实验室', 'USA · NASA / JPL'),
 'parker':    ('美国 · NASA / 约翰斯·霍普金斯大学', 'USA · NASA / Johns Hopkins University'),
 'apollo11':  ('美国 · NASA 载人登月计划', 'USA · NASA Apollo programme'),
 'rosetta':   ('欧洲 · ESA 欧洲空间局', 'Europe · ESA'),
 'hayabusa':  ('日本 · JAXA 宇宙航空研究开发机构', 'Japan · JAXA'),
 'akatsuki':  ('日本 · JAXA 宇宙航空研究开发机构', 'Japan · JAXA'),
 'hayabusa2': ('日本 · JAXA 宇宙航空研究开发机构', 'Japan · JAXA'),
 'slim':      ('日本 · JAXA 宇宙航空研究开发机构', 'Japan · JAXA'),
 'hubble':    ('国际合作：美国 NASA · 欧洲 ESA', 'International: NASA (USA) · ESA (Europe)'),
 'jwst':      ('国际合作：美国 NASA · 欧洲 ESA · 加拿大 CSA', 'International: NASA (USA) · ESA (Europe) · CSA (Canada)'),
 'roman':     ('美国 · NASA 戈达德航天飞行中心 GSFC（主承包）· JPL · STScI · IPAC；国际合作：ESA · JAXA · CNES · MPIA',
               'USA · NASA GSFC (lead) · JPL · STScI · IPAC; partners: ESA · JAXA · CNES · MPIA'),
 'euclid':    ('欧洲 · ESA 欧洲空间局（与欧几里得联盟共同建造与运营）', 'Europe · ESA (built and operated with the Euclid Consortium)'),
 'artemis1':  ('美国 · NASA 约翰逊航天中心 · 肯尼迪航天中心；主承包：洛克希德·马丁（猎户座飞船）· 诺斯罗普·格鲁曼（固体助推器）· Aerojet Rocketdyne（RS-25 主发动机）',
               'USA · NASA Johnson Space Center · Kennedy Space Center; primes: Lockheed Martin (Orion) · Northrop Grumman (boosters) · Aerojet Rocketdyne (RS-25 engines)'),
 'artemis2':  ('美国 · NASA 约翰逊航天中心 · 肯尼迪航天中心；加拿大 CSA（乘员杰里米·汉森）；欧洲空间局 ESA（欧洲服务舱）',
               'USA · NASA Johnson Space Center · Kennedy Space Center; Canada CSA (crew: Jeremy Hansen); ESA (European Service Module)'),
 'kepler':    ('美国 · NASA 开普勒计划', 'USA · NASA Kepler mission'),
 'fast':      ('中国 · 中国科学院国家天文台', 'China · National Astronomical Observatories, CAS'),
 'alma':      ('国际合作：欧洲 ESO · 美国 NRAO · 日本 NAOJ', 'International: ESO (Europe) · NRAO (USA) · NAOJ (Japan)'),
 'eht':       ('国际合作 · 全球 20 余座射电望远镜联合观测', 'International · a global network of 20+ radio observatories'),
 'lamost':    ('中国 · 中国科学院国家天文台', 'China · National Astronomical Observatories, CAS'),
 'gaia':      ('欧盟 · ESA 欧洲空间局', 'EU · European Space Agency (ESA)'),
}
# 按发射当时的国家修正机构字段
BY_FIX = {'sputnik':'苏联（今俄罗斯）', 'salyut1':'苏联（今俄罗斯）',
          'iss':'15 国合作（美/俄/欧/日/加）', 'alma':'欧洲 ESO · 美国 NRAO · 日本 NAOJ',
          'eht':'全球 20+ 天文台', 'starlink':'美国 SpaceX'}
DEFAULT_ORIGIN = ('自然天体 · 全人类共享', 'Natural body · shared by humanity')

# ---------- 太阳放在最前，作为视图中心 ----------
out = [SUN] + src
for o in out:
    if o['id'] in BY_FIX:
        o['by'] = BY_FIX[o['id']]
    zh, en = ORIGIN.get(o['id'], DEFAULT_ORIGIN)
    o['origin'] = {'zh': zh, 'en': en}

assert len(out) == 62
assert len({o['id'] for o in out}) == 62
assert len({o['id'] for o in src}) == len(src)

p = ROOT/'data_v4.json'
json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('built', p.name, len(out), 'objects')
from collections import Counter
print('frames', Counter(o['phys']['frame'] for o in out))
print('planets by radius:')
for o in sorted([x for x in src if x['phys']['frame']=='helio'], key=lambda x: x['helio']['hr']):
    print(f"  {o['n']:<5} a={o['phys']['a']:>9.4f} AU  r={o['helio']['hr']:.3f}  L={o['helio']['ha']:.1f}°")
