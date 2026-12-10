# -*- coding: utf-8 -*-
"""体育中心 · 四馆场地（羽毛球 / 排球 / 网球 / 乒乓球）。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band

def court_lines(m, x0, x1, y0, y1, layer="mark", w=0.05, z=Z_CLINE):
    m.bar(x0, x1, y0 - w / 2, y0 + w / 2, z, z + 0.01, C_LINE, layer, "1F")
    m.bar(x0, x1, y1 - w / 2, y1 + w / 2, z, z + 0.01, C_LINE, layer, "1F")
    m.bar(x0 - w / 2, x0 + w / 2, y0, y1, z, z + 0.01, C_LINE, layer, "1F")
    m.bar(x1 - w / 2, x1 + w / 2, y0, y1, z, z + 0.01, C_LINE, layer, "1F")


def build_badminton(m):
    rows = [138.6, 149.2]
    cols = [48.0, 84.0, 120.0, 156.0]
    for cy0 in rows:
        for cx in cols:
            x0, x1 = cx - 6.7, cx + 6.7
            y0, y1 = cy0, cy0 + 6.1
            cy = (y0 + y1) / 2
            m.box(x0 - 2.0, x1 + 2.0, y0 - 2.0, y1 + 2.0, Z_COURT, Z_COURT + 0.008,
                  "#dfe9d6", "court", "1F")
            m.box(x0, x1, y0, y1, Z_COURT + 0.05, Z_COURT + 0.06, "#4f8a4a", "court", "1F")
            court_lines(m, x0, x1, y0, y1)
            # 单打边线
            for yy in (cy - 2.59, cy + 2.59):
                m.bar(x0, x1, yy - 0.025, yy + 0.025, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
            # 网线 / 前发球线 / 双打后发球线
            m.bar(cx - 0.03, cx + 0.03, y0, y1, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
            for xx in (cx - 1.98, cx + 1.98, x0 + 0.76, x1 - 0.76):
                m.bar(xx - 0.025, xx + 0.025, y0, y1, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
            # 中线（网到后发球线）
            for (a, b) in [(x0, cx - 1.98), (cx + 1.98, x1)]:
                m.bar(a, b, cy - 0.025, cy + 0.025, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
            # 网 + 网柱
            for yy in (cy - 3.15, cy + 3.15):
                m.cyl(cx, yy, 0.045, 0.0, 1.55, "#8a8f94", "court", "1F")
            m.box(cx - 0.012, cx + 0.012, y0 - 0.1, y1 + 0.1, 1.45, 1.55, "#f4f4ee", "court", "1F")
            m.box(cx - 0.008, cx + 0.008, y0 - 0.1, y1 + 0.1, 0.78, 1.45, "#dfe6ea",
                  "court", "1F", op=0.5)


def build_volleyball(m):
    blocks = [(30.0, 78.0), (150.0, 198.0)]
    rows = [2.5, 16.0]
    for bx0, bx1 in blocks:
        cx = (bx0 + bx1) / 2.0
        for ry in rows:
            x0, x1 = cx - 9.0, cx + 9.0
            y0, y1 = ry, ry + 9.0
            cy = (y0 + y1) / 2
            m.box(cx - 12.0, cx + 12.0, ry - 2.5, ry + 11.5,
                  Z_COURT, Z_COURT + 0.008, "#e6d2b8", "court", "1F")
            m.box(x0, x1, y0, y1, Z_COURT + 0.05, Z_COURT + 0.06, "#c96b4a", "court", "1F")
            court_lines(m, x0, x1, y0, y1)
            for xx in (cx - 3.0, cx + 3.0):
                m.bar(xx - 0.025, xx + 0.025, y0, y1, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
            # 网 + 网柱
            for yy in (cy - 5.0, cy + 5.0):
                m.cyl(cx, yy, 0.05, 0.0, 2.55, "#8a8f94", "court", "1F")
            m.box(cx - 0.012, cx + 0.012, cy - 4.5, cy + 4.5, 2.36, 2.43, "#f4f4ee", "court", "1F")
            m.box(cx - 0.008, cx + 0.008, cy - 4.5, cy + 4.5, 0.95, 2.36, "#dfe6ea",
                  "court", "1F", op=0.45)


def build_tennis(m):
    for cy in (56.9, 102.9):
        cx = 224.2
        x0, x1 = cx - 5.485, cx + 5.485
        y0, y1 = cy - 11.885, cy + 11.885
        m.box(x0 - 3.5, x1 + 3.5, y0 - 4.0, y1 + 4.0, Z_COURT, Z_COURT + 0.008,
              "#d9ead9", "court", "1F")
        m.box(x0, x1, y0, y1, Z_COURT + 0.05, Z_COURT + 0.06, "#4f7ba8", "court", "1F")
        court_lines(m, x0, x1, y0, y1)
        # 单打线
        for xx in (cx - 4.115, cx + 4.115):
            m.bar(xx - 0.025, xx + 0.025, y0, y1, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
        # 发球线 / 中线
        for yy in (cy - 6.4, cy + 6.4):
            m.bar(x0, x1, yy - 0.025, yy + 0.025, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
        m.bar(cx - 0.025, cx + 0.025, cy - 6.4, cy + 6.4, Z_CLINE, Z_CLINE + 0.01, C_LINE, "mark", "1F")
        # 网 + 网柱
        for xx in (cx - 5.485, cx + 5.485):
            m.cyl(xx, cy, 0.06, 0.0, 1.07, "#8a8f94", "court", "1F")
        m.box(cx - 5.485, cx + 5.485, cy - 0.01, cy + 0.01, 0.98, 1.07, "#f4f4ee", "court", "1F")
        m.box(cx - 5.485, cx + 5.485, cy - 0.006, cy + 0.006, 0.25, 0.98, "#dfe6ea",
              "court", "1F", op=0.45)


def build_tabletennis(m):
    cols = [5.6, 12.4, 19.2, 26.0]
    rows = [44.0, 62.0, 80.0, 98.0]
    for cx in cols:
        for cy in rows:
            x0, x1 = cx - 0.7625, cx + 0.7625
            y0, y1 = cy - 1.37, cy + 1.37
            # 球台地垫（便于读图）
            m.box(cx - 1.6, cx + 1.6, cy - 2.4, cy + 2.4, 0.13, 0.14, "#7fa3bf", "court", "1F")
            # 台面
            m.box(x0, x1, y0, y1, 0.755, 0.775, "#2f6b4f", "court", "1F")
            # 白边 + 中线
            m.bar(x0, x1, y0, y0 + 0.02, 0.775, 0.778, C_LINE, "court", "1F")
            m.bar(x0, x1, y1 - 0.02, y1, 0.775, 0.778, C_LINE, "court", "1F")
            m.bar(x0, x0 + 0.02, y0, y1, 0.775, 0.778, C_LINE, "court", "1F")
            m.bar(x1 - 0.02, x1, y0, y1, 0.775, 0.778, C_LINE, "court", "1F")
            m.bar(x0, x1, cy - 0.01, cy + 0.01, 0.775, 0.778, C_LINE, "court", "1F")
            # 网
            m.box(x0 - 0.05, x1 + 0.05, cy - 0.006, cy + 0.006, 0.775, 0.94, "#3c4a55", "court", "1F")
            # 台腿
            for xx in (x0 + 0.12, x1 - 0.2):
                for yy in (y0 + 0.12, y1 - 0.12):
                    m.box(xx, xx + 0.08, yy, yy + 0.08, 0.0, 0.755, "#5b6368", "court", "1F")
