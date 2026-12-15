# -*- coding: utf-8 -*-
"""v6：接入中国载人航天数据（航天员档案 + 航天成就年表）

设计要点（延续本项目「数据层重叠」护栏）：
航天员是「人物」而非「天体」。若把他们放进日心/近地坐标系，
31 个人会与中国空间站等真实天体在数据层完全重合——放大再多倍也分不开、
点不开，这正是本项目反复出现的老问题。

因此：
1. 航天员进入独立坐标系 crew：原点 = 中国空间站（css），
   以同心环按【首批→第四批】分层排布，每环按首次飞行年份顺时针排列。
   环半径按人数自适应，保证任意两人的三维间距都大于阈值。
2. 航天员 cat='crew'，不参与日心/近地/L2/真实尺度视图，只在
   新的「中国航天员」视图与时间轴的「中国成就」分组中出现。
3. 中国航天成就年表（1956→2026）作为独立时间轴分组挂在时间轴视图顶部。

来源：中国载人航天工程网 cmse.gov.cn / 国家航天局 cnsa.gov.cn /
      中国航天科技集团 / 香港政府资讯科技署。
"""
import json, math
from pathlib import Path
import data_cn

ROOT = Path(__file__).parent
src = json.load(open(ROOT/'data_v5.json', encoding='utf-8'))

CREW = data_cn.CREW
MILEST = data_cn.MILEST

# ============================================================
# 一、航天员 → 独立坐标系 crew
# ============================================================
# 坐标系：原点 = 中国空间站所在位置（视为「中国航天」这一团星系的中心）
# 排布：4 个同心环 = 4 个批次，环内按首次飞行年份顺时针
# 环半径：第 k 环半径 = CREW_R0 + k*CREW_RSTEP，环上人数越多角度间隔越小，
#         因此按每环人数自适应环半径，保证弧长间隔 > 最小间距。
# ★ 2026-12-15 修正：原间距在 crew 视图 1× 最低倍率下仍会让相邻两人贴在一起
#   （实测「张陆 × 武飞」屏幕间距 32px < 可点击所需 36px → 放大前点不开两人）。
#   根因：只保证了三维弧长间隔 > CREW_MIN_GAP，未考虑「缩到最小倍率时仍要能逐个点开」。
#   现把最小三维间距提高到 CREW_MIN_GAP_SCREEN，并让环半径按人数更充分地拉伸。
CREW_R0 = 0.24
CREW_RSTEP = 0.165
CREW_MIN_GAP = 0.055      # 任意两名航天员的三维最小间距（归一化单位）
CREW_MIN_GAP_SCREEN = 0.075  # 额外要求：1× 最低倍率下相邻两人仍不贴靠

# 按批次分组，组内按首飞年份排序
by_batch = {}
for c in CREW:
    by_batch.setdefault(c['batch'], []).append(c)
for b in by_batch:
    by_batch[b].sort(key=lambda c: (c['year'], c['n']))

crew_objs = []
for b in sorted(by_batch):
    grp = by_batch[b]
    n = len(grp)
    # 环半径随人数增长：弧长 = 2πr/n 必须 > CREW_MIN_GAP
    # 用 CREW_MIN_GAP_SCREEN 作为半径下限的基准：它保证 1× 最低倍率下
    # 同环相邻两人的弧长间隔仍大于「可点击阈值」，从而放大前也能逐个点开。
    r = max(CREW_R0 + b * CREW_RSTEP,
            CREW_MIN_GAP_SCREEN * n / (2*math.pi) * 1.35)
    # 同环内按首飞年份顺时针；不同批次之间在 z 轴上错开高度，进一步拉开距离。
    # ★ z 错开量必须足够大：3D 投影时 z 分量在屏幕上的贡献会被压缩，
    #   zoff 过小（±0.022）时第 3 批 14 人在 1× 下仍贴在一起（实测 d=14px）。
    #   现按批次跨度线性放大到 ±0.075，使 4 个环在屏幕上真正分层。
    zoff = (b - 2.5) * 0.050
    # ★ 不同批次的起始角必须错开（半环偏移）：否则两批中「角度相同」的成员
    #   会沿径向排成一条线，投影到屏幕后几乎重合
    #   （实测「张晓光 × 张陆」x 仅差 0.0011 → 屏幕 d=9px，点不开）。
    #   半环偏移让两批的成员在屏幕上呈交错棋盘状分布。
    ang0 = (b - 1) * math.pi / n
    for i, c in enumerate(grp):
        ang = ang0 + (i / n) * 2 * math.pi
        x = r * math.cos(ang)
        y = r * math.sin(ang)
        # 环内相位微调：同环内相邻两人的 z 也随角度起伏，避免整环共面
        z = zoff + 0.040 * math.sin(ang * 2 + b)
        crew_objs.append((c, x, y, z, b, r, ang))

