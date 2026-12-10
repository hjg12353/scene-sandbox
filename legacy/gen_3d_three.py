# -*- coding: utf-8 -*-
"""阶段9：Three.js 低模建筑生成器 → building_preview.html（单文件、离线可用）

读取 project.yaml，生成：
  - 实体 150mm 楼板（1F 货车坡道开洞，2F/3F 中庭开洞）
  - 外墙：南/东玻璃幕墙（带竖梃+横梁网格），北/西实体白墙；屋面平屋顶 + 1m 女儿墙
  - 功能分区实体内墙（2.8m，浅色）+ 门洞/玻璃门（南主入口 / 超市收银区出口 / 餐饮区入口 等）
  - 核心筒（卫生间/井道/楼梯/电梯）深灰实体盒
  - 环境光 + 平行光阴影、场地地坪
  - 左面板：楼层显隐 / 流线显隐 / 聚焦模式（隐墙剖视，含 X 射线垂直贯通）/ 标签 / 自动漫游
  - OrbitControls 鼠标交互
"""
import json
import pathlib
import sys

import yaml

BASE = pathlib.Path(__file__).resolve().parent
spec = yaml.safe_load((BASE / "project.yaml").read_text(encoding="utf-8"))

BAY = spec["project"]["grid"]["bay"] / 1000.0          # 8.4 m
NX = spec["project"]["grid"]["nx"]                      # 17
W = BAY * NX                                            # 142.8 m
Z = {"B1": -4.5, "1F": 0.0, "2F": 4.5, "3F": 9.0}
SLAB_T = 0.15


def zr(floor_key, zone_id):
    """从 YAML 取 zone / sub_zone 矩形（返回米）。"""
    fk = "floor_" + floor_key
    for z in spec[fk]["zones"]:
        if z["id"] == zone_id:
            s = z["grid_span"]
            return (s["x"][0] * BAY, s["x"][1] * BAY, s["y"][0] * BAY, s["y"][1] * BAY)
        for sub in (z.get("sub_zones") or []) + (z.get("halls") or []):
            if sub["id"] == zone_id:
                s = sub["grid_span"]
                return (s["x"][0] * BAY, s["x"][1] * BAY, s["y"][0] * BAY, s["y"][1] * BAY)
    raise KeyError(zone_id)


# ---------- 功能分区内墙（edges: S=y0 边 / N=y1 边 / W=x0 边 / E=x1 边；doors: [边, 起, 止, 玻璃门?]） ----------
ZONE_SPECS = [
    # ---------------- B1 ----------------
    dict(floor="B1", id="b1_parking_A", edges=["E", "N"],
         doors=[["E", 30, 36], ["N", 20, 23]]),
    dict(floor="B1", id="b1_parking_B", edges=["N"]),
    dict(floor="B1", id="b1_loading_dock", edges=["S", "E"], doors=[["S", 36, 39]]),
    dict(floor="B1", id="b1_cold_storage", edges=["S"], doors=[["S", 100, 103]]),
    dict(floor="B1", id="b1_equipment", edges=["E"], doors=[["E", 85, 88]]),
    # ---------------- 1F ----------------
    dict(floor="1F", id="f1_supermarket", edges=["S", "E"],
         doors=[["S", 52, 56], ["S", 62, 68, True], ["E", 94, 97]], tag="sm"),
    dict(floor="1F", id="sm_fresh_cold", edges=["S"], doors=[["S", 30, 33]], sub=True, tag="sm"),
    dict(floor="1F", id="sm_backroom", edges=["S"], doors=[["S", 70, 73]], sub=True, tag="sm"),
    dict(floor="1F", id="f1_tenant_shops", edges=["N", "E"], doors=[["N", 28, 31]]),
    # ---------------- 2F ----------------
    dict(floor="2F", id="f2_dining_north", edges=["S", "E"],
         doors=[["S", 44, 48, True], ["E", 96, 99]], tag="dining"),
    dict(floor="2F", id="dn_kitchen", edges=["S"], doors=[["S", 24, 27]], sub=True, tag="dining"),
    dict(floor="2F", id="f2_retail_service", edges=["S", "E"], doors=[["S", 76, 79]]),
    # ---------------- 3F（强制 L 型：西侧长条 + 北侧；东/南切开） ----------------
    dict(floor="3F", id="f3_fitness", edges=["E"],
         doors=[["E", 55.0, 58.0]]),
    dict(floor="3F", id="f3_reading_kids", edges=["S", "E"],
         doors=[["E", 69.0, 72.0]]),
    dict(floor="3F", id="f3_cinema", edges=["S", "W"],
         doors=[["W", 100.0, 106.0, True]]),
    dict(floor="3F", id="f3_esports", edges=["S", "N", "E"],
         doors=[["E", 94.0, 97.0, True]], tag="esports"),
    dict(floor="3F", id="h01", edges=["N"], doors=[["N", 8, 11]], sub=True, tag="esports"),
    dict(floor="3F", id="h02", edges=["N"], doors=[["N", 8, 11]], sub=True, tag="esports"),
    dict(floor="3F", id="h03", edges=["N"], doors=[["N", 8, 11]], sub=True, tag="esports"),
    dict(floor="3F", id="h04", edges=["N"], doors=[["N", 8, 11]], sub=True, tag="esports"),
]

zones_out = []
for zs in ZONE_SPECS:
    x0, x1, y0, y1 = zr(zs["floor"], zs["id"])
    zones_out.append(dict(
        id=zs["id"], floor=zs["floor"],
        x0=round(x0, 3), x1=round(x1, 3), y0=round(y0, 3), y1=round(y1, 3),
        edges=zs["edges"], doors=zs.get("doors") or [],
        sub=bool(zs.get("sub")), tag=zs.get("tag") or "other",
    ))

# ---------- 核心筒（深灰实体盒） ----------
cores = []


def core(cat, x0, x1, y0, y1, z0, z1):
    cores.append(dict(cat=cat, x0=round(x0, 3), x1=round(x1, 3),
                      y0=round(y0, 3), y1=round(y1, 3), z0=z0, z1=z1))


STAIR_CENTERS = [
    (4.2, 138.6), (63.0, 138.6), (79.8, 138.6), (138.6, 138.6),
    (4.2, 71.4), (138.6, 71.4),
    (4.2, 4.2), (63.0, 4.2), (79.8, 4.2), (138.6, 4.2),
]
for cx, cy in STAIR_CENTERS:
    z0 = 0.0 if (abs(cx - 79.8) < 1e-6 and abs(cy - 4.2) < 1e-6) else -4.5  # st_s2 仅 1F→3F
    core("stair", cx - 1.0, cx + 1.0, cy - 1.3, cy + 1.3, z0, 13.5)

for cx, cy in [(67.0, 67.0), (74.0, 67.0)]:
    core("pe", cx - 1.2, cx + 1.2, cy - 1.2, cy + 1.2, -4.5, 13.5)

va = spec.get("vertical_anchors") or {}
fx, fy = (va.get("freight_elevator") or {}).get("center_m") or [36.0, 126.0]
core("freight", fx - 1.5, fx + 1.5, fy - 1.5, fy + 1.5, -4.5, 13.5)

for r in spec.get("core_rooms") or []:
    s = r["grid_span"]
    x0, x1 = s["x"][0] * BAY, s["x"][1] * BAY
    y0, y1 = s["y"][0] * BAY, s["y"][1] * BAY
    kind, fk = r["kind"], r["floor"]
    if kind == "toilet":
        core("toilet", x0, x1, y0, y1, Z[fk], Z[fk] + 4.5)
    elif kind == "shaft":
        z1 = 14.15 if "exhaust" in r["id"] else 13.5
        core("shaft", x0, x1, y0, y1, Z[fk], z1)
    elif kind == "stair":
        core("stair", x0, x1, y0, y1, 0.0, 13.5)
    # exit_corridor 以地面色带表现（见 corridor 字段）

escalators = [
    dict(x0=61.0, x1=63.4, ybot=76.0, ytop=68.0, zbot=0.08, ztop=4.58),
    dict(x0=77.0, x1=79.4, ybot=76.0, ytop=68.0, zbot=4.58, ztop=9.08),
]


def pt_in_rects(x, y, rects, eps=1e-6):
    for r in rects:
        if r[0] - eps <= x <= r[1] + eps and r[2] - eps <= y <= r[3] + eps:
            return True
    return False


def in_rect(x, y, r, eps=1e-6):
    return r[0] - eps <= x <= r[1] + eps and r[2] - eps <= y <= r[3] + eps


def union_edges(rects):
    """轴对齐矩形并集的外轮廓边：('h', x0, x1, y) 或 ('v', y0, y1, x)。

    先在所有矩形的边界坐标处切分，再逐段判断外侧中点是否仍被覆盖。
    这样相邻/共边的两块楼板不会被误判成“外轮廓”，也不会在接缝处
    生成一道把动线切断的内墙。
    """
    xs = sorted({r[0] for r in rects} | {r[1] for r in rects})
    ys = sorted({r[2] for r in rects} | {r[3] for r in rects})
    edges = set()
    for x0, x1, y0, y1 in rects:
        for a, b in zip(xs, xs[1:]):
            lo, hi = max(a, x0), min(b, x1)
            if hi - lo < 1e-6:
                continue
            mid = (lo + hi) * 0.5
            if not pt_in_rects(mid, y0 - 0.08, rects):
                edges.add(("h", round(lo, 3), round(hi, 3), round(y0, 3)))
            if not pt_in_rects(mid, y1 + 0.08, rects):
                edges.add(("h", round(lo, 3), round(hi, 3), round(y1, 3)))
        for a, b in zip(ys, ys[1:]):
            lo, hi = max(a, y0), min(b, y1)
            if hi - lo < 1e-6:
                continue
            mid = (lo + hi) * 0.5
            if not pt_in_rects(x0 - 0.08, mid, rects):
                edges.add(("v", round(lo, 3), round(hi, 3), round(x0, 3)))
            if not pt_in_rects(x1 + 0.08, mid, rects):
                edges.add(("v", round(lo, 3), round(hi, 3), round(x1, 3)))
    return sorted(edges)


