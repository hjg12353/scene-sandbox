# -*- coding: utf-8 -*-
"""体育中心 · 跑道 / 足球场 / 田赛区。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band

def build_track_detail(m):
    # 分道线 9 条（0.05 宽）
    for i in range(LANES + 1):
        r = INNER_R + i * LANE_W
        if r - 0.03 <= 0:
            continue
        m.poly(rr(CX - STRAIGHT / 2 - r - 0.03, CX + STRAIGHT / 2 + r + 0.03,
                  CY - r - 0.03, CY + r + 0.03, r + 0.03),
               Z_LANE, C_LINE, "mark",
               holes=[rr(CX - STRAIGHT / 2 - r + 0.03, CX + STRAIGHT / 2 + r - 0.03,
                         CY - r + 0.03, CY + r - 0.03, r - 0.03)], fl="1F")
    # 内场路缘
    m.poly(rr(IX0 - 0.35, IX1 + 0.35, IY0 - 0.35, IY1 + 0.35, INNER_R + 0.35),
           Z_TRACK + 0.08, "#e9e5d8", "mark",
           holes=[rr(IX0, IX1, IY0, IY1, INNER_R)], fl="1F")
    # 起终点线（北直道东端）
    m.bar(SX1 - 0.06, SX1 + 0.06, IY1, TY1, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    # 200m 起点
    m.bar(SX0 - 0.06, SX0 + 0.06, IY1, TY1, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    # 道次号（每道两处短标记）
    for i in range(LANES):
        y = IY1 + (i + 0.5) * LANE_W
        m.bar(SX1 + 2.0, SX1 + 2.6, y - 0.06, y + 0.06, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        m.bar(SX1 + 4.2, SX1 + 4.8, y - 0.06, y + 0.06, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")

    # ---- 田赛区（西/东内场边）
    # 跳远：助跑道 40×1.25 + 沙坑 8×2.75
    m.box(60.0, 61.25, 58.0, 98.0, Z_LINE, Z_LINE + 0.008, "#c2643f", "mark", "1F")
    m.box(57.6, 60.4, 49.0, 57.0, Z_LINE, Z_LINE + 0.03, "#e8d9b5", "mark", "1F")
    m.box(57.6, 60.4, 49.0, 49.1, Z_LINE + 0.03, Z_LINE + 0.04, "#f7f4ea", "mark", "1F")
    m.box(57.6, 60.4, 56.9, 57.0, Z_LINE + 0.03, Z_LINE + 0.04, "#f7f4ea", "mark", "1F")
    # 铅球：投掷圈 + 扇形边线（只画边线，不铺白面）
    m.poly(circ(190.0, 60.0, 1.35, 28), Z_LINE, "#c9c2b2", "mark", fl="1F")
    m.poly(circ(190.0, 60.0, 1.07, 28), Z_LINE + 0.02, "#b7ae9c", "mark", fl="1F")
    for a in (math.radians(-64), math.radians(64)):
        m.poly(arc_band(190.0, 60.0, 1.4, 17.0, a - 0.004, a + 0.004, 4),
               Z_LINE, C_LINE, "mark", fl="1F")
    m.poly(arc_band(190.0, 60.0, 16.8, 17.0, math.radians(-64), math.radians(64), 16),
           Z_LINE, C_LINE, "mark", fl="1F")
    # 标枪：助跑道 + 投掷弧
    m.box(192.0, 193.5, 72.0, 108.0, Z_LINE, Z_LINE + 0.008, "#c2643f", "mark", "1F")
    m.poly(arc_band(192.75, 108.0, 7.8, 8.0, math.radians(0), math.radians(180), 14),
           Z_LINE + 0.002, C_LINE, "mark", fl="1F")
    # 跳高：半圆助跑 + 落地区
    m.poly(circ(54.0, 52.0, 4.2, 24), Z_LINE + 0.002, "#9ec27f", "mark", fl="1F")
    m.box(48.0, 60.0, 53.4, 56.6, Z_LINE + 0.004, Z_LINE + 0.02, "#d8c9a8", "mark", "1F")


def build_pitch(m):
    """足球场：割草条纹 + 全部标线 + 球门。"""
    # 割草条纹
    n = 10
    for i in range(n):
        x0 = FX0 + (FX1 - FX0) * i / n
        x1 = FX0 + (FX1 - FX0) * (i + 1) / n
        if i % 2:
            m.poly(rr(x0, x1, FY0, FY1, 0.0), Z_STRIPE, C_PITCH2, "field", fl="1F")
    w = 0.12
    # 边线/端线
    m.bar(FX0, FX1, FY0 - w / 2, FY0 + w / 2, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    m.bar(FX0, FX1, FY1 - w / 2, FY1 + w / 2, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    m.bar(FX0 - w / 2, FX0 + w / 2, FY0, FY1, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    m.bar(FX1 - w / 2, FX1 + w / 2, FY0, FY1, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    # 中线 / 中圈 / 中点
    m.bar(CX - w / 2, CX + w / 2, FY0, FY1, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
    m.poly(arc_band(CX, CY, 9.15 - w / 2, 9.15 + w / 2, 0, 2 * math.pi, 40),
           Z_LINE, C_LINE, "mark", fl="1F")
    m.poly(circ(CX, CY, 0.18, 12), Z_LINE + 0.004, C_LINE, "mark", fl="1F")

    # 禁区 / 球门区 / 罚球点 / 罚球弧
    for s in (-1, 1):
        gx = FX0 if s < 0 else FX1
        pa_w, pa_d = 40.32, 16.5
        m.bar(min(gx, gx - s * pa_d), max(gx, gx - s * pa_d), CY - pa_w / 2 - w / 2,
              CY - pa_w / 2 + w / 2, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        m.bar(min(gx, gx - s * pa_d), max(gx, gx - s * pa_d), CY + pa_w / 2 - w / 2,
              CY + pa_w / 2 + w / 2, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        m.bar(gx - s * pa_d - w / 2, gx - s * pa_d + w / 2, CY - pa_w / 2, CY + pa_w / 2,
              Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        ga_w, ga_d = 18.32, 5.5
        m.bar(min(gx, gx - s * ga_d), max(gx, gx - s * ga_d), CY - ga_w / 2 - w / 2,
              CY - ga_w / 2 + w / 2, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        m.bar(min(gx, gx - s * ga_d), max(gx, gx - s * ga_d), CY + ga_w / 2 - w / 2,
              CY + ga_w / 2 + w / 2, Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        m.bar(gx - s * ga_d - w / 2, gx - s * ga_d + w / 2, CY - ga_w / 2, CY + ga_w / 2,
              Z_LINE, Z_LINE + 0.012, C_LINE, "mark", "1F")
        px = gx - s * 11.0
        m.poly(circ(px, CY, 0.12, 10), Z_LINE + 0.004, C_LINE, "mark", fl="1F")
        a = math.acos(min(1.0, (16.5 - 11.0) / 9.15))
        if s < 0:
            m.poly(arc_band(px, CY, 9.15 - w / 2, 9.15 + w / 2,
                            -a, a, 14), Z_LINE, C_LINE, "mark", fl="1F")
        else:
            m.poly(arc_band(px, CY, 9.15 - w / 2, 9.15 + w / 2,
                            math.pi - a, math.pi + a, 14), Z_LINE, C_LINE, "mark", fl="1F")
        goal(m, gx, s)

    # 角球弧
    for gx in (FX0, FX1):
        for gy in (FY0, FY1):
            a0 = math.radians(0) if gx == FX1 else math.radians(90)
            m.poly(arc_band(gx, gy, 0.0, 1.0, a0, a0 + math.pi / 2, 8),
                   Z_LINE, C_LINE, "mark", fl="1F")


def goal(m, gx, s):
    """球门：7.32×2.44，门柱 + 横梁 + 球网。"""
    y0, y1 = CY - 3.66, CY + 3.66
    gd = 2.0 * (-s)
    for yy in (y0, y1):
        m.box(gx - 0.06, gx + 0.06, yy - 0.06, yy + 0.06, Z_LINE, 2.44, "#f4f4f0", "mark", "1F")
        m.box(gx - 0.05, gx + 0.05, yy - 0.05, yy + 0.05, 2.32, 2.44, "#eaeae2", "mark", "1F")
    m.box(gx - 0.06, gx + 0.06, y0, y1, 2.32, 2.44, "#f4f4f0", "mark", "1F")
    nx0, nx1 = (gx, gx + gd) if gd > 0 else (gx + gd, gx)
    m.box(nx0, nx1, y0, y1, 0.1, 2.32, "#c9d6dd", "mark", "1F", op=0.28)