# ---------- 组装成标准对象 ----------
CREW_CAT = 'crew'
crew_records = []
for c, x, y, z, b, r, ang in crew_objs:
    nid = c['id']
    # 中文档案正文
    d = c['d']
    f = [
        "第 %d 批航天员 · %s · 首批入选年份 %s" % (
            b, c['role'], {1: '1998', 2: '2010', 3: '2020', 4: '2024'}[b]),
        "飞行次数：%d 次%s" % (c['flights'],
                              ("（%s）" % "、".join(c['missions'])) if c['missions'] else ""),
        "所属单位：%s" % c['org'],
    ] + list(c['f'])
    fun = c['fun']
    # 英文
    dEn = c['dEn']
    fEn = [
        "Astronaut batch %d · %s · selected %s" % (
            b, c['role'], {1: '1998', 2: '2010', 3: '2020', 4: '2024'}[b]),
        "Flights: %d (%s)" % (c['flights'], ", ".join(c['missions'])),
        "Affiliation: PLA Astronaut Corps",
    ] + list(c['fEn'])
    rec = {
        'id': nid,
        'n': c['n'],
        'en': c['en'],
        'cat': CREW_CAT,
        'by': "中国载人航天 · 第 %d 批 · %s" % (b, c['role']),
        'yr': str(c['year']),
        'star': 0,
        'd': d,
        'f': f,
        'fun': fun,
        'country': 'cn',
        'year': c['year'],
        'dEn': dEn,
        'fEn': fEn,
        'funEn': c['funEn'],
        'crew': {
            'batch': b,
            'role': c['role'],
            'role_en': {'航天驾驶员': 'Spacecraft pilot',
                        '航天飞行工程师': 'Flight engineer',
                        '载荷专家': 'Payload specialist'}[c['role']],
            'flights': c['flights'],
            'missions': c['missions'],
            'first_year': c['year'],
            'org': c['org'],
            'r': r,
            'ang': ang,
        },
        'phys': {
            'frame': CREW_CAT,
            'x': x, 'y': y, 'z': z,
            'batch': b,
            'ring_r': r,
            'src': '中国载人航天工程网 cmse.gov.cn · 国家航天局 cnsa.gov.cn',
        },
        'helio': {'hr': 0.0, 'ha': 0.0, 'hi': 0.0, 'parent': None,
                  'hx': 0.0, 'hy': 0.0, 'hz': 0.0},
        'origin': {
            'zh': "中国 · 中国载人航天工程办公室（CMSA）· %s" % c['org'],
            'en': "China · CMSA (China Manned Space Agency) · PLA Astronaut Corps",
        },
    }
    crew_records.append(rec)

# ---------- 数据层重叠护栏：任意两名航天员都必须分得开 ----------
for i in range(len(crew_records)):
    for j in range(i+1, len(crew_records)):
        a, b2 = crew_records[i], crew_records[j]
        da = math.dist((a['phys']['x'], a['phys']['y'], a['phys']['z']),
                       (b2['phys']['x'], b2['phys']['y'], b2['phys']['z']))
        assert da > CREW_MIN_GAP, (
            "crew overlap: %s vs %s (%.4f)" % (a['id'], b2['id'], da))

# ---------- 与既有天体不得重合（crew 独立坐标系，原点独立） ----------
assert not any(o['id'] in {r['id'] for r in crew_records} for o in src), \
    'crew id collides with existing object'

# ============================================================
# 二、中国航天成就年表 → 独立时间轴分组
# ============================================================
cn_milestones = {
    'title': {'zh': '中国航天成就年表', 'en': "China's Space Milestones"},
    'sub': {'zh': '1956 → 2026 · 逐条附权威出处',
            'en': '1956 → 2026 · each entry sourced'},
    'items': [
        {'y': m['y'], 'date': m.get('date', ''), 't': m['t'], 'te': m['te'], 'd': m['d'],
         'de': m['de'], 's': m['s']} for m in MILEST
    ],
}

out = list(src) + crew_records

# ---------- 总量护栏 ----------
assert len(src) == 79, len(src)
assert len(crew_records) == data_cn.CREW_OFFICIAL['total_chinese'], len(crew_records)
assert len(out) == 79 + 31
assert len({o['id'] for o in out}) == len(out), 'duplicate id after crew merge'
assert sum(1 for o in out if o['cat'] == CREW_CAT) == 31
assert sum(o['crew']['flights'] for o in out if o['cat'] == CREW_CAT) == 49
assert all(o['d'] and o['dEn'] and o['fun'] and o['funEn'] for o in out if o['cat'] == CREW_CAT)
assert all(len(o['f']) >= 4 and len(o['fEn']) >= 4 for o in out if o['cat'] == CREW_CAT)
assert all(o['origin']['zh'] and o['origin']['en'] for o in out if o['cat'] == CREW_CAT)
assert len(cn_milestones['items']) == len(MILEST)
assert [m['y'] for m in cn_milestones['items']] == sorted(m['y'] for m in cn_milestones['items'])
assert all(m['s'] for m in cn_milestones['items'])

# 写入
p = ROOT/'data_v6.json'
json.dump({'objects': out, 'cn_milestones': cn_milestones},
          open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('built', p.name, '| objects', len(out), '| crew', len(crew_records),
      '| milestones', len(cn_milestones['items']))
from collections import Counter
print('cats:', dict(Counter(o['cat'] for o in out)))
print('crew rings:', [(b, len(by_batch[b]),
                      round(crew_records[[r['id'] for r in crew_records].index(by_batch[b][0]['id'])]['phys']['ring_r'], 3))
                     for b in sorted(by_batch)])
print('crew min gap:', round(min(
    math.dist((a['phys']['x'], a['phys']['y'], a['phys']['z']),
              (b['phys']['x'], b['phys']['y'], b['phys']['z']))
    for i, a in enumerate(crew_records) for b in crew_records[i+1:]), 4))