def subtract_rects(base, cut):
    """base 矩形并集减去 cut 矩形并集，返回互不重叠的矩形列表。"""
    out = []
    for r in base:
        pieces = [list(r)]
        for c in cut:
            nxt = []
            for p in pieces:
                px0, px1, py0, py1 = p
                cx0, cx1, cy0, cy1 = c
                if (cx1 <= px0 + 1e-9 or cx0 >= px1 - 1e-9
                        or cy1 <= py0 + 1e-9 or cy0 >= py1 - 1e-9):
                    nxt.append(p)
                    continue
                if px0 < cx0:
                    nxt.append([px0, min(cx0, px1), py0, py1])
                if px1 > cx1:
                    nxt.append([max(cx1, px0), px1, py0, py1])
                if py0 < cy0:
                    nxt.append([max(px0, cx0), min(px1, cx1), py0, min(cy0, py1)])
                if py1 > cy1:
                    nxt.append([max(px0, cx0), min(px1, cx1), max(cy1, py0), py1])
            pieces = nxt
        out.extend(pieces)
    return [[round(p[0], 3), round(p[1], 3), round(p[2], 3), round(p[3], 3)]
            for p in out if p[1] - p[0] > 1e-6 and p[3] - p[2] > 1e-6]


def edge_outward(kind, a0, a1, p, rects):
    """外轮廓边朝外一侧的测试点（用于区分中庭边 / 后退屋面边）。"""
    if kind == "h":
        south = pt_in_rects((a0 + a1) * 0.5, p + 0.08, rects)
        return ((a0 + a1) * 0.5, p - 0.08 if south else p + 0.08)
    west = pt_in_rects(p + 0.08, (a0 + a1) * 0.5, rects)
    return (p - 0.08 if west else p + 0.08, (a0 + a1) * 0.5)


def parapet_edges(roof_rects, higher_rects):
    """只保留真正临空的屋面边：贴着更高楼层外墙的边不生成女儿墙。"""
    keep = []
    for kind, a0, a1, p in union_edges(roof_rects):
        ox, oy = edge_outward(kind, a0, a1, p, roof_rects)
        if pt_in_rects(ox, oy, higher_rects):
            continue
        keep.append((kind, a0, a1, p))
    return keep


def atrium_rails(rects, z0, z1, atrium, h_gaps=()):
    """中庭边 1.1m 玻璃栏板；h_gaps 用于给扶梯落地点留缺口。"""
    out = []
    for kind, a0, a1, p in union_edges(rects):
        ox, oy = edge_outward(kind, a0, a1, p, rects)
        if not in_rect(ox, oy, atrium):
            continue
        if kind == "h":
            segs = [(a0, a1)]
            for g0, g1, gy in h_gaps:
                if abs(p - gy) > 0.2:
                    continue
                nxt = []
                for s0, s1 in segs:
                    if g1 <= s0 or g0 >= s1:
                        nxt.append((s0, s1))
                    else:
                        if s0 < g0:
                            nxt.append((s0, g0))
                        if g1 < s1:
                            nxt.append((g1, s1))
                segs = nxt
            for s0, s1 in segs:
                if s1 - s0 > 0.05:
                    out.append([s0, s1, p - 0.03, p + 0.03, z0, z1])
        else:
            out.append([p - 0.03, p + 0.03, a0, a1, z0, z1])
    return out


def poly_edges(poly):
    """多边形（米）拆成水平/垂直边，供女儿墙使用。"""
    out = []
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        if abs(y1 - y0) < 1e-6:
            out.append(("h", min(x0, x1), max(x0, x1), y0))
        elif abs(x1 - x0) < 1e-6:
            out.append(("v", min(y0, y1), max(y0, y1), x0))
    return out


def parapet_from_edges(edges, z0, z1, t=0.18):
    out = []
    for e in edges:
        if e[0] == "h":
            _, x0, x1, y = e
            out.append([x0, x1, y - t * 0.5, y + t * 0.5, z0, z1])
        else:
            _, y0, y1, x = e
            out.append([x - t * 0.5, x + t * 0.5, y0, y1, z0, z1])
    return out


def facades_from_rects(rects, z0, z1, atrium=None):
    """南/东 = 玻璃，北/西 = 白墙；中庭边留空，由玻璃栏板处理。"""
    fac = []
    for kind, a0, a1, p in union_edges(rects):
        ox, oy = edge_outward(kind, a0, a1, p, rects)
        if atrium and in_rect(ox, oy, atrium):
            continue
        if kind == "h":
            # 边在矩形南侧还是北侧：看边内侧
            south = pt_in_rects((a0 + a1) * 0.5, p + 0.08, rects)
            fac.append(dict(side="S" if south else "N", x0=a0, x1=a1, y=p, z0=z0, z1=z1,
                            kind="glass" if south else "white"))
        else:
            west = pt_in_rects(p + 0.08, (a0 + a1) * 0.5, rects)
            fac.append(dict(side="W" if west else "E", y0=a0, y1=a1, x=p, z0=z0, z1=z1,
                            kind="glass" if not west else "white"))
    return fac


# ---------- 退台轮廓（阶段11.1：强制 L 型 + +9000 的 2F 大屋顶） ----------
ATRIUM = [50.4, 109.2, 58.8, 84.0]
# 3F 强制 L 型外轮廓：只保留西侧+北侧；东南角整块切开
# (0,50.4)-(84,50.4)-(84,117.6)-(67.2,117.6)-(67.2,142.8)-(0,142.8)
SHAPE_3F = [
    [0.0, 50.4], [84.0, 50.4], [84.0, 58.8],
    [50.4, 58.8], [50.4, 84.0], [84.0, 84.0],
    [84.0, 117.6], [67.2, 117.6], [67.2, 142.8], [0.0, 142.8],
]
FP_3F_OUTER = [
    [0.0, 84.0, 50.4, 117.6],     # L 型下段
    [0.0, 67.2, 117.6, 142.8],    # L 型北段
]
# 3F 实体板（供柱/墙/栏杆判断）：L 型外轮廓 - 中庭缺口 + 3F 扶梯平台
FP_3F = [
    [0.0, 50.4, 50.4, 142.8],     # 西侧长条
    [50.4, 84.0, 50.4, 58.8],     # 南侧主动线（扶梯落地）
    [50.4, 84.0, 84.0, 117.6],    # 影院
    [50.4, 67.2, 117.6, 142.8],   # L 型北段东侧
    [74.0, 80.0, 58.8, 68.0],     # 3F 扶梯到达平台（跨中庭）
]
# 2F 实体板（承托 3F + 2F 餐饮/零售）
FP_2F = [
    [0.0, 50.4, 84.0, 142.8],     # 餐饮 2964㎡
    [50.4, 109.2, 109.2, 142.8],  # 零售 1976㎡
    [0.0, 36.6, 50.4, 84.0],      # 西侧 2F 环廊
    [36.6, 82.0, 55.8, 58.8],     # 南侧 2F 环廊
    [60.0, 64.0, 58.8, 68.0],     # 2F 扶梯平台（1F→2F 上端）
    [74.0, 80.0, 76.0, 84.0],     # 2F 扶梯平台（2F→3F 下端）
    [36.6, 50.4, 58.8, 84.0],     # 卫生间/连接段
    [50.4, 92.4, 84.0, 109.2],    # 中庭北侧公共环廊
]
# 2F 大屋顶（+9000，厚 0.2）：整块 142.8 方盘减去 3F L 型与中庭东段
FP_ROOF2 = subtract_rects(
    [[0.0, W, 0.0, W]],
    FP_3F_OUTER + [[84.0, 109.2, 58.8, 84.0]],
)
# 1F 屋面（+4500）：这块现在作为 2F 的完整楼面（2F 板 + 1F 屋面 = 整层）
FP_ROOF1 = subtract_rects(
    [[0.0, W, 0.0, W]],
    FP_2F + [ATRIUM, [30.0, 40.0, 124.0, 142.8]],
)

# 3F 退台后，切掉区域内的楼梯/电梯/井道不再升到 13.5m，按所在楼板封顶
for c in cores:
    cx, cy = (c["x0"] + c["x1"]) * 0.5, (c["y0"] + c["y1"]) * 0.5
    if c["z1"] > 9.0 and not pt_in_rects(cx, cy, FP_3F):
        c["z1"] = 9.0 if pt_in_rects(cx, cy, FP_2F) else 4.5

