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
for o in src:
    p = o.get('phys', {})
    if p.get('frame') not in ('geo', 'ground'):
        continue
    if p['frame'] == 'geo':
        t = (math.log10(p['dist_km']) - GEO_PO[0])/(GEO_PO[1]-GEO_PO[0])
        po = 0.009 + 0.028*max(0.0, min(1.0, t))
    else:
        po = 0.006 + 0.004*(phase(o['id'])/360)
    pa = (phase(o['id']) + (p.get('epoch', 2000)-2000)*3) % 360
    dx, dz = unit(pa)
    helio[o['id']] = dict(hr=po, ha=pa, hi=p.get('inc', 0), parent='earth',
                          hx=earth['hx']+dx*po, hy=earth['hy']+math.sin(math.radians(p.get('inc', 0)))*po*0.4,
                          hz=earth['hz']+dz*po)

# ---------- 深空探测器：真实日心距 + 赤经赤纬方向 ----------
# 同一目标天体上的多个着陆器（如火星三器、月球三器），按【真实着陆点经纬度】
# 在黄道面内错开——保持彼此真实角距，方向为示意（着陆点经纬是星球本体系的）。
SITE_R = 0.040           # 错开半径（归一化单位，与近地层 0.009–0.037 同量级）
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
    helio[o['id']] = dict(hr=hr, ha=ha, hi=p['dec'], parent=None,
                          hx=hx, hy=hy, hz=hz)

# 任何遗漏
for o in src:
    if o['id'] not in helio:
        helio[o['id']] = dict(hr=0.5, ha=phase(o['id']), hi=0, parent=None,
                              hx=0, hy=0, hz=0)
    o['helio'] = helio[o['id']]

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
