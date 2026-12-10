# -*- coding: utf-8 -*-
"""体育中心 · 体量：屋面 / 外墙 / 入口雨棚 / 场地。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band

def build_base_volume(m):
    """体量：四馆屋面、中央屋面、1F/2F 围护、入口雨棚、四角、灯柱。"""
    # ---- 四馆屋面（12m）
    hall_roofs = [
        (-0.6, W + 0.6, TY1, D + 0.6),     # 北
        (-0.6, W + 0.6, -0.6, TY0),        # 南
        (TX1, W + 0.6, TY0, TY1),          # 东
        (-0.6, TX0, TY0, TY1),             # 西
    ]
    for (x0, x1, y0, y1) in hall_roofs:
        m.box(x0, x1, y0, y1, Z_HALL_ROOF - 0.5, Z_HALL_ROOF, C_ROOF, "roof", "roof")
    # 外圈女儿墙
    for (x0, x1, y0, y1) in [(-0.6, W + 0.6, -1.0, -0.2), (-0.6, W + 0.6, D + 0.2, D + 1.0),
                             (-1.0, -0.2, -0.6, D + 0.6), (W + 0.2, W + 1.0, -0.6, D + 0.6)]:
        m.box(x0, x1, y0, y1, Z_HALL_ROOF, Z_HALL_ROOF + 0.9, "#e9e6de", "roof", "roof")
    # 四馆屋面采光带（正对球场）
    for (x0, x1, y0, y1) in [
        (TX0 + 6, TX1 - 6, 138.0, 141.0), (TX0 + 6, TX1 - 6, 146.0, 149.0),
        (TX0 + 6, TX1 - 6, 8.0, 11.0), (TX0 + 6, TX1 - 6, 22.0, 25.0),
        (214.0, 217.0, TY0 + 10, TY1 - 10), (228.0, 231.0, TY0 + 10, TY1 - 10),
        (8.0, 11.0, TY0 + 8, TY0 + 40), (22.0, 25.0, TY0 + 8, TY0 + 40),
    ]:
        m.box(x0, x1, y0, y1, Z_HALL_ROOF, Z_HALL_ROOF + 0.12, "#bfe0ef", "roof", "roof", op=0.55)

    # ---- 中央 24m 大跨屋面（四周出挑 5m）
    rx0, rx1 = TX0 - 5.0, TX1 + 5.0
    ry0, ry1 = TY0 - 6.0, TY1 + 6.0
    m.box(rx0, rx1, ry0, ry1, Z_ARENA_ROOF - 0.45, Z_ARENA_ROOF, C_ROOF2, "roof", "roof")
    # 深色檐口压边（强化 24m 体量）
    for (x0, x1, y0, y1) in [(rx0, rx1, ry0, ry0 + 0.9), (rx0, rx1, ry1 - 0.9, ry1),
                             (rx0, rx0 + 0.9, ry0, ry1), (rx1 - 0.9, rx1, ry0, ry1)]:
        m.box(x0, x1, y0, y1, Z_ARENA_ROOF - 0.45, Z_ARENA_ROOF + 0.9, "#6f7d89", "roof", "roof")
    # 屋面分格带
    for i in range(1, 6):
        x = rx0 + (rx1 - rx0) * i / 6.0
        m.box(x - 0.2, x + 0.2, ry0 + 0.9, ry1 - 0.9, Z_ARENA_ROOF, Z_ARENA_ROOF + 0.1, "#b9c3cc", "roof", "roof")
    # 采光带
    for yy0, yy1 in [(54.0, 62.0), (98.0, 106.0)]:
        m.box(TX0 + 8, TX1 - 8, yy0, yy1, Z_ARENA_ROOF, Z_ARENA_ROOF + 0.10, "#bfe0ef",
              "roof", "roof", op=0.55)
    # 中央凸起采光冠
    lx0, lx1 = TX0 + 58, TX1 - 58
    m.box(lx0, lx1, CY - 9.0, CY + 9.0, Z_ARENA_ROOF, Z_ARENA_ROOF + 1.7, "#bfe0ef",
          "roof", "roof", op=0.40)
    for (x0, x1, y0, y1) in [(lx0, lx1, CY - 9.2, CY - 8.9), (lx0, lx1, CY + 8.9, CY + 9.2),
                             (lx0 - 0.2, lx0 + 0.1, CY - 9.0, CY + 9.0),
                             (lx1 - 0.1, lx1 + 0.2, CY - 9.0, CY + 9.0)]:
        m.box(x0, x1, y0, y1, Z_ARENA_ROOF, Z_ARENA_ROOF + 1.7, "#8f9aa3", "roof", "roof")

    # ---- 1F 围护（玻璃幕墙，入口处断开）
    south = [(0.0, 4.5), (25.5, 104.0), (136.0, W)]
    for a, b in south:
        m.box(a, b, -0.22, 0.22, 0.0, H1, "#bfe0ef", "facade", "1F", op=0.42)
    east = [(0.0, 69.0), (91.0, D)]
    for a, b in east:
        m.box(W - 0.22, W + 0.22, a, b, 0.0, H1, "#bfe0ef", "facade", "1F", op=0.42)
    west = [(0.0, 69.0), (91.0, D)]
    for a, b in west:
        m.box(-0.22, 0.22, a, b, 0.0, H1, "#bfe0ef", "facade", "1F", op=0.42)
    north = [(0.0, 104.0), (136.0, W)]
    for a, b in north:
        m.box(a, b, D - 0.22, D + 0.22, 0.0, 2.2, "#e9e3d5", "facade", "1F")
        m.box(a, b, D - 0.22, D + 0.22, 2.2, 5.4, "#bfe0ef", "facade", "1F", op=0.42)
        m.box(a, b, D - 0.22, D + 0.22, 5.4, H1, "#e9e3d5", "facade", "1F")

    # ---- 2F/四馆外墙 6–12m 实墙 + 水平带窗
    for (x0, x1, y0, y1) in [
        (-0.25, W + 0.25, -0.25, 0.25),
        (-0.25, W + 0.25, D - 0.25, D + 0.25),
        (-0.25, 0.25, 0.0, D),
        (W - 0.25, W + 0.25, 0.0, D),
    ]:
        m.box(x0, x1, y0, y1, H1, 7.2, C_CLAD, "facade", "2F")
        m.box(x0, x1, y0, y1, 7.2, 8.6, "#bfe0ef", "facade", "2F", op=0.45)
        m.box(x0, x1, y0, y1, 8.6, Z_HALL_ROOF, C_CLAD, "facade", "2F")

    # ---- 中央赛场 12–24m 玻璃高窗 + 深色檐带
    for (x0, x1, y0, y1) in [
        (TX0 - 0.3, TX1 + 0.3, TY0 - 0.3, TY0 + 0.3),
        (TX0 - 0.3, TX1 + 0.3, TY1 - 0.3, TY1 + 0.3),
        (TX0 - 0.3, TX0 + 0.3, TY0, TY1),
        (TX1 - 0.3, TX1 + 0.3, TY0, TY1),
    ]:
        m.box(x0, x1, y0, y1, Z_HALL_ROOF, 20.6, "#c6e2f0", "facade", "2F", op=0.30)
        m.box(x0, x1, y0, y1, 20.6, Z_ARENA_ROOF, "#7f8b96", "facade", "2F")

    # ---- 入口雨棚
    canopy(m, 104.5, 135.5, 0.0, -7.0, 5.6, 6.5)          # 南主入口
    canopy(m, 4.0, 26.0, 0.0, -5.0, 4.4, 5.2)             # 西南票务入口
    canopy(m, 69.5, 90.5, W, 6.5, 5.6, 6.5)               # 东入口
    canopy(m, 69.5, 90.5, 0.0, -6.5, 5.6, 6.5)            # 西入口
    canopy(m, 104.5, 135.5, D, 6.0, 5.4, 6.2)             # 北运动员入口

    # ---- 灯柱
    for (x, y) in [(-9.0, -9.0), (W + 9.0, -9.0), (-9.0, D + 9.0), (W + 9.0, D + 9.0)]:
        m.cyl(x, y, 0.55, 0.0, 26.0, "#aeb7bf", "light")
        m.box(x - 0.7, x + 0.7, y - 0.7, y + 0.7, 26.0, 27.6, "#8f9aa3", "light")

    # ---- 场地台阶/散水
    m.box(-1.6, W + 1.6, -1.6, 0.0, -0.22, 0.02, "#ded6c4", "site")
    m.box(-1.6, W + 1.6, D, D + 1.6, -0.22, 0.02, "#ded6c4", "site")
    m.box(-1.6, 0.0, -1.6, D + 1.6, -0.22, 0.02, "#ded6c4", "site")
    m.box(W, W + 1.6, -1.6, D + 1.6, -0.22, 0.02, "#ded6c4", "site")
    m.box(60.0, 180.0, -20.0, 0.0, -0.24, 0.0, "#e3ddcd", "site")


def canopy(m, x0, x1, y, depth, z0, z1):
    yy0, yy1 = (y + depth, y) if depth < 0 else (y, y + depth)
    m.box(x0, x1, yy0, yy1, z0, z1, "#eae5da", "roof", "roof")
    m.box(x0, x1, yy0, yy1, z0 - 0.45, z0, "#cfc9bb", "roof", "roof")
    for xx in (x0 + 1.5, x1 - 1.5):
        m.cyl(xx, (yy0 + yy1) / 2.0, 0.22, 0.0, z0, "#9aa5ad", "facade", "1F")


def build_facade_detail(m):
    """外墙竖梃/壁柱：让玻璃幕墙和实墙有尺度感。"""
    for x in range(0, 241, 6):
        if 4 <= x <= 26 or 104 <= x <= 136:
            continue
        for (y0, y1) in [(-0.34, 0.34), (D - 0.34, D + 0.34)]:
            m.box(x - 0.1, x + 0.1, y0, y1, 0.0, H1, "#7f8b96", "facade", "1F")
            m.box(x - 0.22, x + 0.22, y0 - 0.05, y1 + 0.05, H1, Z_HALL_ROOF, "#dad5c8", "facade", "2F")
    for y in range(0, 161, 6):
        if 69 <= y <= 91:
            continue
        for (x0, x1) in [(-0.34, 0.34), (W - 0.34, W + 0.34)]:
            m.box(x0, x1, y - 0.1, y + 0.1, 0.0, H1, "#7f8b96", "facade", "1F")
            m.box(x0 - 0.05, x1 + 0.05, y - 0.22, y + 0.22, H1, Z_HALL_ROOF, "#dad5c8", "facade", "2F")


def build_site(m):
    """场地：铺装、南/东停车场（300 辆）、行道树、旗杆。"""
    m.box(-28, W + 28, -28, D + 28, -0.30, -0.22, "#d5cdbb", "site")
    # 南停车场（两排，约 220 位）
    m.box(-26, 266, -28, -6, -0.30, -0.19, "#b7b1a3", "site")
    for i in range(56):
        x = -24 + i * 5.2
        for (yy0, yy1) in [(-26.4, -21.4), (-17.4, -12.4)]:
            m.box(x, x + 0.14, yy0, yy1, -0.17, -0.15, "#f2f0ea", "site")
    # 东停车场（两排，约 80 位）
    m.box(244, 268, -6, 150, -0.30, -0.19, "#b7b1a3", "site")
    for i in range(30):
        y = -4 + i * 5.2
        for (xx0, xx1) in [(245.0, 250.0), (260.0, 265.0)]:
            m.box(xx0, xx1, y, y + 0.14, -0.17, -0.15, "#f2f0ea", "site")
    # 南入口落客/广场
    m.box(96.0, 144.0, -12.0, -2.4, -0.22, -0.16, "#c9c1ae", "site")
    # 行道树
    for (x, y) in [(-20, -8), (40, -8), (90, -8), (150, -8), (200, -8), (250, -8),
                   (-24, 40), (-24, 80), (-24, 120), (264, 30), (264, 90), (264, 140),
                   (-20, 172), (80, 172), (160, 172), (240, 172)]:
        m.cyl(x, y, 0.22, -0.20, 2.6, "#8a6a4a", "site")
        m.cyl(x, y, 2.2, 2.4, 5.8, "#6f9a5a", "site", seg=10)
    # 旗杆
    for x in (112.0, 120.0, 128.0):
        m.cyl(x, -9.5, 0.12, -0.20, 11.0, "#c6ccd2", "site")
        m.box(x, x + 2.2, -9.65, -9.35, 9.6, 10.8, "#c0504d", "site")
