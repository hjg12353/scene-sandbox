# -*- coding: utf-8 -*-
"""公园 + 广场 · 亭子布点。"""
import math
import random

from .constants import *
from .geom import Mod, q, blob, circ, ring_pts, ribbon
from .park import blocked

def build_pavilions(m):
    rnd = random.Random(7788)
    spots = [(56, 66, 6), (126, 152, 6), (22, 196, 6), (200, 238, 6),
             (262, 66, 6), (150, 74, 6), (48, 160, 6), (384, 226, 4), (648, 66, 4)]
    for (x, y, sides) in spots:
        px = x + rnd.uniform(-1.5, 1.5)
        py = y + rnd.uniform(-1.5, 1.5)
        if blocked(px, py, 0.5):
            continue
        pavilion(m, px, py, 2.9, sides)


def pavilion(m, x, y, r, sides=6):
    # 台基
    m.cyl(x, y, r + 0.9, 0.02, 0.32, "#e6dfcf", "pav", seg=sides)
    # 柱
    for i in range(sides):
        a = 2 * math.pi * i / sides + 0.2
        m.cyl(x + (r - 0.2) * math.cos(a), y + (r - 0.2) * math.sin(a),
              0.13, 0.32, 2.9, "#8a5a3a", "pav", seg=6)
    # 屋面（退台两层）
    m.cyl(x, y, r + 1.1, 2.9, 3.35, C_ROOF, "pav", seg=sides)
    m.cyl(x, y, r * 0.55, 3.35, 3.8, "#b5734a", "pav", seg=sides)
    m.cyl(x, y, 0.22, 3.8, 4.5, "#6b4f34", "pav", seg=8)