# 2F 屋顶设施（+9.0）：花园/空调外机/光伏板，放在南侧与东侧大屋面
import random
_rnd = random.Random(11)
roofItems = []
_ROOF_ZONES = [
    [8.0, 135.0, 8.0, 44.0],      # 南侧大屋面
    [88.0, 135.0, 88.0, 135.0],   # 中庭北侧
    [112.0, 135.0, 52.0, 135.0],  # 东侧
    [70.0, 82.0, 120.0, 138.0],   # 东北角
    [88.0, 108.0, 52.0, 56.0],    # 中庭南侧窄条
]
_ROOF_TYPES = [("garden", 0x7fb069, 1.2), ("ac", 0xb9bdc1, 0.8), ("pv", 0x3f6fb5, 0.25)]
for zx0, zx1, zy0, zy1 in _ROOF_ZONES:
    for _ in range(7):
        w = _rnd.uniform(1.8, 4.2)
        h = _rnd.uniform(1.8, 4.2)
        x0 = _rnd.uniform(zx0, zx1 - w)
        y0 = _rnd.uniform(zy0, zy1 - h)
        corners = [(x0, y0), (x0 + w, y0), (x0, y0 + h), (x0 + w, y0 + h)]
        if not all(pt_in_rects(px, py, FP_ROOF2) for px, py in corners):
            continue
        typ, col, hh = _rnd.choice(_ROOF_TYPES)
        roofItems.append(dict(t=typ, x0=round(x0, 2), x1=round(x0 + w, 2),
                              y0=round(y0, 2), y1=round(y0 + h, 2),
                              z0=9.0, z1=round(9.0 + hh, 2), c=col))

facades = []
# 1F 满铺：北墙货车洞口单独切开
facades.append(dict(side="S", x0=0.0, x1=W, y=0.06, z0=0.15, z1=4.5, kind="glass"))
facades.append(dict(side="E", y0=0.0, y1=W, x=W - 0.06, z0=0.15, z1=4.5, kind="glass"))
facades.append(dict(side="W", y0=0.0, y1=W, x=0.18, z0=0.0, z1=4.5, kind="white"))
facades.append(dict(side="N", x0=0.0, x1=30.0, y=W - 0.18, z0=0.0, z1=4.5, kind="white"))
facades.append(dict(side="N", x0=40.0, x1=W, y=W - 0.18, z0=0.0, z1=4.5, kind="white"))
facades.append(dict(side="N", x0=30.0, x1=40.0, y=W - 0.18, z0=4.35, z1=4.5, kind="white"))
# 2F 整层：南/东玻璃，北/西白墙（+9000 大屋顶下的完整一层）
facades.append(dict(side="S", x0=0.0, x1=W, y=0.06, z0=4.5, z1=9.0, kind="glass"))
facades.append(dict(side="E", y0=0.0, y1=W, x=W - 0.06, z0=4.5, z1=9.0, kind="glass"))
facades.append(dict(side="W", y0=0.0, y1=W, x=0.18, z0=4.5, z1=9.0, kind="white"))
facades.append(dict(side="N", x0=0.0, x1=W, y=W - 0.18, z0=4.5, z1=9.0, kind="white"))
# 3F 只沿 L 型外轮廓生成，中庭边留空做栏板
facades.extend(facades_from_rects(FP_3F, 9.0, 13.35, atrium=ATRIUM))

parapets = (
    [{"fl": "roof2", "b": b} for b in parapet_from_edges(parapet_edges(FP_ROOF2, FP_3F), 9.0, 10.2)]
    + [{"fl": "roof", "b": b} for b in parapet_from_edges(poly_edges(SHAPE_3F), 13.5, 14.5)]
)
# 2F/3F 中庭栏板（扶梯口留缺）
rails = []
def _rail_h(x0, x1, y, z0, z1):
    rails.append([x0, x1, y - 0.03, y + 0.03, z0, z1])
def _rail_v(y0, y1, x, z0, z1):
    rails.append([x - 0.03, x + 0.03, y0, y1, z0, z1])
# 2F 中庭四周
_rail_h(50.4, 60.0, 58.8, 4.5, 5.6)
_rail_h(64.0, 109.2, 58.8, 4.5, 5.6)
_rail_h(50.4, 74.0, 84.0, 4.5, 5.6)
_rail_h(80.0, 109.2, 84.0, 4.5, 5.6)
_rail_v(58.8, 84.0, 50.4, 4.5, 5.6)
_rail_v(58.8, 84.0, 109.2, 4.5, 5.6)
# 2F 扶梯平台 A（1F→2F 上端）
_rail_v(58.8, 68.0, 60.0, 4.5, 5.6)
_rail_v(58.8, 68.0, 64.0, 4.5, 5.6)
_rail_h(60.0, 61.0, 68.0, 4.5, 5.6)
_rail_h(63.4, 64.0, 68.0, 4.5, 5.6)
# 2F 扶梯平台 B（2F→3F 下端）
_rail_v(76.0, 84.0, 74.0, 4.5, 5.6)
_rail_v(76.0, 84.0, 80.0, 4.5, 5.6)
_rail_h(74.0, 77.0, 76.0, 4.5, 5.6)
_rail_h(79.4, 80.0, 76.0, 4.5, 5.6)
# 3F 中庭缺口三边
_rail_h(50.4, 74.0, 58.8, 9.0, 10.1)
_rail_h(80.0, 84.0, 58.8, 9.0, 10.1)
_rail_h(50.4, 84.0, 84.0, 9.0, 10.1)
_rail_v(58.8, 84.0, 50.4, 9.0, 10.1)
# 3F 扶梯平台 C（2F→3F 上端）
_rail_v(58.8, 68.0, 74.0, 9.0, 10.1)
_rail_v(58.8, 68.0, 80.0, 9.0, 10.1)
_rail_h(74.0, 77.0, 68.0, 9.0, 10.1)
_rail_h(79.4, 80.0, 68.0, 9.0, 10.1)

# ---------- 楼板 ----------
slabs = [
    dict(fl="B1", top=-4.5, full=True, holes=[]),
    dict(fl="1F", top=0.0, full=True, holes=[[30.0, 40.0, 124.0, 142.8]]),
    dict(fl="2F", top=4.5, rects=FP_2F),
    dict(fl="3F", top=9.0, shape=SHAPE_3F, t=0.15),
    dict(fl="3F", top=9.0, rects=[[74.0, 80.0, 58.8, 68.0]], t=0.15),
    dict(fl="roof", top=13.5, shape=SHAPE_3F, t=0.15),
    dict(fl="roof2", top=9.0, rects=FP_ROOF2, t=0.2),
    dict(fl="roof1", top=4.5, rects=FP_ROOF1),
]

# 3F 主动线两侧餐饮外摆 / 休息色块（小体量，不占房间）
patches = [
    # 南侧主动线（中庭栏板一侧）
    dict(fl="3F", t="餐饮外摆", x0=52.0, x1=60.0, y0=57.6, y1=58.8, z=9.02, c=0xe8b86d),
    dict(fl="3F", t="休息区", x0=62.0, x1=70.0, y0=57.6, y1=58.8, z=9.02, c=0xc5d5c0),
    dict(fl="3F", t="餐饮外摆", x0=72.0, x1=78.0, y0=57.6, y1=58.8, z=9.02, c=0xe8b86d),
    # 西侧长条（健身/阅读东侧环廊）
    dict(fl="3F", t="休息区", x0=36.0, x1=44.0, y0=60.0, y1=66.0, z=9.02, c=0xc5d5c0),
    dict(fl="3F", t="餐饮外摆", x0=36.0, x1=44.0, y0=74.0, y1=80.0, z=9.02, c=0xe8b86d),
    # 北侧 L 型北段
    dict(fl="3F", t="餐饮外摆", x0=4.0, x1=12.0, y0=124.0, y1=131.0, z=9.02, c=0xe8b86d),
    dict(fl="3F", t="休息区", x0=16.0, x1=24.0, y0=124.0, y1=131.0, z=9.02, c=0xc5d5c0),
    dict(fl="3F", t="餐饮外摆", x0=40.0, x1=48.0, y0=124.0, y1=131.0, z=9.02, c=0xe8b86d),
    dict(fl="3F", t="休息区", x0=56.0, x1=64.0, y0=124.0, y1=131.0, z=9.02, c=0xc5d5c0),
]

# ---------- 流线 ----------
flows = {"pax": [], "goods": [], "vehicle": []}
FLOW_KEY = {"fp_passenger": "pax", "fp_goods": "goods", "fp_vehicle": "vehicle"}
for fp in spec.get("flow_paths") or []:
    if "corridors_m" not in fp:
        continue
    key = FLOW_KEY.get(fp["id"])
    if not key:
        continue
    for c in fp["corridors_m"]:
        lv, r = c["level"], c["rect"]
        x0, x1 = float(r["x"][0]), float(r["x"][1])
        y0, y1 = float(r["y"][0]), float(r["y"][1])
        if isinstance(lv, (int, float)):
            flows[key].append(dict(t="flat", x0=x0, x1=x1, y0=y0, y1=y1, z=float(lv)))
        else:
            a, b = [float(s) for s in str(lv).replace("->", "→").split("→")]
            if min(x1 - x0, y1 - y0) <= 3.0:
                flows[key].append(dict(t="vert", x0=x0, x1=x1, y0=y0, y1=y1,
                                       z0=min(a, b), z1=max(a, b)))
            else:  # 沿 y 向放坡
                flows[key].append(dict(t="slope", x0=x0, x1=x1, y0=y0, y1=y1,
                                       z0=b, z1=a))  # z 在 y0 处 = b？数据为北高南低
                flows[key][-1]["zy0"] = b
                flows[key][-1]["zy1"] = a

# 修正：货流下坡段 level "0.08→-4.42"，y124 处 -4.42，y142.8 处 0.08
for f in flows["goods"]:
    if f["t"] == "slope":
        f["zy0"] = -4.42   # y0=124（靠内）
        f["zy1"] = 0.08    # y1=142.8（临街）

