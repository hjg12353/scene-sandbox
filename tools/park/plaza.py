# -*- coding: utf-8 -*-
"""活力广场 · 铺装 / 舞台 / 旱喷 / 滑板 / 市集 / 灯具。"""
import math

from .constants import *
from .geom import Mod, q, blob, circ, ring_pts, ribbon
from .park import pergola

def build_plaza(m, low=True):
    # ---- 舞台体量
    m.box(440, 560, 212, 234, 0.02, 1.2, C_STAGE, "plaza")
    m.box(440, 560, 230, 234, 1.2, 4.6, "#c9bda3", "plaza")
    m.box(560, 592, 212, 234, 0.02, 3.4, "#e2dbc9", "plaza")
    m.box(558, 594, 210, 236, 3.4, 3.9, C_ROOF2, "plaza")

    # ---- 旱喷（水池）
    m.poly(ring_pts(418, 80, 12.5, 14, 30), Z_SURF, "#cfc9bb", "plaza")
    m.poly(circ(418, 80, 12.5, 30), Z_SURF + 0.01, "#bfe0ef", "plaza")

    # ---- 滑板场底板 + 碗池
    m.box(606, 658, 76, 208, 0.02, 0.12, C_SKATE, "plaza")
    m.poly(ring_pts(632, 116, 15, 19, 24), 0.13, "#b4ae9f", "plaza")
    m.poly(circ(632, 116, 15, 24), 0.11, "#a8a294", "plaza")
    m.poly(circ(632, 116, 9, 24), 0.06, "#9a9488", "plaza")

    if low:
        m.box(438, 562, 208, 214, 1.2, 1.35, "#cfc3ab", "plaza")
        for i in range(5):
            m.box(392, 436, 212 + i * 4.4, 216.4 + i * 4.4, 0.02, 0.18 + i * 0.3,
                  "#bfe0a4", "plaza")
            m.box(564, 600, 212 + i * 4.4, 216.4 + i * 4.4, 0.02, 0.18 + i * 0.3,
                  "#bfe0a4", "plaza")
        for i in range(12):
            a = 2 * math.pi * i / 12
            m.cyl(418 + 8 * math.cos(a), 80 + 8 * math.sin(a), 0.18, Z_SURF, Z_SURF + 2.2,
                  "#e8f6fb", "plaza", seg=6, op=0.75)
        m.cyl(418, 80, 0.3, Z_SURF, Z_SURF + 3.2, "#e8f6fb", "plaza", seg=8, op=0.8)
        for (x0, y0, x1, y1, h) in [(610, 150, 622, 154, 0.55), (626, 150, 640, 154, 0.4),
                                    (610, 164, 640, 167, 0.3), (610, 176, 618, 182, 0.7),
                                    (628, 176, 636, 182, 0.5)]:
            m.box(x0, x1, y0, y1, 0.12, 0.12 + h, "#d9d3c5", "plaza")
        for i in range(4):
            m.box(610, 646, 190 + i * 3.0, 193 + i * 3.0, 0.12, 0.12 + 0.18 * (4 - i),
                  "#cfc9bb", "plaza")
        for (x0, x1, y0, y1) in [(608, 610, 160, 200), (650, 652, 160, 200)]:
            m.box(x0, x1, y0, y1, 0.12, 1.1, "#8f8a7e", "plaza")
        # 泵道
        m.box(606, 658, 216, 256, 0.02, 0.1, "#d9d3c5", "plaza")
        for i in range(3):
            m.poly(ring_pts(614 + i * 15, 236, 5, 7.5, 18), 0.11, "#b9b3a5", "plaza")
        # 市集
        pergola(m, 364, 86, 384, 146, 3.2)
        for i in range(6):
            sy = 92 + i * 8.5
            m.box(366, 369, sy, sy + 2.5, 0.02, 0.9, "#d8a878", "plaza")
            m.box(365.8, 372, sy - 0.2, sy + 2.7, 2.2, 2.3, C_ROOF2, "plaza")
            for py in (sy, sy + 2.5):
                m.box(366, 366.12, py - 0.06, py + 0.06, 0.9, 2.2, "#a8804f", "plaza")
        # 驿站
        m.box(596, 628, 238, 256, 0.02, 3.2, "#ece5d4", "plaza")
        m.box(594, 630, 236, 258, 3.2, 3.7, C_ROOF2, "plaza")
        # 高杆灯
        for (lx, ly) in [(404, 72), (572, 72), (404, 200), (572, 200), (490, 60)]:
            m.cyl(lx, ly, 0.28, 0.0, 12.0, "#8f9aa3", "light", seg=10)
            m.box(lx - 0.7, lx + 0.7, ly - 0.7, ly + 0.7, 12.0, 12.9, "#f7dc8e", "light")
        # 座椅
        for (bx, by) in [(398, 66), (592, 66), (398, 206), (592, 206), (450, 210), (530, 210)]:
            m.box(bx - 1.8, bx + 1.8, by - 0.3, by + 0.3, 0.02, 0.45, "#a8804f", "extra")
