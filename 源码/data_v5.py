# -*- coding: utf-8 -*-
"""v5：在 v4 日心模型上扩展为「宇宙尺度」——仍以太阳为中心，
把尺度边界从 173 AU 推到可观测宇宙 (~4.4e26 m)，并新增 IAU 星座层。

设计原则（科学家版精确 + 可交互）：
1. 太阳恒在原点；所有对象按【真实距离】对数压缩到同心壳层，严格保序。
2. 分层半径：行星/卫星/近地 (<1e2 AU) → 星际恒星 (ly) → 银心 (kly) →
   星系 (Mly) → 可观测宇宙边界 (Gly)，每层留出可读间隔。
3. 星座：IAU 88 星座中的著名星座，用【真实 J2000 赤经赤纬】的亮星定位，
   星点在天球壳层上按 RA/Dec 精确排布，并用连线连成星座图案。
4. 保留 v4 的全部字段（phys/origin/helio），新增 sky{ra,dec,dist_ly} 与
   const{id,lines} 字段，build 后渲染层据此绘制。

数据来源：
- NASA NSSDC Planetary Fact Sheet / JPL J2000 elements / CelesTrak GP (v4 沿用)
- SIMBAD / Yale Bright Star Catalogue (J2000 RA/Dec, 亮星距离)
- ESA Gaia DR3 / NASA ADS (近距恒星视差距离)
- IAU WGSN constellation figures (星座连线形状)
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).parent
src = json.load(open(ROOT/'data_v4.json', encoding='utf-8'))
AU = 1.495978707e8           # m
LY = 9.4607304725808e15      # m
PC = 3.0856775814913673e16   # m

# ---------- 尺度映射：真实距离(m) → 日心归一化半径 ----------
# 分段对数，保证每个数量级都有可视宽度；太阳系内沿用 v4 的 helio.hr 不变。
SHELLS = [
    # (下界 m, 上界 m, 起始半径, 结束半径, 层名)
    (1.0e9,    2.6e13,  0.205, 0.950, 'solar'),      # 水星轨道 ~ 日球层顶(100AU)
    (2.6e13,   4.0e16,  0.985, 1.420, 'interstellar'), # 比邻星(4.24ly) ~ 100 ly
    (4.0e16,   1.0e19,  1.455, 1.750, 'galactic'),    # 1kly ~ 1000 ly 银盘内
    (1.0e19,   1.0e22,  1.785, 2.050, 'extragalactic'),# 银心(26kly) ~ 本星系群
    (1.0e22,   4.4e26,  2.085, 2.400, 'observable'),  # M31(2.5Mly) ~ 可观测宇宙
]
def shellR(dist_m):
    for lo, hi, r0, r1, _ in SHELLS:
        if dist_m <= hi:
            t = math.log10(max(dist_m, lo)/lo)/math.log10(hi/lo)
            return r0 + (r1-r0)*max(0.0, min(1.0, t))
    return 2.40

def ra_dec_xyz(ra_deg, dec_deg):
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return (math.cos(dec)*math.cos(ra), math.sin(dec), math.cos(dec)*math.sin(ra))

# ============================================================
# 扩展对象：太阳系外的真实天体（以太阳为中心，按真实距离定位）
# 字段：id, n, en, cat, by, year, origin, phys{frame:sky, dist_m, dist_ly, ra, dec, src}, sky
# ============================================================
EXTRA = [
 dict(id='proxima', n='比邻星', en='Proxima Centauri', cat='star', by='太阳系外最近的恒星', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='比邻星是距太阳最近的恒星，位于半人马座，距离约 4.24 光年。它是一颗红矮星，亮度只有太阳的约 1/17000，肉眼不可见。2016 年在其周围发现类地行星比邻星 b，位于宜居带内。',
      f=['距离 4.24 光年 ≈ 40 万亿公里', '光谱型 M5.5Ve 红矮星，质量约太阳的 12%', '2016 年发现宜居带行星 Proxima b'],
      fun='以旅行者 1 号的速度飞往比邻星，需要约 7.3 万年——光只需要 4.24 年。',
      dEn='Proxima Centauri is the closest star to the Sun, about 4.24 light-years away in Centaurus. It is a red dwarf, too faint to see with the naked eye.',
      fEn=['4.24 ly ≈ 40 trillion km away', 'M5.5Ve red dwarf, ~12% of the Sun\'s mass', 'Habitable-zone planet Proxima b found in 2016'],
      funEn='At Voyager 1\'s speed, reaching Proxima would take ~73,000 years — light makes it in 4.24 years.',
      ra=217.43, dec=-62.68, dist_ly=4.2465, src='SIMBAD / Gaia DR3 parallax'),
 dict(id='sirius', n='天狼星', en='Sirius A', cat='star', by='夜空中最亮的恒星', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='天狼星是大犬座的主星，也是夜空中最亮的恒星，距离约 8.6 光年。它是一颗 A1V 型白色主序星，亮度约为太阳的 25 倍，与一颗白矮星伴星天狼星 B 组成双星系统。',
      f=['距离 8.6 光年，视星等 −1.46', 'A1V 主序星，约为太阳亮度的 25 倍', '伴星 Sirius B 是人类发现的第一颗白矮星'],
      fun='古埃及人用天狼星的偕日升起预报尼罗河泛滥，历法因此被称为「天狼星历」。',
      dEn='Sirius is the brightest star in Earth\'s night sky, 8.6 light-years away in Canis Major — an A1V main-sequence star with a white-dwarf companion.',
      fEn=['8.6 ly, apparent magnitude −1.46', 'A1V star, ~25 times the Sun\'s luminosity', 'Companion Sirius B was the first white dwarf discovered'],
      funEn='Ancient Egyptians used Sirius\'s heliacal rising to predict the Nile flood.',
      ra=101.29, dec=-16.72, dist_ly=8.60, src='SIMBAD / Yale Bright Star Catalogue'),
 dict(id='vega', n='织女星', en='Vega', cat='star', by='天琴座主星 · 北天第二亮星', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='织女星是天琴座 α 星，距离约 25 光年，是北天第二亮的恒星。它是 A0V 型主序星，曾是美国首批「标准星」之一，光度系统以它定义。约 1.3 万年后它将成为北极星。',
      f=['距离 25.0 光年', 'A0V 主序星，约为太阳亮度的 40 倍', '1.3 万年后将成为北极星'],
      fun='织女星周围有尘埃盘，意味着它可能拥有正在形成的行星系统。',
      dEn='Vega is the brightest star in Lyra, 25 light-years away. An A0V main-sequence star, it once defined the zero point of the magnitude system.',
      fEn=['25.0 ly away', 'A0V star, ~40 times the Sun\'s luminosity', 'Will become the north star in ~13,000 years'],
      funEn='Vega has a dust disc that may host a forming planetary system.',
      ra=279.23, dec=38.78, dist_ly=25.0, src='SIMBAD / Yale Bright Star Catalogue'),
 dict(id='arcturus', n='大角星', en='Arcturus', cat='star', by='牧夫座主星 · 北天最亮星', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='大角星是牧夫座 α 星，距离约 36.7 光年，是北半球夜空最亮的恒星。它是一颗 K1.5III 型橙巨星，直径约为太阳的 25 倍，正以高速穿过银河系。',
      f=['距离 36.7 光年', 'K1.5III 橙巨星，直径约太阳 25 倍', '以约 122 km/s 高速掠过太阳附近'],
      fun='大角星的光谱里有异常丰富的金属，可能诞生于银河系早期的恒星形成爆发。',
      dEn='Arcturus is the brightest star in the northern sky, 36.7 light-years away in Boötes — an orange giant moving rapidly through the Galaxy.',
      fEn=['36.7 ly away', 'K1.5III orange giant, ~25 solar diameters', 'Moving at ~122 km/s relative to the Sun'],
      funEn='Its metal-rich spectrum hints it formed in an early Galactic star-burst.',
      ra=213.92, dec=19.18, dist_ly=36.7, src='SIMBAD / Yale Bright Star Catalogue'),
 dict(id='betelgeuse', n='参宿四', en='Betelgeuse', cat='star', by='猎户座红超巨星', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='参宿四是猎户座 α 星，一颗红超巨星，距离约 548 光年。它的直径若放在太阳系中心可延伸到木星轨道之外，是即将爆发超新星的大质量恒星。',
      f=['距离约 548 光年（2020 年重新测定）', '红超巨星，直径超过木星轨道', '质量约太阳 16–19 倍，生命末期'],
      fun='2019–2020 年参宿四出现异常变暗，一度引发它将要爆发的猜测，最终证实是尘埃云遮挡。',
      dEn='Betelgeuse is a red supergiant in Orion, ~548 light-years away, nearing the end of its life as a supernova.',
      fEn=['~548 ly (2020 revised distance)', 'Red supergiant larger than Jupiter\'s orbit', '16–19 solar masses, late evolutionary stage'],
      funEn='Its 2019–20 great dimming was caused by a dust cloud, not an imminent explosion.',
      ra=88.79, dec=7.41, dist_ly=548, src='SIMBAD / Harper et al. 2008; 2020 revision'),
 dict(id='galactic_center', n='银心 · 人马座 A*', en='Galactic Centre · Sgr A*', cat='scope', by='银河系中心超大质量黑洞', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='银河系中心位于人马座方向，距离太阳约 2.66 万光年。其中心的人马座 A* 是一个质量约 430 万倍太阳的超大质量黑洞。2022 年事件视界望远镜公布了它的首张影像。',
      f=['距离约 26,600 光年', 'Sgr A* 质量约 4.3×10⁶ 太阳质量', 'EHT 于 2022 年发布首张影像'],
      fun='太阳绕银心公转一圈约需 2.3 亿年——自地球形成以来只转了约 20 圈。',
      dEn='The Galactic Centre lies ~26,600 light-years away in Sagittarius; Sgr A* is a 4.3-million-solar-mass black hole imaged by EHT in 2022.',
      fEn=['~26,600 ly away', 'Sgr A*: 4.3 million solar masses', 'First image released by EHT in 2022'],
      funEn='The Sun takes ~230 million years to orbit the Galaxy — only ~20 orbits since Earth formed.',
      ra=266.42, dec=-29.01, dist_ly=26600, src='IAU / GRAVITY collaboration 2019; EHT 2022'),
 dict(id='andromeda', n='仙女座星系', en='Andromeda Galaxy (M31)', cat='scope', by='距银河系最近的大型旋涡星系', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='仙女座星系 M31 是距银河系最近的大型旋涡星系，距离约 254 万光年，包含约一万亿颗恒星。它在夜空中肉眼可见，是肉眼能看到的最遥远天体之一，正以约 110 km/s 向银河系靠近。',
      f=['距离约 254 万光年', '包含约 1 万亿颗恒星', '约 40 亿年后与银河系合并'],
      fun='你现在看到的仙女座星光，出发时地球上还没有现代人类。',
      dEn='The Andromeda Galaxy (M31) is the nearest large spiral galaxy, ~2.54 million light-years away with about a trillion stars.',
      fEn=['~2.54 million ly away', 'About one trillion stars', 'Will merge with the Milky Way in ~4 billion years'],
      funEn='The light you see left Andromeda before modern humans existed on Earth.',
      ra=10.68, dec=41.27, dist_ly=2.54e6, src='NASA/ESA Hubble; Cepheid distance'),
 dict(id='observable_edge', n='可观测宇宙边界', en='Observable Universe Edge', cat='scope', by='宇宙微波背景 · 人类可观测极限', year=0,
      origin=('自然天体 · 全人类共享', 'Natural star · shared by humanity'),
      d='可观测宇宙是以地球为中心、光有足够时间到达我们的球形区域，共动半径约 465 亿光年（约 4.4×10²⁶ 米）。边界并非宇宙的「墙」，而是我们视线的极限——更远处的光还没有时间抵达。',
      f=['共动半径约 465 亿光年', '直径约 930 亿光年', '年龄 138 亿年，因宇宙膨胀而半径更大'],
      fun='宇宙的年龄只有 138 亿年，但可观测半径却有 465 亿光年——因为空间本身在膨胀。',
      dEn='The observable universe is a sphere centred on Earth with a comoving radius of ~46.5 billion light-years — the limit of what light has had time to reach us.',
      fEn=['Comoving radius ~46.5 billion ly', 'Diameter ~93 billion ly', '13.8 billion years old; expansion makes radius larger'],
      funEn='The universe is only 13.8 billion years old, yet the observable radius is 46.5 billion ly — because space itself expanded.',
      ra=0.0, dec=0.0, dist_ly=4.65e10, src='Planck 2018 cosmology; NASA'),
]

# ============================================================
# 星座：IAU 88 星座中精选的著名星座，真实 J2000 亮星坐标
# 每个 constellation 对象含 stars[] 与 lines[]（星点编号，从 0 起）
# ============================================================
CONSTELLATIONS = [
 dict(id='orion', n='猎户座', en='Orion', by='冬季星空最显著的星座', 
      desc='猎户座是冬夜最醒目的星座，象征猎人。三颗腰带星几乎等距排成一线，红色超巨星参宿四与蓝白色超巨星参宿七分列两肩与双足。',
      descEn='Orion the Hunter dominates winter skies. Three equally spaced belt stars line up, with red supergiant Betelgeuse and blue supergiant Rigel at his shoulders and feet.',
      fun='猎户座腰带三星在多个文化中被称作「三王星」「三星」，是识别冬夜星空的路标。',
      funEn='Orion\'s belt is a sky signpost known as the "Three Kings" in many cultures.',
      stars=[('参宿四 Betelgeuse',88.79,7.41,548),('参宿七 Rigel',78.63,-8.20,860),
             ('参宿一 Alnitak',85.19,-1.94,1260),('参宿二 Alnilam',84.05,-1.20,2000),
             ('参宿三 Mintaka',83.00,-0.30,1200),('参宿五 Bellatrix',81.28,6.35,250),
             ('参宿六 Saiph',86.94,-9.67,650)],
      lines=[[0,5],[5,4],[4,3],[3,2],[2,1],[1,6],[6,0],[2,3,4]]),
 dict(id='ursa_major', n='大熊座 · 北斗七星', en='Ursa Major · Big Dipper', by='北天指北的勺形星座',
      desc='大熊座的七颗亮星组成北斗七星，形如勺子。斗口两星（天枢、天璇）的连线延长约五倍即可找到北极星，是北半球最经典的认星方法。',
      descEn='The seven bright stars of Ursa Major form the Big Dipper. Extending the line through Dubhe and Merak five times finds Polaris — the classic way to locate north.',
      fun='北斗七星其实只是大熊座的一部分，整个大熊座有 20 多颗肉眼可见的星。',
      funEn='The Big Dipper is only part of Ursa Major, which has over 20 naked-eye stars.',
      stars=[('天枢 Dubhe',165.93,61.75,123),('天璇 Merak',165.46,56.38,79),
             ('天玑 Phecda',178.46,53.69,84),('天权 Megrez',183.86,57.03,81),
             ('玉衡 Alioth',193.51,55.96,83),('开阳 Mizar',200.98,54.93,83),
             ('摇光 Alkaid',206.89,49.31,104)],
      lines=[[0,1],[1,2],[2,3],[3,4],[4,5],[5,6]]),
 dict(id='cassiopeia', n='仙后座', en='Cassiopeia', by='W 形北天星座',
      desc='仙后座五颗亮星组成醒目的 W（或 M）形，与北斗七星隔北极星相望。它位于银河之中，周围有众多疏散星团。',
      descEn='Cassiopeia\'s five bright stars form a distinctive W (or M), opposite the Big Dipper across Polaris, set against the rich Milky Way.',
      fun='仙后座的 W 形可以帮助在北斗七星看不到时找到北极星。',
      funEn='Cassiopeia\'s W helps find Polaris when the Big Dipper is below the horizon.',
      stars=[('王良一 Caph',2.29,59.15,54),('王良四 Schedar',10.13,56.54,228),
             ('策 Gamma Cas',14.18,60.72,550),('阁道三 Ruchbah',21.45,60.24,99),
             ('阁道二 Segin',28.60,63.67,410)],
      lines=[[0,1],[1,2],[2,3],[3,4]]),
 dict(id='cygnus', n='天鹅座 · 北十字', en='Cygnus · Northern Cross', by='横跨银河的十字形星座',
      desc='天鹅座又称北十字，沿银河展开。天津四（Deneb）是它的尾部，也是已知最亮的恒星之一，距离约 2600 光年；十字中心是明亮的天津一。',
      descEn='Cygnus, the Northern Cross, lies along the Milky Way. Deneb marks the tail — one of the most luminous stars known, ~2,600 light-years away.',
      fun='天鹅座里有一个著名的「天鹅座 X-1」，是人类最早确认的黑洞候选体之一。',
      funEn='Cygnus hosts Cygnus X-1, one of the first confirmed black-hole candidates.',
      stars=[('天津四 Deneb',310.36,45.28,2600),('天津一 Sadr',305.56,40.26,1800),
             ('天津九 Gienah',311.55,33.97,72),('天津二 Delta Cyg',296.24,45.13,165),
             ('辇道增七 Albireo',292.68,27.96,430)],
      lines=[[0,1],[1,2],[1,3],[1,4]]),
 dict(id='lyra', n='天琴座', en='Lyra', by='织女星所在的小而明亮的星座',
      desc='天琴座虽小，却因织女星而著名。织女星是夏季大三角的一角，与下方的渐台二、渐台三构成小小的平行四边形。',
      descEn='Small but bright, Lyra is home to Vega, a corner of the Summer Triangle, with Sheliak and Sulafat forming a little parallelogram below it.',
      fun='织女星是人类第一颗拍摄到的太阳以外恒星（1850 年）。',
      funEn='Vega was the first star other than the Sun to be photographed, in 1850.',
      stars=[('织女星 Vega',279.23,38.78,25),('渐台二 Sheliak',282.52,33.36,960),
             ('渐台三 Sulafat',283.82,32.69,620),('渐台一 Delta Lyr',281.14,36.90,740)],
      lines=[[0,3],[3,1],[1,2],[2,0]]),
 dict(id='scorpius', n='天蝎座', en='Scorpius', by='夏日银河边的蝎形星座',
      desc='天蝎座是夏季南天最显著的星座之一，红色的心宿二（Antares）是它的心脏，蝎尾向南弯曲，尾端的尾宿八是明亮的蓝白色恒星。',
      descEn='Scorpius dominates southern summer skies. Red Antares marks its heart and the curving tail ends at blue-white Shaula.',
      fun='心宿二意为「火星的对手」，因其红色与火星相似而得名。',
      funEn='Antares means "rival of Mars", named for its similar reddish colour.',
      stars=[('心宿二 Antares',247.35,-26.43,550),('尾宿八 Shaula',263.40,-37.10,570),
             ('尾宿五 Sargas',264.33,-42.99,300),('房宿三 Dschubba',240.08,-22.62,400),
             ('房宿四 Graffias',241.36,-25.59,530)],
      lines=[[4,3],[3,0],[0,1],[1,2]]),
 dict(id='crux', n='南十字座', en='Crux', by='南天最小的星座 · 南半球指路标',
      desc='南十字座是 88 个星座中最小的一个，却因十字形而著名。它是南半球的重要导航标志，十字长轴延长约 4.5 倍可指向南天极。',
      descEn='Crux is the smallest of the 88 constellations but one of the most recognisable — a vital southern navigation signpost.',
      fun='南十字座出现在澳大利亚、新西兰、巴西等国的国旗上。',
      funEn='Crux appears on the flags of Australia, New Zealand, Brazil and others.',
      stars=[('十字架二 Acrux',186.65,-63.10,321),('十字架三 Mimosa',191.93,-59.69,280),
             ('十字架一 Gacrux',187.79,-57.11,88),('十字架四 Delta Cru',183.79,-58.75,345)],
      lines=[[0,2],[1,3]]),
 dict(id='leo', n='狮子座', en='Leo', by='春季黄道星座 · 镰刀形狮头',
      desc='狮子座是春季夜空的主角，轩辕十四（Regulus）位于「镰刀」形狮头下端，五帝座一标记尾部。它也是黄道十二星座之一。',
      descEn='Leo rules spring skies. Regulus sits at the base of the sickle-shaped mane, with Denebola marking the tail. It is a zodiac constellation.',
      fun='轩辕十四几乎正好位于黄道上，常被月亮和行星掩食。',
      funEn='Regulus lies almost exactly on the ecliptic and is often occulted by the Moon and planets.',
      stars=[('轩辕十四 Regulus',152.09,11.97,79),('五帝座一 Denebola',177.27,14.57,36),
             ('轩辕十二 Algieba',154.99,19.84,130),('轩辕九 Epsilon Leo',146.46,23.77,250)],
      lines=[[0,2],[2,3],[0,1]]),
 dict(id='gemini', n='双子座', en='Gemini', by='北河二 / 北河三双子星座',
      desc='双子座的北河二（Castor）与北河三（Pollux）是两颗明亮的「双子」，头部并排，身体向下延伸。它也是黄道十二星座之一。',
      descEn='Gemini\'s Castor and Pollux are the bright "twins", their heads side by side with bodies extending downward. It is a zodiac constellation.',
      fun='北河三（Pollux）是离太阳最近的橙巨星之一，已确认拥有行星。',
      funEn='Pollux is one of the nearest orange giants and has a confirmed planet.',
      stars=[('北河二 Castor',113.65,31.89,51),('北河三 Pollux',116.33,28.03,34),
             ('井宿三 Alhena',99.43,16.40,109),('井宿一 Tejat',95.74,22.51,380)],
      lines=[[0,1],[0,3],[1,2]]),
]

# ============================================================
# 合并：v4 对象 + 太阳系外天体 + 星座
# ============================================================
out = list(src)
for e in EXTRA:
    dist_m = e['dist_ly']*LY
    r = shellR(dist_m)
    x, y, z = ra_dec_xyz(e['ra'], e['dec'])
    zh, en = e['origin']
    out.append({
        'id': e['id'], 'n': e['n'], 'en': e['en'], 'cat': e['cat'],
        'by': e['by'], 'yr': '—', 'star': 1 if e['cat']=='star' else 0,
        'country': 'nature', 'year': 0,
        'd': e['d'], 'f': e['f'], 'fun': e['fun'],
        'dEn': e['dEn'], 'fEn': e['fEn'], 'funEn': e['funEn'],
        'phys': {'frame':'sky', 'dist_m':dist_m, 'dist_ly':e['dist_ly'],
                 'ra':e['ra'], 'dec':e['dec'], 'src':e['src']},
        'helio': {'hr':r, 'ha':e['ra'], 'hi':e['dec'],
                  'hx':x*r, 'hy':y*r, 'hz':z*r, 'parent':None},
        'sky': {'ra':e['ra'], 'dec':e['dec'], 'dist_ly':e['dist_ly'], 'shell':r},
        'origin': {'zh':zh, 'en':en},
    })

for c in CONSTELLATIONS:
    # 星座中心：亮星 RA/Dec 的球面平均方向；距离取亮星中位距离
    ras = [s[1] for s in c['stars']]; decs = [s[2] for s in c['stars']]
    dists = sorted([s[3] for s in c['stars']])
    med_ly = dists[len(dists)//2]
    ra_c = sum(ras)/len(ras); dec_c = sum(decs)/len(decs)
    r = shellR(med_ly*LY)
    x, y, z = ra_dec_xyz(ra_c, dec_c)
    stars = []
    for nm, ra, dec, dist_ly in c['stars']:
        # 每颗亮星的真实方向，投影到天球壳层（半径 0.90，略小于深空壳，便于连线）
        sx, sy, sz = ra_dec_xyz(ra, dec)
        stars.append({'n':nm, 'ra':ra, 'dec':dec, 'dist_ly':dist_ly,
                      'x':sx*0.90, 'y':sy*0.90, 'z':sz*0.90})
    out.append({
        'id': c['id'], 'n': c['n'], 'en': c['en'], 'cat': 'constellation',
        'by': c['by'], 'yr': '—', 'star': 0, 'country': 'nature', 'year': 0,
        'd': c['desc'], 'f': [f'包含 {len(stars)} 颗主要亮星', '亮星位置来自 J2000 赤经赤纬',
                              '星座连线依 IAU 标准图案'],
        'fun': c['fun'],
        'dEn': c['descEn'],
        'fEn': [f'{len(stars)} principal bright stars', 'Positions from J2000 RA/Dec',
                'Lines follow IAU constellation figures'],
        'funEn': c['funEn'],
        'phys': {'frame':'constellation', 'dist_m':med_ly*LY, 'dist_ly':med_ly,
                 'ra':ra_c, 'dec':dec_c, 'src':'SIMBAD / Yale BSC (J2000); IAU WGSN'},
        'helio': {'hr':r, 'ha':ra_c, 'hi':dec_c, 'hx':x*r, 'hy':y*r, 'hz':z*r, 'parent':None},
        'sky': {'ra':ra_c, 'dec':dec_c, 'dist_ly':med_ly, 'shell':r,
                'stars':stars, 'lines':c['lines']},
        'origin': {'zh':'自然天体 · 全人类共享', 'en':'Natural stars · shared by humanity'},
    })

assert len(out) == len(src) + len(EXTRA) + len(CONSTELLATIONS)
assert len({o['id'] for o in out}) == len(out)

# ============================================================
# 近地轨道坐标系（geo）：地球居中，按【真实轨道高度】对数压缩成同心轨道环，
# 轨道倾角决定环的倾斜角，方位角（真近点角）决定天体在环上的位置。
# 这样每个近地天体都有独立且可分辨的位置——不再像日心视图那样全部重叠在地球周围。
# 地面台站（ground）按真实经纬度落在地球表面。
# ============================================================
EARTH_R = 6371.0
ALT_MIN, ALT_MAX = 160.0, 36000.0
def geoOrbitR(alt_km):
    """真实轨道高度 → 归一化半径（对数压缩，保序）"""
    a = max(ALT_MIN, min(ALT_MAX, alt_km))
    t = (math.log10(a) - math.log10(ALT_MIN)) / (math.log10(ALT_MAX) - math.log10(ALT_MIN))
    return 0.16 + 0.74 * t

def latlon_xyz(lat_deg, lon_deg, r):
    la = math.radians(lat_deg); lo = math.radians(lon_deg)
    return (r*math.cos(la)*math.sin(lo), r*math.sin(la), r*math.cos(la)*math.cos(lo))

# 同轨道高度组内（相差 <3000 km）按黄金角均匀错开方位角，避免多个空间站挤在同一位置
_g1 = sorted([o for o in out if o.get('phys',{}).get('frame')=='geo'],
             key=lambda o: o.get('phys',{}).get('alt_km') or 400.0)
_clusters = []
for o in _g1:
    alt = o.get('phys',{}).get('alt_km') or 400.0
    if _clusters and abs(_clusters[-1][-1].get('phys',{}).get('alt_km',400)-alt) < 3000:
        _clusters[-1].append(o)
    else:
        _clusters.append([o])

for _cl in _clusters:
    n = len(_cl)
    for i, o in enumerate(_cl):
        # 黄金角展开 + 组内错开：同组内均匀分布在轨道面上
        arg = ((i * 137.507764) + i * 41.0) % 360.0
        o['_geo_arg'] = arg
        # 额外记录轨道面内的升交点赤经（RAAN），让不同倾角的轨道面在投影上错开
        o['_geo_raan'] = ((i * 137.507764) * 1.7 + 29.0) % 360.0

for o in out:
    p = o.get('phys', {})
    fr = p.get('frame')
    if fr not in ('geo', 'ground'):
        continue
    if fr == 'geo':
        alt = p.get('alt_km') or 400.0
        r = geoOrbitR(alt)
        inc = math.radians(p.get('inc') or 0.0)
        arg = o.get('_geo_arg', 0.0)
        raan = o.get('_geo_raan', 0.0)
        # 轨道面内定位：按真近点角 arg
        xo = r*math.cos(math.radians(arg)); yo = r*math.sin(math.radians(arg))
        # 轨道面倾角 inc（绕升交点方向倾斜）
        ci = math.cos(inc); si = math.sin(inc)
        y1 = yo*ci; z1 = yo*si
        # 再按升交点赤经 RAAN 绕地轴旋转整个轨道面
        cr = math.cos(math.radians(raan)); sr = math.sin(math.radians(raan))
        gx = xo*cr + z1*sr
        gz = -xo*sr + z1*cr
        gy = y1
        o['geo'] = {'r': r, 'alt_km': alt, 'inc': p.get('inc') or 0.0, 'arg': arg,
                    'raan': raan, 'x': gx, 'y': gy, 'z': gz}
    else:
        # 地面台站：按真实经纬度贴在地球表面
        lat = p.get('lat') or 0.0; lon = p.get('lon') or 0.0
        gx, gy, gz = latlon_xyz(lat, lon, 0.155)
        o['geo'] = {'r': 0.155, 'alt_km': 0, 'inc': 0.0, 'arg': 0.0,
                    'x': gx, 'y': gy, 'z': gz, 'lat': lat, 'lon': lon}
for o in out:
    o.pop('_geo_arg', None)
    o.pop('_geo_raan', None)

# ============================================================
# 日地 L2 轨道坐标系（l2）：原点 = 日地 L2 点。
# L2 点在地球背日面约 1.5×10⁶ km 处，是引力鞍点，航天器不能停在点上，
# 必须绕着它做大尺度盘旋（晕轨道 halo / 李萨如轨道 Lissajous）。
#
# 为什么必须单独开一套坐标系：
#   在日心视图里，这些望远镜全都落在同一个日心距 + 同一个方向上——
#   数据层完全重合，放大再多倍也分不开。因此这里为 L2 层建立独立坐标系：
#   原点取 L2 点，X 沿日地连线（+X 背离太阳，地球在 −X 侧 1.5 单位），
#   Y 在黄道面内垂直于日地连线，Z 指向黄道北极。
#   1 归一化单位 = 100 万 km，于是 25 万–83 万 km 的晕轨道张角刚好铺满画面。
#
# 轨道模型（相位角 t）：
#   halo / 平面 'yz'（韦布、罗曼）：主轴在垂直于日地连线的 Y–Z 平面，
#        X 为二倍频小分量（径向微幅进退）——真实的晕轨道即如此。
#   halo / 平面 'xz'（欧几里得）：主轴取 X–Z 平面，与韦布晕轨道近垂直，
#        二者的 L2 轨迹彼此分离、互不干扰（ESA: "well separated trajectories"）。
#   lissajous（盖亚）：三轴李萨如，沿日地线前后、黄道面上下起伏。
# ============================================================
L2_UNIT_KM = 1.0e6          # 1 归一化单位 = 100 万 km
L2_EARTH_X = -1.5           # 地球在 L2 坐标系中的位置（-1.5 × 100 万 km）

def l2_orbit_km(typ, plane, ax, ay, az, t):
    """轨道相位角 t（弧度）→ 相对 L2 点的三维偏移（km）"""
    if typ == 'lissajous':
        return (ax*math.cos(2*t), ay*math.cos(t), az*math.sin(3*t))
    if plane == 'xz':
        return (ax*math.cos(t), ay*math.cos(2*t), az*math.sin(t))
    return (ax*math.cos(2*t), ay*math.cos(t), az*math.sin(t))

_l2 = [o for o in out if o.get('phys', {}).get('frame') == 'l2']
for o in _l2:
    p = o['phys']
    ax, ay, az = p['ax_km'], p['ay_km'], p['az_km']
    typ, plane = p['orbit_type'], p['plane']
    X, Y, Z = l2_orbit_km(typ, plane, ax, ay, az, math.radians(p['phase_deg']))
    # 渲染器坐标约定：x–z 为水平面、y 为竖直（极轴）方向。
    # 因此把「径向 / 黄道切向 / 黄道北」映射为 渲染(x=径向, y=黄道北, z=黄道切向)。
    def _scene(rad, tan, nor):
        return (rad/L2_UNIT_KM, nor/L2_UNIT_KM, tan/L2_UNIT_KM)
    curve = []
    for k in range(181):
        t = 2*math.pi*k/180
        cR, cT, cN = l2_orbit_km(typ, plane, ax, ay, az, t)
        curve.append(_scene(cR, cT, cN))
    sx, sy, sz = _scene(X, Y, Z)
    o['l2'] = {'x': sx, 'y': sy, 'z': sz,
               'rad_km': X, 'tan_km': Y, 'nor_km': Z,
               'r': math.sqrt(X*X + Y*Y + Z*Z)/L2_UNIT_KM,
               'type': typ, 'plane': plane, 'period_d': p['period_d'],
               'ax_km': ax, 'ay_km': ay, 'az_km': az,
               'curve': curve, 'earth_x': L2_EARTH_X}

# L2 层必须彼此可分辨：任两天体的间距都不得小于 0.30 单位（= 30 万 km），
# 否则又会退回「数据层重叠、放大也分不开」的老问题。
for i in range(len(_l2)):
    for j in range(i+1, len(_l2)):
        a, b = _l2[i], _l2[j]
        d = math.dist((a['l2']['x'], a['l2']['y'], a['l2']['z']),
                      (b['l2']['x'], b['l2']['y'], b['l2']['z']))
        assert d > 0.30, (a['id'], b['id'], round(d, 4))
print('L2 layer:', [(o['id'], round(o['l2']['r'], 3)) for o in _l2])

p = ROOT/'data_v5.json'
json.dump(out, open(p,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('built', p.name, len(out), 'objects')
from collections import Counter
print('cats', Counter(o['cat'] for o in out))
print('frames', Counter(o['phys']['frame'] for o in out))
print('shell radii:')
for o in sorted([x for x in out if x['phys']['frame']=='sky'], key=lambda x:x['helio']['hr']):
    print(f"  {o['n']:<14} {o['phys']['dist_ly']:>12.3g} ly  r={o['helio']['hr']:.3f}")
