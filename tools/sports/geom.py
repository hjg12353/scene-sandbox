# -*- coding: utf-8 -*-
"""体育中心 · 几何工具（圆角矩形 / 圆 / 弧环 / 构件收集器）。"""
import math

def q(v, n=2):
    return round(float(v), n)


def rr(x0, x1, y0, y1, r, seg=8):
    """圆角矩形轮廓（逆时针），跑道/内场/分道线都用它。r=0 时退化为矩形。"""
    if r <= 1e-6:
        return [[q(x0), q(y0)], [q(x1), q(y0)], [q(x1), q(y1)], [q(x0), q(y1)]]
    r = min(r, (x1 - x0) / 2.0 - 1e-6, (y1 - y0) / 2.0 - 1e-6)
    pts = [(x0 + r, y0), (x1 - r, y0)]
    for i in range(1, seg + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / seg
        pts.append((x1 - r + r * math.cos(a), y0 + r + r * math.sin(a)))
    pts.append((x1, y1 - r))
    for i in range(1, seg + 1):
        a = (math.pi / 2) * i / seg
        pts.append((x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)))
    pts.append((x0 + r, y1))
    for i in range(1, seg + 1):
        a = math.pi / 2 + (math.pi / 2) * i / seg
        pts.append((x0 + r + r * math.cos(a), y1 - r + r * math.sin(a)))
    pts.append((x0, y0 + r))
    for i in range(1, seg + 1):
        a = math.pi + (math.pi / 2) * i / seg
        pts.append((x0 + r + r * math.cos(a), y0 + r + r * math.sin(a)))
    return [[q(p[0]), q(p[1])] for p in pts]


def circ(cx, cy, r, seg=48):
    return [[q(cx + r * math.cos(2 * math.pi * i / seg)),
             q(cy + r * math.sin(2 * math.pi * i / seg))] for i in range(seg)]


def arc_band(cx, cy, r0, r1, a0, a1, seg=16):
    """弧形环带（外弧 a0→a1，内弧回程），用于罚球弧/角球弧/投掷弧。"""
    outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * i / seg),
              cy + r1 * math.sin(a0 + (a1 - a0) * i / seg)) for i in range(seg + 1)]
    inner = [(cx + r0 * math.cos(a1 - (a1 - a0) * i / seg),
              cy + r0 * math.sin(a1 - (a1 - a0) * i / seg)) for i in range(seg + 1)]
    return [[q(p[0]), q(p[1])] for p in outer + inner]


class Mod:
    def __init__(self):
        self.prims = []

    def box(self, x0, x1, y0, y1, z0, z1, c, layer, fl=None, op=None):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        p = dict(t="box", x0=q(x0), x1=q(x1), y0=q(y0), y1=q(y1),
                 z0=q(z0), z1=q(z1), c=c, layer=layer)
        if fl:
            p["fl"] = fl
        if op is not None:
            p["op"] = op
        self.prims.append(p)

    def poly(self, outer, z, c, layer, holes=None, fl=None, op=None, th=None):
        p = dict(t="poly", outer=outer, z=q(z), c=c, layer=layer)
        if holes:
            p["holes"] = [list(reversed(h)) for h in holes]
        if fl:
            p["fl"] = fl
        if op is not None:
            p["op"] = op
        if th:
            p["th"] = th
        self.prims.append(p)

    def cyl(self, x, y, r, z0, z1, c, layer, fl=None, seg=16):
        p = dict(t="cyl", x=q(x), y=q(y), r=q(r), z0=q(z0), z1=q(z1),
                 c=c, layer=layer, seg=seg)
        if fl:
            p["fl"] = fl
        self.prims.append(p)

    def bar(self, x0, x1, y0, y1, z0, z1, c, layer, fl=None):
        """细长条：地面白线、桌网等。"""
        self.box(x0, x1, y0, y1, z0, z1, c, layer, fl)
