# -*- coding: utf-8 -*-
"""公园 · 水体 / 跑道 / 草坪 / 儿童 / 棋亭 / 健身 / 林地。"""
import math
import random

from .constants import *
from .geom import Mod, q, blob, circ, ring_pts, ribbon

def build_park(m, low=True):
    # ---- 景观湖（水 + 石岸 + 曲桥 + 栈道）
    water = blob(98, 108, 40, 28, seed=1.7)
    bank = blob(98, 108, 43.5, 31.5, seed=1.7)
    m.poly(bank, Z_WATER - 0.03, "#d8cfb6", "water")
    m.poly(water, Z_WATER, C_WATER, "water")
    m.poly(blob(98, 108, 31, 20, seed=1.7), Z_WATER + 0.01, C_WATER2, "water")
    m.poly(circ(110, 100, 4.2, 18), Z_WATER + 0.02, "#9ec27f", "water")
    m.tree(110, 100, 2.0, 3.2)
    # 曲桥（跨湖）
    m.path([(50, 96), (72, 104), (100, 111), (130, 116)], 3.0, C_WOODEN, "pav", z=0.55)
    for (bx, by) in [(58, 99), (80, 106), (108, 112), (126, 115)]:
        m.cyl(bx, by, 0.2, 0.0, 0.55, "#a8804f", "pav")
    # 环湖栈道
    m.path([(132, 84), (140, 118), (114, 146), (70, 148), (44, 132)], 2.2, C_WOODEN, "pav", z=0.45)
    for (bx, by) in [(132, 88), (138, 116), (116, 144), (72, 148), (46, 132)]:
        m.cyl(bx, by, 0.2, 0.0, 0.45, "#a8804f", "pav")

    # ---- 环形跑道（闭环带状）
    loop = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        k = 1 + 0.035 * math.sin(3 * a + 0.8) + 0.02 * math.cos(4 * a)
        loop.append((162 + 126 * k * math.cos(a), 146 + 90 * k * math.sin(a)))
    m.poly(ribbon(loop, 3.4, closed=True), Z_RUN - 0.02, "#e9c9b8", "ground")
    m.poly(ribbon(loop, 2.4, closed=True), Z_RUN, C_RUN, "ground")
    m.poly(ribbon(loop, 0.4, closed=True), Z_RUN + 0.004, "#f0c8b3", "ground")

    # ---- 次级园路
    for pts in [
        [(130, 26), (132, 60), (128, 90)],
        [(56, 160), (70, 184), (86, 200)],
        [(156, 162), (176, 184), (196, 198)],
        [(246, 160), (260, 184), (272, 198)],
        [(160, 238), (166, 256)],
        [(260, 230), (290, 252)],
    ]:
        m.path(pts, 2.6, "#f2e8d6", "ground", z=Z_PATH - 0.01)
        m.path(pts, 1.8, C_PATH, "ground", z=Z_PATH)

    # ---- 阳光草坡（分层土丘）
    for (r, z, c) in [(50, 0.18, C_LAWN2), (42, 0.55, "#b0d294"),
                      (32, 0.95, C_LAWN2), (20, 1.35, "#b7d99c")]:
        m.cyl(228, 112, r, 0.0, z, c, "lawn", seg=30)
    m.tree(228, 112, 5.2, 8.5, "#6f9a5a")

    if low:
        # 野餐桌
        for (px, py) in [(186, 86), (206, 132), (246, 128)]:
            m.box(px - 1.2, px + 1.2, py - 0.7, py + 0.7, 0.02, 0.75, C_WOODEN, "extra")
            m.box(px - 1.4, px + 1.4, py - 1.9, py - 1.5, 0.02, 0.45, "#a8804f", "extra")
            m.box(px - 1.4, px + 1.4, py + 1.5, py + 1.9, 0.02, 0.45, "#a8804f", "extra")

        # ---- 儿童游乐（0–6 / 7–12 分龄）
        m.box(162, 248, 168, 234, 0.02, 0.05, "#dcefcb", "play")
        m.poly(circ(188, 200, 22, 24), Z_SURF, C_SAND, "play")
        m.box(188, 196, 190, 196, 0.05, 1.3, "#e08a5a", "play")
        m.box(188, 196, 204, 210, 0.05, 1.1, "#e08a5a", "play")
        m.box(186, 198, 196, 204, 1.3, 1.45, "#f0b080", "play")
        m.box(212, 216, 176, 180, 0.05, 2.4, "#7fb0c9", "play")
        m.box(212, 224, 176, 180, 2.4, 2.6, "#e08a5a", "play")
        m.box(224, 236, 176, 180, 0.4, 2.0, "#f0b080", "play")
        m.box(210, 244, 210, 232, Z_SURF, Z_SURF + 0.02, C_PLAY, "play")
        m.poly(circ(218, 218, 3.0, 16), Z_SURF + 0.02, "#f2dcc0", "play")
        m.poly(circ(232, 222, 3.0, 16), Z_SURF + 0.02, "#f2dcc0", "play")
        m.box(210, 244, 186, 206, Z_SURF, Z_SURF + 0.03, "#bcd9e8", "play")
        for i in range(4):
            m.box(212, 242, 189 + i * 4.2, 189.4 + i * 4.2, Z_SURF + 0.03, Z_SURF + 0.04,
                  "#ffffff", "play")

        # ---- 棋亭区（2 廊架 + 12 棋桌）
        m.box(286, 330, 168, 236, 0.02, 0.05, "#eaddc4", "play")
        pergola(m, 290, 170, 326, 186)
        pergola(m, 290, 208, 326, 224)
        for i in range(12):
            cx = 294 + (i % 3) * 12
            cy = 196 + (i // 3) * 11
            m.box(cx - 1.0, cx + 1.0, cy - 1.0, cy + 1.0, 0.05, 0.78, "#8a6a4a", "play")
            for (dx, dy) in [(-1.5, 0), (1.5, 0), (0, -1.5), (0, 1.5)]:
                m.cyl(cx + dx, cy + dy, 0.28, 0.05, 0.5, "#6b4f34", "play", seg=8)

        # ---- 林下健身
        m.box(74, 138, 168, 234, 0.02, 0.05, "#e6eedb", "play")
        for i in range(6):
            m.cyl(86 + i * 11, 184, 0.35, 0.05, 1.5, "#7f9a6a", "play", seg=8)
            m.box(84 + i * 11, 88 + i * 11, 182, 186, 1.0, 1.15, "#5d7a4c", "play")
        for i in range(4):
            m.box(90 + i * 14, 96 + i * 14, 210, 216, 0.05, 0.9, "#7f9a6a", "play")

        # ---- 花境（一丛丛种，不做成彩色带子）
        for i in range(20):
            y = 78 + i * 7.6
            cx = 333 + (i % 2) * 2.4
            r = 2.0 + (i % 3) * 0.6
            m.cyl(cx, y, r, 0.02, 0.42, ["#e7b6c4", "#f0d08a", "#c9b6dd"][i % 3],
                  "lawn", seg=10)
            m.cyl(cx - r * 0.6, y + r * 0.5, r * 0.55, 0.02, 0.36, "#9ec27f", "lawn", seg=8)

        # ---- 驿站
        m.box(4, 42, 236, 254, 0.02, 3.2, "#ece5d4", "pav")
        m.box(2, 44, 234, 256, 3.2, 3.7, C_ROOF2, "pav")
        m.box(20, 28, 232, 236, 0.02, 2.4, "#8fa0ad", "pav")

    # ---- 乔木
    forests(m)


# ---------------- 避让：树不能穿过亭廊/舞台/滑板/器械，也不能压跑道 ----------------
LOOP_PTS = []
for _i in range(72):
    _a = 2 * math.pi * _i / 72
    _k = 1 + 0.035 * math.sin(3 * _a + 0.8) + 0.02 * math.cos(4 * _a)
    LOOP_PTS.append((162 + 126 * _k * math.cos(_a), 146 + 90 * _k * math.sin(_a)))

NO_TREE = [
    (440, 560, 208, 236),      # 舞台
    (560, 594, 208, 236),      # 后台
    (392, 436, 208, 238),      # 西草阶
    (564, 600, 208, 238),      # 东草阶
    (604, 660, 74, 260),       # 滑板 + 泵道
    (362, 386, 84, 148),       # 云廊市集
    (594, 630, 234, 258),      # 广场驿站
    (160, 250, 166, 236),      # 儿童游乐
    (284, 332, 166, 238),      # 棋亭区
    (72, 140, 166, 236),       # 林下健身
    (2, 44, 234, 256),         # 公园驿站
    (52, 144, 76, 140),        # 湖面
    (408, 430, 68, 92),        # 旱喷
]


def near_loop(x, y, tol=5.0):
    best = 1e9
    for i, (px, py) in enumerate(LOOP_PTS):
        qx, qy = LOOP_PTS[(i + 1) % len(LOOP_PTS)]
        dx, dy = qx - px, qy - py
        L2 = dx * dx + dy * dy or 1.0
        t = max(0.0, min(1.0, ((x - px) * dx + (y - py) * dy) / L2))
        cx, cy = px + t * dx, py + t * dy
        best = min(best, math.hypot(x - cx, y - cy))
    return best < tol


def blocked(x, y, m=2.6):
    if near_loop(x, y, 5.0):
        return True
    for (x0, x1, y0, y1) in NO_TREE:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


def pergola(m, x0, y0, x1, y1, h=2.9):
    """廊架：四边立柱 + 细格栅顶，避免出现“一整块长板”。"""
    # 立柱（长边每 4m 一根）
    posts = []
    nx = max(1, int(round((x1 - x0) / 4.0)))
    ny = max(1, int(round((y1 - y0) / 4.0)))
    for i in range(nx + 1):
        px = x0 + (x1 - x0) * i / nx
        posts += [(px, y0), (px, y1)]
    for j in range(1, ny):
        py = y0 + (y1 - y0) * j / ny
        posts += [(x0, py), (x1, py)]
    for (px, py) in posts:
        m.box(px - 0.1, px + 0.1, py - 0.1, py + 0.1, 0.02, h, "#a8804f", "pav")
    # 边梁
    for (a, b, c, d) in [(x0, x1, y0, y0 + 0.16), (x0, x1, y1 - 0.16, y1),
                         (x0, x0 + 0.16, y0, y1), (x1 - 0.16, x1, y0, y1)]:
        m.box(a, b, c, d, h, h + 0.22, "#a8804f", "pav")
    # 格栅顶（细条，间隔 1.0m）
    n = max(2, int((y1 - y0) / 1.0))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        m.box(x0, x1, y - 0.06, y + 0.06, h + 0.22, h + 0.30, "#d8a878", "pav")


def forests(m):
    rnd = random.Random(31)
    # 林带（成片）＋ 广场树阵（成排），逐点避让
    zones = [
        (12, 44, 70, 250, 11, 3.2, 5.0),
        (10, 330, 244, 258, 20, 3.0, 4.8),
        (316, 330, 60, 250, 9, 3.0, 4.6),
        (60, 150, 40, 74, 7, 3.0, 4.6),
        (150, 250, 236, 258, 6, 3.0, 4.6),
    ]
    for (x0, x1, y0, y1, n, r0, r1) in zones:
        placed = 0
        tries = 0
        while placed < n and tries < n * 30:
            tries += 1
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if blocked(x, y):
                continue
            m.tree(x, y, rnd.uniform(r0, r1), rnd.uniform(5.0, 7.5))
            placed += 1
    # 广场南侧树阵（只在绿化带 y 36–58 内）
    for tx in (382, 402, 422, 442, 462, 482, 502, 522, 542, 562, 582, 598):
        if not blocked(tx, 48, 1.5):
            m.tree(tx, 48, 2.8, 4.8)
    # 广场北侧树阵（舞台后方 y 246）
    for tx in (382, 402, 422, 442, 462, 482, 502, 522, 542, 562, 582):
        if not blocked(tx, 248, 1.5):
            m.tree(tx, 248, 2.8, 4.8)
    # 连接绿带
    for ty in (42, 66, 90, 114, 138, 162, 186, 210, 234):
        if not blocked(350, ty, 1.5):
            m.tree(350, ty, 2.6, 4.4)
    # 灌木（林下地被，避开硬地）
    for (x0, x1, y0, y1, n) in [(12, 46, 76, 250, 10), (16, 326, 246, 256, 10),
                                (318, 336, 66, 246, 7), (152, 246, 238, 254, 5)]:
        for _ in range(n):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if blocked(x, y, 1.2):
                continue
            m.cyl(x, y, rnd.uniform(1.2, 2.0), 0.0, rnd.uniform(0.8, 1.3), "#7fa863", "tree", seg=8)
