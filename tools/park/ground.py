# -*- coding: utf-8 -*-
"""公园 + 活力广场 · 地面 / 步行带。"""
import math

from .constants import *
from .geom import Mod, q, blob, circ, ring_pts, ribbon

def build_ground(m):
    # 北侧步行带
    m.box(0, W, 0, 30, Z_PAVE - 0.01, Z_PAVE + 0.01, "#e6e0cf", "ground")
    # 公园草坪底 + 割草纹
    m.box(0, 340, 30, 260, 0.01, 0.02, C_LAWN, "lawn")
    for i in range(0, 340, 16):
        m.box(i, min(340, i + 8), 30, 260, 0.021, 0.026, C_LAWN3, "lawn")
    # 广场绿地底
    m.box(340, 660, 30, 260, 0.01, 0.02, C_LAWN, "lawn")
    # 林地暗色地被
    m.poly(blob(18, 165, 26, 92, seed=3.1), 0.03, "#93b47c", "lawn")
    m.poly(blob(170, 252, 170, 12, seed=2.3), 0.03, "#93b47c", "lawn")
    m.poly(blob(332, 150, 14, 90, seed=1.3), 0.03, "#93b47c", "lawn")
    # 主广场硬地
    m.box(390, 600, 60, 212, Z_PAVE - 0.015, Z_PAVE, C_PAVE, "plaza")
    # 广场铺装分格
    y = 70
    while y < 212:
        m.box(390, 600, y, y + 0.35, Z_PAVE, Z_PAVE + 0.006, "#dcd6c8", "plaza")
        y += 12
    x = 400
    while x < 600:
        m.box(x, x + 0.3, 60, 212, Z_PAVE, Z_PAVE + 0.006, "#e0dacb", "plaza")
        x += 12
    # 中心圆环铺装
    m.poly(ring_pts(490, 136, 38, 44), Z_PAVE + 0.008, "#ece5d5", "plaza")
    m.poly(ring_pts(490, 136, 26, 29), Z_PAVE + 0.008, "#d8cdb8", "plaza")
    m.poly(circ(490, 136, 10, 24), Z_PAVE + 0.008, C_PAVE2, "plaza")
    # 广场舞区（浅色铺装 + 红褐镶边）
    m.box(424, 556, 96, 184, Z_PAVE, Z_PAVE + 0.006, "#f0eade", "plaza")
    for (a, b, cc, dd) in [(424, 556, 96, 97.2), (424, 556, 182.8, 184),
                           (424, 425.2, 96, 184), (554.8, 556, 96, 184)]:
        m.box(a, b, cc, dd, Z_PAVE + 0.006, Z_PAVE + 0.012, "#c9a07a", "plaza")
    # 广场花池
    for (px, py) in [(400, 66), (576, 66), (400, 200), (576, 200)]:
        m.box(px - 6, px + 6, py - 3, py + 3, 0.02, 0.55, "#9ec27f", "plaza")
    # 旗杆
    for i in range(6):
        m.cyl(470 + i * 8, 208, 0.16, 0.02, 9.0, "#c6ccd2", "plaza", seg=8)
        m.box(470 + i * 8, 472 + i * 8, 207.8, 208.2, 7.4, 8.4, "#c0504d", "plaza")
    # 南入口广场（公园）
    m.box(76, 184, 26, 52, Z_PAVE - 0.01, Z_PAVE + 0.01, C_PAVE, "ground")
    # 广场南落客
    m.box(430, 580, 30, 40, Z_PAVE - 0.01, Z_PAVE + 0.005, C_PAVE2, "ground")


def build_promenade(m):
    for x in range(14, 660, 26):
        m.tree(x, 15, 2.8, 4.6)
    for x in range(24, 150, 14):
        m.cyl(x, 24, 0.7, 0.02, 0.75, "#c9a06a", "extra", seg=10)
        for (dx, dy) in [(-1.3, 0), (1.3, 0), (0, 1.3), (0, -1.3)]:
            m.cyl(x + dx, 24 + dy, 0.22, 0.02, 0.45, "#a8804f", "extra", seg=8)