# ---------- 标签 ----------
labels = [
    dict(t="超市卖场 5000㎡", fl="1F", x=42.0, y=98.0, z=3.1, s=1.0),
    dict(t="生鲜冷链区", fl="1F", x=31.5, y=134.4, z=3.1, s=0.8),
    dict(t="收银区", fl="1F", x=64.1, y=87.8, z=3.1, s=0.75),
    dict(t="中庭", fl="1F", x=79.8, y=71.4, z=3.3, s=0.8),
    dict(t="餐饮区 2964㎡", fl="2F", x=25.2, y=96.0, z=7.6, s=0.95),
    dict(t="后厨区", fl="2F", x=25.2, y=130.5, z=7.6, s=0.8),
    dict(t="健身 423㎡", fl="3F", x=16.8, y=56.7, z=12.0, s=0.8),
    dict(t="阅读/儿童 564㎡", fl="3F", x=16.8, y=71.4, z=12.0, s=0.8),
    dict(t="影院 1129㎡", fl="3F", x=67.2, y=100.8, z=12.2, s=0.9),
    dict(t="电竞区 847㎡", fl="3F", x=12.6, y=100.8, z=12.2, s=0.9),
    dict(t="3F 主动线", fl="3F", x=60.0, y=54.6, z=11.4, s=0.75),
    dict(t="南主入口", fl="site", x=71.4, y=-7.0, z=7.0, s=0.9),
    dict(t="货梯（B1卸货⇄2F后厨）", fl="v", x=36.0, y=126.0, z=10.2, s=0.85),
    dict(t="排烟井-北", fl="v", x=45.0, y=142.0, z=10.2, s=0.7),
    dict(t="排烟井-西", fl="v", x=2.8, y=103.15, z=10.2, s=0.7),
    dict(t="B1 卸货区", fl="B1", x=42.0, y=126.0, z=-1.0, s=0.9),
]

DATA = dict(
    W=W, BAY=BAY,
    floorZ=Z,
    slabs=slabs,
    zones=zones_out,
    cores=cores,
    escalators=escalators,
    columns=dict(n=NX + 1, spacing=BAY, segs=[[-4.5, 0.0], [0.0, 4.5], [4.5, 9.0], [9.0, 13.5]],
                 fp2=FP_2F, fp3=FP_3F),
    flows=flows,
    labels=labels,
    patches=patches,
    facades=facades,
    parapets=parapets,
    rails=rails,
    roofItems=roofItems,
    version="阶段11.1 · 3F 强制 L 型退台",
    footprints=dict(f2=FP_2F, f3=FP_3F),
    entry=dict(doorX0=66.0, doorX1=76.0,
               canopy=[62.4, 79.6, -3.6, 1.8, 5.2, 5.5]),
    eastExit=dict(y0=84.0, y1=92.4),
    rampN=dict(x0=30.0, x1=40.0, y0=124.0, y1=142.8, zLow=-4.42, zHigh=0.08),
    rampE=dict(x0=142.8, x1=150.4, y0=56.0, y1=66.0, zLow=-4.42, zHigh=0.08),
    yard=[4.0, 92.0, 142.8, 158.0],
    plaza=[40.0, 100.0, -14.0, 0.0],
    roofEq=[[12.0, 22.0, 124.0, 132.0, 13.5, 14.6],
            [40.0, 52.0, 95.0, 103.0, 13.5, 14.2],
            [60.0, 70.0, 95.0, 103.0, 13.5, 14.3]],
    corridor=dict(x0=92.4, x1=142.8, y0=84.0, y1=92.4, floor="1F"),
    atriumRect=[50.4, 109.2, 58.8, 84.0],
)

