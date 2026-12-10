# -*- coding: utf-8 -*-
"""公园 + 活力广场 · 几何工具（blob / 圆 / 环 / 带状路 / 构件收集器）。"""
import math

from .constants import *

def q(v, n=2):
    return round(float(v), n)


def blob(cx, cy, rx, ry, seed=1.0, n=44, wob=0.06):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + wob * math.sin(3 * a + seed) + 0.03 * math.cos(5 * a + seed * 2)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def circ(cx, cy, r, seg=28):
    return [(cx + r * math.cos(2 * math.pi * i / seg),
             cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def ring_pts(cx, cy, r0, r1, seg=28):
    outer = circ(cx, cy, r1, seg)
    inner = list(reversed(circ(cx, cy, r0, seg)))
    return outer + inner


def ribbon(points, width, closed=False):
    """折线/闭环 → 带状多边形（道路用）。"""
    n = len(points)
    left, right = [], []
    for i in range(n):
        if closed:
            p0, p1 = points[(i - 1) % n], points[(i + 1) % n]
        else:
            p0 = points[max(0, i - 1)]
            p1 = points[min(n - 1, i + 1)]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        x, y = points[i]
        left.append((x + nx * width / 2, y + ny * width / 2))
        right.append((x - nx * width / 2, y - ny * width / 2))
    return left + list(reversed(right))


class Mod:
    def __init__(self):
        self.prims = []

    def box(self, x0, x1, y0, y1, z0, z1, c, layer, op=None):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        p = dict(t="box", x0=q(x0), x1=q(x1), y0=q(y0), y1=q(y1),
                 z0=q(z0), z1=q(z1), c=c, layer=layer)
        if op is not None:
            p["op"] = op
        self.prims.append(p)

    def poly(self, pts, z, c, layer, holes=None, op=None, th=None):
        p = dict(t="poly", outer=[[q(a), q(b)] for a, b in pts], z=q(z), c=c, layer=layer)
        if holes:
            p["holes"] = [[[q(a), q(b)] for a, b in list(reversed(h))] for h in holes]
        if op is not None:
            p["op"] = op
        if th:
            p["th"] = th
        self.prims.append(p)

    def cyl(self, x, y, r, z0, z1, c, layer, seg=18, op=None):
        p = dict(t="cyl", x=q(x), y=q(y), r=q(r), z0=q(z0), z1=q(z1),
                 c=c, layer=layer, seg=seg)
        if op is not None:
            p["op"] = op
        self.prims.append(p)

    def path(self, pts, width, c, layer, z=Z_PATH, closed=False):
        self.poly(ribbon(pts, width, closed), z, c, layer)

    def tree(self, x, y, r=3.2, h=5.0, c=None):
        c = c or C_WOOD
        self.cyl(x, y, 0.22, 0.0, 2.4, "#8a6a4a", "tree", seg=8)
        self.cyl(x, y, r, 1.9, 1.9 + h * 0.62, c, "tree", seg=10)
        self.cyl(x, y, r * 0.72, 1.9 + h * 0.5, 1.9 + h, C_WOOD3, "tree", seg=10)
