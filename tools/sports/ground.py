# -*- coding: utf-8 -*-
"""体育中心 · 场地与看台。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band

def build_ground(m):
    """场地：跑道环形、内场草坪、足球场底面、看台。"""
    # 中央赛场底色（跑道圆角外的四个角）
    m.box(TX0, TX1, TY0, TY1, 0.01, 0.045, "#e4dece", "field", "1F")

    # 内场草坪 157.39 × 73（圆角 36.5）
    m.poly(rr(IX0, IX1, IY0, IY1, INNER_R), Z_GRASS, C_GRASS, "field", fl="1F")

    # 跑道环形：外 46.26 / 内 36.5，直道 84.39
    m.poly(rr(TX0, TX1, TY0, TY1, OUTER_R), Z_TRACK, C_TRACK, "track",
           holes=[rr(IX0, IX1, IY0, IY1, INNER_R)], fl="1F")

    # 足球场底面
    m.poly(rr(FX0, FX1, FY0, FY1, 0.0), Z_PITCH, C_PITCH, "field", fl="1F")

    # 南北伸缩看台（基础模型只做台阶体量）
    stand(m, "N", 6, x0=30.0, x1=210.0)
    stand(m, "S", 5, x0=30.0, x1=210.0)


def stand(m, side, rows, x0, x1):
    """看台：side=N 时从跑道北沿向北起坡，side=S 时从南沿向南起坡。"""
    depth = 0.78
    if side == "N":
        edge, sgn = TY1, 1.0
    else:
        edge, sgn = TY0, -1.0
    for i in range(rows):
        ya = edge + sgn * i * depth
        yb = edge + sgn * (i + 1) * depth
        y0, y1 = min(ya, yb), max(ya, yb)
        h = 0.42 * (i + 1)
        m.box(x0, x1, y0, y1, 0.02, h, C_TIER, "seat", "1F")
        # 座席条（避开每 30m 的走道）
        seg = (x1 - x0) / 6.0
        for k in range(6):
            sx0 = x0 + k * seg + 0.8
            sx1 = x0 + (k + 1) * seg - 0.8
            sy0 = y0 + (0.06 if side == "N" else depth - 0.62)
            m.box(sx0, sx1, sy0, sy0 + 0.56, h, h + 0.10, C_SEAT, "seat", "1F")
            m.box(sx0, sx1, sy0, sy0 + 0.12, h + 0.10, h + 0.46, C_SEAT, "seat", "1F")