# =====================================================================
APP_JS = r"""
(function () {
'use strict';
var D = window.__BP_DATA__;
var W = D.W;
var state = { floor: 'all', focus: 'all', flows: true, labels: true };
var touring = false, tourAbort = false;

/* ---------- 渲染器 / 场景 / 相机 ---------- */
var scene = new THREE.Scene();
var BG = new THREE.Color(0xe9f1f8).convertSRGBToLinear();
scene.background = BG;
scene.fog = new THREE.Fog(BG, 460, 1200);

var camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.3, 3000);
camera.up.set(0, 0, 1);
camera.position.set(185, -155, 105);

var renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
document.getElementById('view').appendChild(renderer.domElement);

var controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(72, 68, 4);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minPolarAngle = 0.03;
controls.minDistance = 4;
controls.maxDistance = 900;
controls.update();

/* ---------- 灯光（西南主光，阴影投向可见区） ---------- */
scene.add(new THREE.HemisphereLight(0xdcecff, 0xb9c2ae, 0.28));
scene.add(new THREE.AmbientLight(0xffffff, 0.08));
var sun = new THREE.DirectionalLight(0xfff1dd, 0.95);
sun.position.set(-190, -40, 230);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -175; sun.shadow.camera.right = 175;
sun.shadow.camera.top = 175; sun.shadow.camera.bottom = -175;
sun.shadow.camera.near = 40; sun.shadow.camera.far = 800;
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.3;
sun.target.position.set(71.4, 71.4, 0);
scene.add(sun); scene.add(sun.target);
var fill = new THREE.DirectionalLight(0xdbe7ff, 0.08);
fill.position.set(240, 170, 130);
fill.target.position.set(71.4, 71.4, 0);
scene.add(fill); scene.add(fill.target);

/* ---------- 材质 ---------- */
function std(c, r) {
  return new THREE.MeshStandardMaterial({ color: c, roughness: r === undefined ? 0.9 : r, metalness: 0.02 });
}
var MAT = {
  whiteWall: std(0xf7f3ea, 0.9),
  retaining: std(0xb4b1aa, 0.95),
  slab: std(0xc7c9cb, 0.95),
  roofSlab: std(0xc9ccce, 0.95),
  ground: std(0xc7d3ab, 1.0),
  yard: std(0xe5dcc6, 1.0),
  plaza: std(0xded6c2, 1.0),
  column: std(0xa8acb1, 0.85),
  stair: std(0x4b5a63, 0.85),
  pe: std(0x4f6d86, 0.7),
  freight: std(0x3c5545, 0.85),
  shaft: std(0x414447, 0.85),
  toilet: std(0x585c60, 0.9),
  roofEq: std(0xb9bdc1, 0.85),
  mullion: std(0xf0f1f2, 0.6),
  frame: std(0x4a4f55, 0.6),
  corridor: std(0xcfe3c2, 0.95),
  ramp: std(0x9aa0a5, 0.95),
  canopy: std(0xf2eee6, 0.8),
  zoneWall: std(0xefe9dc, 0.9)
};
var glassMat = new THREE.MeshPhysicalMaterial({
  color: 0x9cc9ea, transparent: true, opacity: 0.30, roughness: 0.15,
  metalness: 0.05, side: THREE.DoubleSide, depthWrite: false
});
var doorGlassMat = new THREE.MeshPhysicalMaterial({
  color: 0x8fc3e6, transparent: true, opacity: 0.42, roughness: 0.1,
  metalness: 0.05, side: THREE.DoubleSide
});
var escMat = new THREE.MeshPhysicalMaterial({
  color: 0x8fd0ef, transparent: true, opacity: 0.55, roughness: 0.25,
  metalness: 0.05, side: THREE.DoubleSide
});
var flowMats = {
  pax: new THREE.MeshBasicMaterial({ color: 0x1e88e5, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false }),
  goods: new THREE.MeshBasicMaterial({ color: 0xf57c00, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }),
  vehicle: new THREE.MeshBasicMaterial({ color: 0x757575, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false })
};
// r128：outputEncoding=sRGB 时，材质色需从 sRGB 转到线性空间，否则整体发白
(function () {
  var mats = [MAT.whiteWall, MAT.retaining, MAT.slab, MAT.roofSlab, MAT.ground, MAT.yard,
    MAT.plaza, MAT.column, MAT.stair, MAT.pe, MAT.freight, MAT.shaft, MAT.toilet,
    MAT.roofEq, MAT.mullion, MAT.frame, MAT.corridor, MAT.ramp, MAT.canopy, MAT.zoneWall,
    glassMat, doorGlassMat, escMat, flowMats.pax, flowMats.goods, flowMats.vehicle];
  mats.forEach(function (m) { if (m.color) m.color.convertSRGBToLinear(); });
})();

/* ---------- 组 ---------- */
var gRoot = new THREE.Group();
var gSlabs = new THREE.Group(), gShell = new THREE.Group(), gZones = new THREE.Group(),
    gCores = new THREE.Group(), gRoof = new THREE.Group(), gCols = new THREE.Group(),
    gFlows = new THREE.Group(), gLabels = new THREE.Group(), gSite = new THREE.Group();
gRoot.add(gSlabs, gShell, gZones, gCores, gRoof, gCols, gFlows, gLabels, gSite);
scene.add(gRoot);

function box(x0, x1, y0, y1, z0, z1, mat, noShadow) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) {
    x1 = x0 + Math.max(x1 - x0, 1e-3); y1 = y0 + Math.max(y1 - y0, 1e-3); z1 = z0 + Math.max(z1 - z0, 1e-3);
  }
  var m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  if (!noShadow) { m.castShadow = true; m.receiveShadow = true; }
  return m;
}

/* ---------- 场地（带开挖洞口的地坪 + 货车场 + 入口广场 + 坡道） ---------- */
(function buildSite() {
  var s = new THREE.Shape();
  var e = 30;
  s.moveTo(-e, -e); s.lineTo(W + e, -e); s.lineTo(W + e, W + e); s.lineTo(-e, W + e); s.closePath();
  // 基座开洞 + 东侧坡道缺口合并为单一 L 形洞口（避免两个洞口共享边导致三角化异常）
  var p = new THREE.Path();
  p.moveTo(0, 0);
  p.lineTo(W, 0);
  p.lineTo(W, D.rampE.y0);
  p.lineTo(D.rampE.x1, D.rampE.y0);
  p.lineTo(D.rampE.x1, D.rampE.y1);
  p.lineTo(W, D.rampE.y1);
  p.lineTo(W, W);
  p.lineTo(0, W);
  p.closePath();
  s.holes.push(p);
  var g = new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelEnabled: false });
  var m = new THREE.Mesh(g, MAT.ground);
  m.position.z = -0.12;
  m.receiveShadow = true;
  gSite.add(m);

  var y = D.yard;
  gSite.add(box(y[0], y[1], y[2], y[3], 0.001, 0.03, MAT.yard));
  var p = D.plaza;
  gSite.add(box(p[0], p[1], p[2], p[3], 0.001, 0.03, MAT.plaza));

  // B1 四周挡土外墙
  gSite.add(box(-0.35, 0, 0, W, -4.65, 0, MAT.retaining));
  gSite.add(box(W, W + 0.35, 0, W, -4.65, 0, MAT.retaining));
  gSite.add(box(0, W, -0.35, 0, -4.65, 0, MAT.retaining));
  gSite.add(box(0, D.rampE.y0, W, W + 0.35, -4.65, 0, MAT.retaining));       // 北墙（东段让位坡道洞）
  gSite.add(box(D.rampE.y1, W, W, W + 0.35, -4.65, 0, MAT.retaining));
  // 车库坡道开口上沿过梁
  gSite.add(box(W, W + 0.35, D.rampE.y0, D.rampE.y1, -0.25, 0, MAT.retaining));

  // 货车下坡道（北侧，伸入 B1 卸货带的露天坡道）
  (function () {
    var r = D.rampN;
    var dy = r.y1 - r.y0, dz = r.zHigh - r.zLow;
    var len = Math.hypot(dy, dz);
    var g2 = new THREE.BoxGeometry(r.x1 - r.x0, len, 0.4);
    var m2 = new THREE.Mesh(g2, MAT.ramp);
    m2.position.set((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, (r.zLow + r.zHigh) / 2 - 0.2);
    m2.rotation.x = Math.atan2(dz, dy);
    m2.castShadow = m2.receiveShadow = true;
    gSite.add(m2);
  })();
  // 车库坡道（东侧）
  (function () {
    var r = D.rampE;
    var dx = r.x1 - r.x0, dz = r.zHigh - r.zLow;
    var len = Math.hypot(dx, dz);
    var g2 = new THREE.BoxGeometry(len, r.y1 - r.y0, 0.4);
    var m2 = new THREE.Mesh(g2, MAT.ramp);
    m2.position.set((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, (r.zLow + r.zHigh) / 2 - 0.2);
    m2.rotation.y = -Math.atan2(dz, dx);
    m2.castShadow = m2.receiveShadow = true;
    gSite.add(m2);
  })();
})();

/* ---------- 楼板（150mm 实体；满铺+开洞 或 退台矩形并集） ---------- */
var SLAB_T = 0.15;
var slabRecs = [];
function addSlabMesh(fl, mesh, mat) {
  mesh.castShadow = mesh.receiveShadow = true;
  gSlabs.add(mesh);
  slabRecs.push({ fl: fl, mesh: mesh, mat: mat });
}
D.slabs.forEach(function (sv) {
  var isRoof = (sv.fl === 'roof' || sv.fl === 'roof1' || sv.fl === 'roof2');
  var mat = (isRoof ? MAT.roofSlab : MAT.slab).clone();
  if (sv.fl === 'roof2') { mat.color.setHex(0xb9c4b0).convertSRGBToLinear(); }
  if (sv.fl === 'roof1') { mat.color.setHex(0xd4d0c6).convertSRGBToLinear(); }
  var tk = sv.t || SLAB_T;
  if (sv.rects) {
    sv.rects.forEach(function (r) {
      addSlabMesh(sv.fl, box(r[0], r[1], r[2], r[3], sv.top - tk, sv.top, mat), mat);
    });
    return;
  }
  if (sv.shape) {
    // 3F/3F 屋面：按多边形挤出，强制 L 型（不再使用 0,0→142.8,142.8 正方形）
    var sh = new THREE.Shape();
    sv.shape.forEach(function (p, i) {
      if (i === 0) sh.moveTo(p[0], p[1]); else sh.lineTo(p[0], p[1]);
    });
    sh.closePath();
    var g2 = new THREE.ExtrudeGeometry(sh, { depth: tk, bevelEnabled: false });
    var m2 = new THREE.Mesh(g2, mat);
    m2.position.z = sv.top - tk;
    addSlabMesh(sv.fl, m2, mat);
    return;
  }
  var shape = new THREE.Shape();
  shape.moveTo(0, 0); shape.lineTo(W, 0); shape.lineTo(W, W); shape.lineTo(0, W); shape.closePath();
  (sv.holes || []).forEach(function (h) {
    var p = new THREE.Path();
    p.moveTo(h[0], h[2]); p.lineTo(h[1], h[2]); p.lineTo(h[1], h[3]); p.lineTo(h[0], h[3]); p.closePath();
    shape.holes.push(p);
  });
  var geo = new THREE.ExtrudeGeometry(shape, { depth: tk, bevelEnabled: false });
  var mesh = new THREE.Mesh(geo, mat);
  mesh.position.z = sv.top - tk;
  addSlabMesh(sv.fl, mesh, mat);
});

/* ---------- 外墙：按楼层退台轮廓分段（南/东玻璃，北/西白墙） ---------- */
var mullGroup = new THREE.Group();
var whiteGroup = new THREE.Group();
gShell.add(whiteGroup);
(function buildShell() {
  (D.facades || []).forEach(function (f) {
    var z0 = f.z0, z1 = f.z1, h = z1 - z0;
    if (h < 0.05) return;
    if (f.side === 'S') {
      if (f.kind === 'glass') {
        gShell.add(box(f.x0, f.x1, f.y - 0.04, f.y + 0.04, z0, z1, glassMat, true));
        var i, x;
        for (i = 0; i <= Math.floor((f.x1 - f.x0) / 2.8); i++) {
          x = f.x0 + i * 2.8;
          if (x > f.x1 + 0.05) break;
          mullGroup.add(box(x - 0.045, x + 0.045, f.y - 0.06, f.y + 0.06, z0, z1, MAT.mullion));
        }
        [2.2, 4.45, 6.7, 8.95, 11.2, 13.3].forEach(function (z) {
          if (z > z0 + 0.1 && z < z1 - 0.1) mullGroup.add(box(f.x0, f.x1, f.y - 0.05, f.y + 0.05, z - 0.035, z + 0.035, MAT.mullion));
        });
      } else {
        whiteGroup.add(box(f.x0, f.x1, f.y - 0.18, f.y + 0.18, z0, z1, MAT.whiteWall));
      }
    } else if (f.side === 'E') {
      if (f.kind === 'glass') {
        gShell.add(box(f.x - 0.04, f.x + 0.04, f.y0, f.y1, z0, z1, glassMat, true));
        var j, y;
        for (j = 0; j <= Math.floor((f.y1 - f.y0) / 2.8); j++) {
          y = f.y0 + j * 2.8;
          if (y > f.y1 + 0.05) break;
          mullGroup.add(box(f.x - 0.06, f.x + 0.06, y - 0.045, y + 0.045, z0, z1, MAT.mullion));
        }
        [2.2, 4.45, 6.7, 8.95, 11.2, 13.3].forEach(function (z) {
          if (z > z0 + 0.1 && z < z1 - 0.1) mullGroup.add(box(f.x - 0.05, f.x + 0.05, f.y0, f.y1, z - 0.035, z + 0.035, MAT.mullion));
        });
      } else {
        whiteGroup.add(box(f.x - 0.18, f.x + 0.18, f.y0, f.y1, z0, z1, MAT.whiteWall));
      }
    } else if (f.side === 'N') {
      whiteGroup.add(box(f.x0, f.x1, f.y - 0.18, f.y + 0.18, z0, z1, MAT.whiteWall));
    } else if (f.side === 'W') {
      whiteGroup.add(box(f.x - 0.18, f.x + 0.18, f.y0, f.y1, z0, z1, MAT.whiteWall));
    }
  });
  gShell.add(mullGroup);
  // 北墙货车门洞白框（1F）
  gShell.add(box(29.7, 30.0, W - 0.4, W, 0, 4.35, MAT.frame));
  gShell.add(box(40.0, 40.3, W - 0.4, W, 0, 4.35, MAT.frame));
  gShell.add(box(0, W, 0.0, 0.14, 0, 0.22, MAT.mullion));
  gShell.add(box(W - 0.14, W, 0, W, 0, 0.22, MAT.mullion));

  // 南主入口：门框 + 双开玻璃门 + 雨棚
  var e = D.entry;
  gShell.add(box(e.doorX0 - 0.35, e.doorX0, -0.18, 0.30, 0, 3.35, MAT.frame));
  gShell.add(box(e.doorX1, e.doorX1 + 0.35, -0.18, 0.30, 0, 3.35, MAT.frame));
  gShell.add(box(e.doorX0 - 0.35, e.doorX1 + 0.35, -0.18, 0.30, 3.05, 3.4, MAT.frame));
  var dm = (e.doorX0 + e.doorX1) / 2;
  gShell.add(box(e.doorX0 + 0.05, dm - 0.04, -0.035, 0.035, 0.05, 3.02, doorGlassMat, true));
  gShell.add(box(dm + 0.04, e.doorX1 - 0.05, -0.035, 0.035, 0.05, 3.02, doorGlassMat, true));
  gShell.add(box(dm - 0.04, dm + 0.04, -0.06, 0.06, 0, 3.05, MAT.frame));
  var c = e.canopy;
  gShell.add(box(c[0], c[1], c[2], c[3], c[4], c[5], MAT.canopy));
  gShell.add(box(c[0] + 1.2, c[0] + 1.5, c[3] - 0.9, c[3] - 0.6, 0, c[4], MAT.frame));
  gShell.add(box(c[1] - 1.5, c[1] - 1.2, c[3] - 0.9, c[3] - 0.6, 0, c[4], MAT.frame));

  // 东立面对外疏散门（电竞独立疏散通道出口）
  var x = D.eastExit;
  gShell.add(box(W - 0.20, W + 0.15, x.y0 + 0.1, x.y0 + 0.45, 0, 3.35, MAT.frame));
  gShell.add(box(W - 0.20, W + 0.15, x.y1 - 0.45, x.y1 - 0.1, 0, 3.35, MAT.frame));
  gShell.add(box(W - 0.20, W + 0.15, x.y0 + 0.1, x.y1 - 0.1, 3.05, 3.4, MAT.frame));
  gShell.add(box(W - 0.10, W + 0.02, x.y0 + 0.5, x.y1 - 0.5, 0.05, 3.02, doorGlassMat, true));

  // 中庭玻璃栏板：由 Python 按实际退台轮廓逐段生成（扶梯口已留缺口）
  (D.rails || []).forEach(function (r) {
    gShell.add(box(r[0], r[1], r[2], r[3], r[4], r[5], doorGlassMat, true));
  });
})();

/* ---------- 屋面女儿墙（随退台轮廓）+ 屋面设备 ---------- */
var paraRecs = [];
(function buildRoof() {
  (D.parapets || []).forEach(function (p) {
    var b = p.b;
    var m = box(b[0], b[1], b[2], b[3], b[4], b[5], MAT.whiteWall);
    gRoof.add(m);
    paraRecs.push({ fl: p.fl, mesh: m });
  });
  D.roofEq.forEach(function (b) { gRoof.add(box(b[0], b[1], b[2], b[3], b[4], b[5], MAT.roofEq)); });
  (D.roofItems || []).forEach(function (r) {
    var rm = std(r.c, 0.9);
    rm.color.convertSRGBToLinear();
    gRoof.add(box(r.x0, r.x1, r.y0, r.y1, r.z0, r.z1, rm));
  });
})();

/* ---------- 结构柱（18×18，600×600；2F/3F 仅落在各层楼板轮廓内） ---------- */
var colSegs = {};
function colOnFoot(x, y, rects) {
  if (!rects) return true;
  for (var i = 0; i < rects.length; i++) {
    var r = rects[i];
    if (x >= r[0] - 0.35 && x <= r[1] + 0.35 && y >= r[2] - 0.35 && y <= r[3] + 0.35) return true;
  }
  return false;
}
D.columns.segs.forEach(function (seg, si) {
  var key = ['B1', '1F', '2F', '3F'][si];
  var h = seg[1] - seg[0];
  var geo = new THREE.BoxGeometry(0.6, 0.6, h);
  var pts = [];
  var n = D.columns.n, sp = D.columns.spacing;
  var fp = (key === '2F') ? D.columns.fp2 : (key === '3F') ? D.columns.fp3 : null;
  var i, j, x, y;
  for (i = 0; i < n; i++) {
    for (j = 0; j < n; j++) {
      x = i * sp; y = j * sp;
      if (colOnFoot(x, y, fp)) pts.push([x, y]);
    }
  }
  var inst = new THREE.InstancedMesh(geo, MAT.column, Math.max(pts.length, 1));
  var m4 = new THREE.Matrix4();
  for (i = 0; i < pts.length; i++) {
    m4.makeTranslation(pts[i][0], pts[i][1], (seg[0] + seg[1]) / 2);
    inst.setMatrixAt(i, m4);
  }
  inst.count = pts.length;
  inst.castShadow = inst.receiveShadow = true;
  gCols.add(inst);
  colSegs[key] = inst;
});

/* ---------- 功能分区内墙（2.8m，浅色，含门洞/玻璃门） ---------- */
var zoneRecs = [];
(function buildZoneWalls() {
  D.zones.forEach(function (z) {
    var grp = new THREE.Group();
    var mat = MAT.zoneWall.clone();
    if (z.sub) { mat.color.setHex(0xe9e2d2).convertSRGBToLinear(); }
    var z0 = D.floorZ[z.floor], z1 = z0 + 2.8;

    function run(axis, fix, a0, a1, doors) {
      doors = (doors || []).slice().sort(function (p, q) { return p[0] - q[0]; });
      var cur = a0;
      doors.forEach(function (d) {
        if (d[0] > cur) grp.add(axis === 'x' ? box(cur, d[0], fix - 0.06, fix + 0.06, z0, z1, mat)
                                             : box(fix - 0.06, fix + 0.06, cur, d[0], z0, z1, mat));
        // 门洞过梁
        grp.add(axis === 'x' ? box(d[0], d[1], fix - 0.06, fix + 0.06, z0 + 2.2, z1, mat)
                             : box(fix - 0.06, fix + 0.06, d[0], d[1], z0 + 2.2, z1, mat));
        if (d[2]) { // 玻璃门 + 门框
          grp.add(axis === 'x' ? box(d[0] + 0.04, d[1] - 0.04, fix - 0.02, fix + 0.02, z0 + 0.04, z0 + 2.18, doorGlassMat, true)
                               : box(fix - 0.02, fix + 0.02, d[0] + 0.04, d[1] - 0.04, z0 + 0.04, z0 + 2.18, doorGlassMat, true));
          grp.add(axis === 'x' ? box(d[0], d[1], fix - 0.045, fix + 0.045, z0 + 2.18, z0 + 2.24, MAT.frame)
                               : box(fix - 0.045, fix + 0.045, d[0], d[1], z0 + 2.18, z0 + 2.24, MAT.frame));
        }
        cur = d[1];
      });
      if (cur < a1) grp.add(axis === 'x' ? box(cur, a1, fix - 0.06, fix + 0.06, z0, z1, mat)
                                         : box(fix - 0.06, fix + 0.06, cur, a1, z0, z1, mat));
    }

    z.edges.forEach(function (e) {
      var doors = z.doors.filter(function (d) { return d[0] === e; })
                         .map(function (d) { return [d[1], d[2], !!d[3]]; });
      if (e === 'S') run('x', z.y0, z.x0, z.x1, doors);
      else if (e === 'N') run('x', z.y1, z.x0, z.x1, doors);
      else if (e === 'W') run('y', z.x0, z.y0, z.y1, doors);
      else if (e === 'E') run('y', z.x1, z.y0, z.y1, doors);
    });
    gZones.add(grp);
    zoneRecs.push({ id: z.id, floor: z.floor, tag: z.tag, grp: grp, mat: mat });
  });
  (D.patches || []).forEach(function (p) {
    var mat = std(p.c, 0.95);
    mat.color.convertSRGBToLinear();
    var grp = new THREE.Group();
    grp.add(box(p.x0, p.x1, p.y0, p.y1, p.z, p.z + 0.12, mat, true));
    gZones.add(grp);
    zoneRecs.push({ id: 'patch', floor: p.fl, tag: 'amenity', grp: grp, mat: mat });
  });
})();

/* ---------- 核心筒（深灰实体盒） + 扶梯 ---------- */
(function buildCores() {
  var matOf = { stair: MAT.stair, pe: MAT.pe, freight: MAT.freight, shaft: MAT.shaft, toilet: MAT.toilet };
  D.cores.forEach(function (c) {
    gCores.add(box(c.x0, c.x1, c.y0, c.y1, c.z0, c.z1, matOf[c.cat] || MAT.shaft));
  });
  D.escalators.forEach(function (e) {
    var dy = e.ytop - e.ybot, dz = e.ztop - e.zbot;
    var len = Math.hypot(dy, dz);
    var geo = new THREE.BoxGeometry(e.x1 - e.x0, len, 0.35);
    var m = new THREE.Mesh(geo, escMat);
    m.position.set((e.x0 + e.x1) / 2, (e.ybot + e.ytop) / 2, (e.zbot + e.ztop) / 2);
    m.rotation.x = Math.atan2(dz, dy);
    m.castShadow = true;
    gCores.add(m);
  });
  // 1F 电竞疏散通道地面色带
  var cr = D.corridor;
  gCores.add(box(cr.x0, cr.x1, cr.y0, cr.y1, 0.005, 0.05, MAT.corridor, true));
})();

/* ---------- 流线 ---------- */
(function buildFlows() {
  function flatStrip(f, mat, key) {
    var m = box(f.x0, f.x1, f.y0, f.y1, f.z, f.z + 0.06, mat, true);
    gFlows.add(m);
  }
  function vert(f, mat) {
    gFlows.add(box(f.x0, f.x1, f.y0, f.y1, f.z0, f.z1, mat, true));
  }
  function slope(f, mat) {
    var dy = f.y1 - f.y0, dz = f.zy1 - f.zy0;
    var len = Math.hypot(dy, dz);
    var geo = new THREE.BoxGeometry(f.x1 - f.x0, len, 0.08);
    var m = new THREE.Mesh(geo, mat);
    m.position.set((f.x0 + f.x1) / 2, (f.y0 + f.y1) / 2, (f.zy0 + f.zy1) / 2 - 0.04);
    m.rotation.x = Math.atan2(dz, dy);
    gFlows.add(m);
  }
  Object.keys(D.flows).forEach(function (k) {
    D.flows[k].forEach(function (f) {
      if (f.t === 'flat') flatStrip(f, flowMats[k], k);
      else if (f.t === 'vert') vert(f, flowMats[k]);
      else slope(f, flowMats[k]);
    });
  });
})();

/* ---------- 标签（Canvas Sprite） ---------- */
var labelRecs = [];
(function buildLabels() {
  D.labels.forEach(function (lb) {
    var fs = 52, pad = 30;
    var cv = document.createElement('canvas');
    var ctx = cv.getContext('2d');
    var font = 'bold ' + fs + 'px "Microsoft YaHei", sans-serif';
    ctx.font = font;
    var tw = ctx.measureText(lb.t).width;
    cv.width = Math.ceil(tw + pad * 2);
    cv.height = fs + pad + 14;
    ctx = cv.getContext('2d');
    ctx.font = font;
    var r = 16;
    ctx.fillStyle = 'rgba(30,36,44,0.74)';
    ctx.beginPath();
    ctx.moveTo(r, 4);
    ctx.arcTo(cv.width - 4, 4, cv.width - 4, cv.height - 4, r);
    ctx.arcTo(cv.width - 4, cv.height - 4, 4, cv.height - 4, r);
    ctx.arcTo(4, cv.height - 4, 4, 4, r);
    ctx.arcTo(4, 4, cv.width - 4, 4, r);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.textBaseline = 'middle';
    ctx.fillText(lb.t, pad, cv.height / 2 + 2);
    var tex = new THREE.CanvasTexture(cv);
    tex.minFilter = THREE.LinearFilter;
    tex.encoding = THREE.sRGBEncoding;
    var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
    var h = 2.9 * (lb.s || 1);
    sp.scale.set(h * cv.width / cv.height, h, 1);
    sp.position.set(lb.x, lb.y, lb.z);
    sp.renderOrder = 20;
    gLabels.add(sp);
    labelRecs.push({ sp: sp, fl: lb.fl });
  });
})();

/* ---------- 状态应用（楼层 / 聚焦 / 流线 / 标签） ---------- */
function apply() {
  var fx = state.focus, fl = state.floor;
  var all = (fx === 'all' && fl === 'all');
  var iso = (fx === 'all' && fl !== 'all');

  slabRecs.forEach(function (s) {
    var vis = true, op = 1, tr = false;
    if (fx === 'xray') { vis = true; op = 0.15; tr = true; }
    else if (fx === 'sm') vis = (s.fl === '1F');
    else if (fx === 'dining') vis = (s.fl === '2F' || s.fl === 'roof2');
    else if (fx === 'esports') vis = (s.fl === '3F' || s.fl === 'roof2');
    else if (iso) {
      if (fl === '2F') vis = (s.fl === '2F' || s.fl === 'roof2' || s.fl === 'roof1');
      else if (fl === '3F') vis = (s.fl === '3F' || s.fl === 'roof2');
      else if (fl === 'roof') vis = (s.fl === 'roof' || s.fl === 'roof2' || s.fl === 'roof1');
      else if (fl === '1F') vis = (s.fl === '1F' || s.fl === 'roof1');
      else vis = (s.fl === fl);
    }
    s.mesh.visible = vis;
    s.mat.opacity = op; s.mat.transparent = tr; s.mat.depthWrite = !tr;
    if (tr) s.mat.needsUpdate = true;
  });

  gRoof.visible = (fx === 'all' && (fl === 'all' || fl === 'roof' || fl === '2F' || fl === '3F'));
  paraRecs.forEach(function (p) {
    var vis = true;
    if (fx === 'xray') vis = true;
    else if (iso) {
      if (fl === 'roof') vis = true;
      else if (fl === '3F') vis = (p.fl === 'roof2' || p.fl === 'roof');
      else if (fl === '2F') vis = (p.fl === 'roof2');
      else if (fl === '1F') vis = (p.fl === 'roof1');
      else vis = false;
    }
    p.mesh.visible = vis;
  });

  zoneRecs.forEach(function (z) {
    var vis = true;
    if (fx === 'xray') vis = false;
    else if (fx === 'sm') vis = (z.floor === '1F' && z.tag === 'sm');
    else if (fx === 'dining') vis = (z.floor === '2F' && z.tag === 'dining');
    else if (fx === 'esports') vis = (z.floor === '3F' && z.tag === 'esports');
    else if (iso) vis = (z.floor === fl);
    z.grp.visible = vis;
  });

  for (var k in colSegs) {
    colSegs[k].visible = (fx === 'xray') || (fx === 'all' && (fl === 'all' || fl === k));
  }

  // 外壳：聚焦/剖视时隐去白墙、淡出玻璃（避免遮挡视线）
  whiteGroup.visible = all || iso;
  MAT.whiteWall.transparent = !all;
  MAT.whiteWall.opacity = all ? 1 : 0.12;
  MAT.whiteWall.depthWrite = all;
  MAT.whiteWall.needsUpdate = true;
  var glassOp = all ? 0.22 : (iso ? 0.10 : (fx === 'xray' ? 0.04 : 0.06));
  glassMat.opacity = glassOp; glassMat.needsUpdate = true;
  mullGroup.visible = all;

  gFlows.visible = state.flows && fx === 'all' && fl === 'all';

  labelRecs.forEach(function (r) {
    r.sp.visible = state.labels && fx === 'all' && (fl === 'all' || r.fl === fl);
  });
}

/* ---------- 相机飞行 ---------- */
var flyAnim = null;
function easeIO(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }
function flyCam(pos, tgt, ms) {
  if (touring) return;
  if (flyAnim) cancelAnimationFrame(flyAnim.raf);
  var p0 = camera.position.clone(), t0 = controls.target.clone();
  var p1 = new THREE.Vector3(pos[0], pos[1], pos[2]);
  var t1 = new THREE.Vector3(tgt[0], tgt[1], tgt[2]);
  var ts = performance.now();
  flyAnim = {};
  (function frame() {
    var u = Math.min(1, (performance.now() - ts) / ms);
    var e = easeIO(u);
    camera.position.lerpVectors(p0, p1, e);
    controls.target.lerpVectors(t0, t1, e);
    camera.lookAt(controls.target);
    if (u < 1) flyAnim.raf = requestAnimationFrame(frame); else flyAnim = null;
  })();
}
function flyFor() {
  var fx = state.focus, fl = state.floor;
  if (fx === 'xray') return flyCam([205, -85, 118], [71.4, 71.4, 3], 1400);
  if (fx === 'sm') return flyCam([104, 46, 80], [42, 112, 0], 1400);
  if (fx === 'dining') return flyCam([87, 57, 72], [25, 113, 0], 1400);
  if (fx === 'esports') return flyCam([120, 55, 62], [80, 101, 9], 1400);
  if (fl === 'B1') return flyCam([185, -105, 80], [71.4, 71.4, -2], 1200);
  if (fl === '1F') return flyCam([190, -110, 88], [71.4, 71.4, 2.2], 1200);
  if (fl === '2F') return flyCam([190, -112, 95], [71.4, 71.4, 6.6], 1200);
  if (fl === '3F') return flyCam([192, -115, 102], [71.4, 71.4, 11], 1200);
  if (fl === 'roof') return flyCam([205, -120, 105], [71.4, 71.4, 13.5], 1200);
  return flyCam([185, -155, 105], [72, 68, 4], 1200);
}

/* ---------- 自动漫游：街道外观 → 穿南主入口 → 中庭 → 环绕一层 ---------- */
var btnTour = document.getElementById('btnTour');
function startTour() {
  touring = true; tourAbort = false;
  controls.enabled = false;
  btnTour.textContent = '停止漫游';
  // 复位为整体展示状态
  state.floor = 'all'; state.focus = 'all';
  syncUI(); apply();

  var C = { x: 79.8, y: 71.4 };   // 中庭中心
  var steps = [
    { ms: 2200, to: [196, -140, 92], tgt: [71.4, 71.4, 8] },                       // 街道看外观
    { ms: 900, hold: true },
    { ms: 2000, to: [71.4, -30, 4.4], tgt: [71.4, 55, 4.2] },                      // 贴近主入口
    { ms: 2100, to: [71.4, 12, 2.6], tgt: [79.8, 71.4, 2.9] },                     // 穿过南主入口
    { ms: 1600, to: [72.5, 44, 2.35], tgt: [C.x, C.y, 3.0] },                      // 进入中庭
    { ms: 6500, orbit: { rx: 24, ry: 9.6, z: 2.3, a0: -1.95, a1: 2.4 } },          // 环绕一层
    { ms: 2400, to: [148, -96, 58], tgt: [71.4, 71.4, 6] }                         // 收尾全景
  ];
  var idx = 0;
  function next() {
    if (tourAbort || idx >= steps.length) { endTour(); return; }
    var s = steps[idx];
    var p0 = camera.position.clone(), t0 = controls.target.clone();
    var p1 = s.to ? new THREE.Vector3(s.to[0], s.to[1], s.to[2]) : null;
    var t1 = s.tgt ? new THREE.Vector3(s.tgt[0], s.tgt[1], s.tgt[2]) : null;
    var ts = performance.now();
    (function frame() {
      if (tourAbort) { endTour(); return; }
      var u = Math.min(1, (performance.now() - ts) / s.ms);
      var e = easeIO(u);
      if (s.orbit) {
        var o = s.orbit, a = o.a0 + (o.a1 - o.a0) * e;
        camera.position.set(C.x + o.rx * Math.cos(a), C.y + o.ry * Math.sin(a), o.z + 0.25 * Math.sin(u * Math.PI * 2));
        controls.target.set(C.x, C.y, 2.7 + 0.5 * Math.sin(u * Math.PI));
      } else if (s.hold) {
        /* 停留 */
      } else {
        camera.position.lerpVectors(p0, p1, e);
        controls.target.lerpVectors(t0, t1, e);
      }
      camera.lookAt(controls.target);
      if (u < 1) requestAnimationFrame(frame);
      else { idx++; next(); }
    })();
  }
  next();
}
function endTour() {
  touring = false; tourAbort = false;
  controls.enabled = true;
  btnTour.textContent = '开启漫游（约 20s）';
  controls.update();
}
btnTour.onclick = function () { if (touring) { tourAbort = true; } else { startTour(); } };

/* ---------- UI ---------- */
var floorBtns = [].slice.call(document.querySelectorAll('#panel [data-floor]'));
var selFocus = document.getElementById('selFocus');
var chkFlows = document.getElementById('chkFlows');
var chkLabels = document.getElementById('chkLabels');
function syncUI() {
  floorBtns.forEach(function (b) {
    b.classList.toggle('on', b.getAttribute('data-floor') === state.floor);
  });
  selFocus.value = state.focus;
}
floorBtns.forEach(function (b) {
  b.onclick = function () {
    var f = b.getAttribute('data-floor');
    state.floor = (f === 'all') ? 'all' : (state.floor === f ? 'all' : f);
    state.focus = 'all';
    syncUI(); apply(); flyFor();
  };
});
selFocus.onchange = function () {
  state.focus = selFocus.value;
  state.floor = 'all';
  syncUI(); apply(); flyFor();
};
chkFlows.onchange = function () { state.flows = chkFlows.checked; apply(); };
chkLabels.onchange = function () { state.labels = chkLabels.checked; apply(); };
document.getElementById('btnReset').onclick = function () {
  state.floor = 'all'; state.focus = 'all';
  syncUI(); apply();
  flyCam([185, -155, 105], [72, 68, 4], 1000);
};

/* ---------- 渲染循环 ---------- */
addEventListener('resize', function () {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
(function loop() {
  requestAnimationFrame(loop);
  if (!touring) controls.update();
  renderer.render(scene, camera);
})();
syncUI();
apply();
window.__S = { scene: scene, camera: camera, controls: controls, renderer: renderer, state: state };
})();
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>commercial_complex_20000 · 阶段11.1 · 3F 强制 L 型（Three.js 单文件）</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;font-family:"Microsoft YaHei","PingFang SC",sans-serif;}
  #view{position:fixed;inset:0;}
  #panel{position:fixed;top:14px;left:14px;width:238px;max-height:calc(100% - 28px);overflow:auto;
    background:rgba(255,255,255,0.95);border-radius:14px;box-shadow:0 8px 28px rgba(30,40,60,0.18);
    padding:12px 14px 14px;font-size:12px;color:#26313d;backdrop-filter:blur(6px);}
  #panel h1{font-size:14px;margin:2px 0 2px;color:#1a2634;}
  #panel .sub{font-size:11px;color:#8795a5;margin-bottom:8px;}
  #panel h3{font-size:12.5px;margin:12px 0 6px;color:#33414f;border-left:3px solid #7e57c2;padding-left:6px;}
  .row{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;}
  .row button{padding:5px 0;border:1px solid #c9d2dc;background:#f7f9fb;border-radius:7px;cursor:pointer;
    font-size:12px;color:#33414f;font-family:inherit;}
  .row button:hover{background:#eef2f7;}
  .row button.on{background:#7e57c2;border-color:#7e57c2;color:#fff;}
  select{width:100%;padding:6px 8px;border:1px solid #c9d2dc;border-radius:8px;background:#f7f9fb;
    font-size:12px;color:#26313d;font-family:inherit;outline:none;}
  label.ck{display:flex;align-items:center;gap:7px;margin:6px 0;font-size:12px;color:#33414f;cursor:pointer;}
  #btnTour{width:100%;margin-top:4px;padding:8px 0;border:none;border-radius:9px;cursor:pointer;
    background:linear-gradient(135deg,#8e6bd8,#6a44c8);color:#fff;font-size:13px;font-family:inherit;
    box-shadow:0 4px 12px rgba(106,68,200,0.35);}
  #btnTour:hover{filter:brightness(1.06);}
  #btnReset{width:100%;margin-top:6px;padding:5px 0;border:1px dashed #b9c4cf;border-radius:8px;
    background:transparent;color:#6b7a8b;font-size:11.5px;cursor:pointer;font-family:inherit;}
  #btnReset:hover{background:#f2f5f8;}
  .legend{margin-top:10px;border-top:1px dashed #d8dfe6;padding-top:8px;display:grid;
    grid-template-columns:1fr 1fr;gap:4px 6px;font-size:10.5px;color:#4a5a6a;}
  .legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:-1px;}
  #hint{position:fixed;left:50%;bottom:12px;transform:translateX(-50%);background:rgba(24,32,42,0.72);
    color:#e8eef4;font-size:11.5px;padding:6px 14px;border-radius:8px;white-space:nowrap;}
  #hint b{color:#ffd27d;font-weight:600;}
</style>
</head>
<body>
<div id="view"></div>
<div id="panel">
  <h1>commercial_complex_20000</h1>
  <div class="sub">阶段11.1 · 3F 强制 L 型退台 · +9000 2F 大屋顶</div>
  <h3>楼层显示 / 隐藏</h3>
  <div class="row">
    <button data-floor="B1">B1</button>
    <button data-floor="1F">1F</button>
    <button data-floor="2F">2F</button>
    <button data-floor="3F">3F</button>
    <button data-floor="roof">屋面</button>
    <button data-floor="all" class="on">全部显示</button>
  </div>
  <h3>流线图层</h3>
  <label class="ck"><input type="checkbox" id="chkFlows" checked> 显示流线（客 / 货 / 车）</label>
  <h3>聚焦模式（隐墙剖视）</h3>
  <select id="selFocus">
    <option value="all">全部显示</option>
    <option value="sm">只看超市（1F）</option>
    <option value="dining">只看餐饮（2F）</option>
    <option value="esports">只看电竞（3F）</option>
    <option value="xray">垂直贯通（X 射线）</option>
  </select>
  <label class="ck" style="margin-top:8px;"><input type="checkbox" id="chkLabels" checked> 显示标签</label>
  <h3>自动漫游</h3>
  <button id="btnTour">开启漫游（约 20s）</button>
  <button id="btnReset">重置视角</button>
  <div class="legend">
    <span><i style="background:#4b5a63"></i>疏散楼梯×10</span>
    <span><i style="background:#4f6d86"></i>客梯（中庭）</span>
    <span><i style="background:#3c5545"></i>货梯</span>
    <span><i style="background:#414447"></i>排烟/强弱水暖井</span>
    <span><i style="background:#585c60"></i>卫生间</span>
    <span><i style="background:#efe9dc"></i>功能内墙</span>
    <span><i style="background:#a9d3ef"></i>玻璃幕墙</span>
    <span><i style="background:#c7c9cb"></i>楼板</span>
    <span><i style="background:#1e88e5"></i>客流</span>
    <span><i style="background:#f57c00"></i>货流</span>
    <span><i style="background:#757575"></i>车流</span>
    <span><i style="background:#8fd0ef"></i>扶梯</span>
  </div>
</div>
<div id="hint">拖拽旋转 · 滚轮缩放 · 右键平移 · 左面板：<b>楼层</b> / <b>流线</b> / <b>聚焦（含X射线）</b> / <b>标签</b> / <b>漫游</b></div>
<script>%%THREE%%</script>
<script>%%ORBIT%%</script>
<script>window.__BP_DATA__=%%DATA%%;</script>
<script>%%APP%%</script>
</body>
</html>
"""


def main():
    three = (BASE / "vendor/package/build/three.min.js").read_text(encoding="utf-8")
    orbit = (BASE / "vendor/package/examples/js/controls/OrbitControls.js").read_text(encoding="utf-8")
    data_js = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
    html = (TEMPLATE
            .replace("%%THREE%%", three)
            .replace("%%ORBIT%%", orbit)
            .replace("%%DATA%%", data_js)
            .replace("%%APP%%", APP_JS))
    out = BASE / "building_preview.html"
    out.write_text(html, encoding="utf-8")

    sizes = {
        "zones": len(zones_out),
        "cores": len(cores),
        "flows": sum(len(v) for v in flows.values()),
        "labels": len(labels),
    }
    print("[OK] building_preview.html 生成完成")
    print(f"     文件大小 {out.stat().st_size/1024:.0f} KB（three.min.js 内联 {len(three)//1024} KB）")
    print(f"     数据：功能分区内墙 {sizes['zones']} 组 · 核心筒 {sizes['cores']} 件 · 流线段 {sizes['flows']} · 标签 {sizes['labels']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
