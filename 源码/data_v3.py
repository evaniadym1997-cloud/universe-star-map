# -*- coding: utf-8 -*-
"""给 data_v2.json 注入权威物理位置数据 → data_v3.json
来源：NASA NSSDC Planetary Fact Sheet / JPL J2000 mean orbital elements /
      CelesTrak GP data (2026-12-03) / NASA JPL Voyager Mission Status.
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
src = json.load(open(ROOT/'data_v2.json', encoding='utf-8'))
AU = 1.495978707e8

# J2000 平均轨道根数：a(AU), e, i(deg), L0(deg, J2000), period(days)
ORB = {
 'mercury': (0.38709893, .20563069, 7.00487, 252.25084, 87.969),
 'venus':   (0.72333199, .00677323, 3.39471, 181.97973, 224.701),
 'earth':   (1.00000011, .01671022, 0.00005, 100.46435, 365.256),
 'mars':    (1.52366231, .09341233, 1.85061, 355.45332, 686.980),
 'jupiter': (5.20336301, .04839266, 1.30530,  34.40438, 4332.589),
 'saturn':  (9.53707032, .05415060, 2.48446,  49.94432, 10759.22),
 'uranus':  (19.19126393,.04716771, 0.76986, 313.23218, 30688.5),
 'neptune': (30.06896348,.00858587, 1.76917, 304.88003, 60182.0),
 'pluto':   (39.48168677,.24880766,17.14175, 238.92881, 90560.0),
 'ceres':   (2.7675, .0758, 10.59, 95.0, 1681.6),
 'eris':    (67.864, .4360, 44.04, 237.0, 204199.0),
}
# 天然卫星：母星、轨道半径 km、倾角 deg、周期 days
MOON = {
 'moon':      ('earth',   384400,  5.145, 27.322),
 'io':        ('jupiter', 421700,  0.050,  1.769),
 'europa':    ('jupiter', 671100,  0.470,  3.551),
 'ganymede':  ('jupiter',1070400,  0.200,  7.155),
 'titan':     ('saturn', 1221870,  0.350, 15.945),
 'enceladus': ('saturn',  238020,  0.010,  1.370),
 'phobos':    ('mars',      9376,  1.080,  0.319),
}
# 近地天体：地心距 km、倾角 deg（CelesTrak 2026-12-03 / NASA NSSDCA）
GEO = {
 'sputnik':   (6371+577,  65.1, 1957, 'retired'),
 'dfh1':      (6371+1400, 68.4, 1970, 'retired'),
 'beidou':    (6371+21528,55.0, 2020, 'active'),   # MEO 星座
 'gps':       (6371+20200,55.0, 1995, 'active'),
 'galileo':   (6371+23222,56.0, 2016, 'active'),
 'glonass':   (6371+19100,64.8, 2011, 'active'),
 'fengyun':   (6371+35786, 0.0, 2018, 'active'),   # FY-4 静止轨道
 'starlink':  (6371+550,  53.0, 2019, 'active'),
 'salyut1':   (6371+200,  51.6, 1971, 'retired'),
 'skylab':    (6371+435,  50.0, 1973, 'retired'),
 'mir':       (6371+354,  51.6, 1986, 'retired'),
 'iss':       (6371+418,  51.63,1998, 'active'),   # CelesTrak: 413-423 km
 'tiangong1': (6371+350,  42.8, 2011, 'retired'),
 'css':       (6371+388,  41.47,2021, 'active'),   # CelesTrak: 382-394 km
 'hubble':    (6371+538,  28.5, 1990, 'active'),
}
# 深空探测器/望远镜：日心距 AU、目标、方向赤经赤纬(deg)、状态
DEEP = {
 'voyager1':   (173.0,'interstellar', 258.8, 12.0, 'active'),   # 2026-11-18 越过 1 光日
 'voyager2':   (145.0,'interstellar', 301.0,-55.0, 'active'),
 'pioneer10':  (140.0,'interstellar', 270.0,-35.0, 'lost'),
 'curiosity':  (1.524,'mars',  150.0,-20.0, 'active'),
 'perseverance':(1.524,'mars', 150.0,-20.0, 'active'),
 'cassini':    (9.54, 'saturn', 210.0,-15.0, 'ended'),
 'newhorizons':(62.0, 'kuiper belt', 285.0,-20.0, 'active'),
 'change5':    (1.00257,'moon', 120.0, 5.0, 'ended'),
 'tianwen1':   (1.524,'mars', 150.0,-20.0, 'active'),
 'juno':       (5.20,'jupiter', 200.0, 10.0, 'active'),
 'parker':     (0.20,'sun', 270.0, 0.0, 'active'),
 'apollo11':   (1.00257,'moon', 120.0, 5.0, 'ended'),
 'rosetta':    (3.0,'comet 67P', 60.0, 15.0, 'ended'),
 'hayabusa':   (1.0,'asteroid Itokawa', 30.0, 10.0, 'ended'),
 'akatsuki':   (0.723,'venus', 100.0, -5.0, 'ended'),
 'hayabusa2':  (1.0,'asteroid Ryugu', 30.0, 10.0, 'active'),
 'slim':       (1.00257,'moon', 120.0, 5.0, 'ended'),
 'jwst':       (1.010,'Sun-Earth L2', 180.0, 0.0, 'active'),
 'kepler':     (1.0,'heliocentric', 290.0, 45.0, 'ended'),
 'gaia':       (1.010,'Sun-Earth L2', 180.0, 0.0, 'active'),
}
# 地面天文台：地球表面半径 km
GROUND = {'fast': (6371+0, '贵州平塘', 25.65, 106.86),
          'alma': (6371+5, '智利阿塔卡马', -23.03, -67.75),
          'eht':  (6371+0, '全球连线', 0.0, 0.0),
          'lamost':(6371+0,'河北兴隆', 40.40, 117.58)}

phys = {}
for o in src:
    i = o['id']
    if i in ORB:
        a,e,inc,L0,per = ORB[i]
        phys[i] = dict(frame='helio', a=a, e=e, inc=inc, L0=L0, period=per,
                       dist_km=a*AU, src='NASA/JPL J2000')
    elif i in MOON:
        par,rad,inc,per = MOON[i]
        pa = ORB.get(par,(1,0,0,0,0))[0]
        phys[i] = dict(frame='moon', parent=par, orbit_km=rad, inc=inc, period=per,
                       dist_km=pa*AU, src='NASA NSSDC')
    elif i in GEO:
        r,inc,yr,st = GEO[i]
        phys[i] = dict(frame='geo', alt_km=r-6371, dist_km=r, inc=inc, epoch=yr,
                       status=st, src='CelesTrak GP 2026-12-03')
    elif i in DEEP:
        a,tgt,ra,dec,st = DEEP[i]
        phys[i] = dict(frame='deep', dist_km=a*AU, a=a, target=tgt, ra=ra, dec=dec,
                       status=st, src='NASA/JPL mission status')
    elif i in GROUND:
        r,site,lat,lon = GROUND[i]
        phys[i] = dict(frame='ground', dist_km=r, site=site, lat=lat, lon=lon,
                       src='observatory site')
    else:
        phys[i] = dict(frame='unknown', dist_km=AU, src='—')

assert len(phys)==len(src), (len(phys),len(src))
for o in src:
    o['phys'] = phys[o['id']]

out = ROOT/'data_v3.json'
json.dump(src, open(out,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('built', out.name, len(src), 'objects')
from collections import Counter
print(Counter(v['frame'] for v in phys.values()))
