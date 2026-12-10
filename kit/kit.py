# -*- coding: utf-8 -*-
"""场景套件 · 几何与构件

这里只有“与内容无关”的东西：坐标系（米）、几何生成、构件收集。
一栋楼、一个公园、一个展馆，都只是用这些构件拼出来的 primitives。

用法：
    from kit import Mod, blob, ribbon, rr, circ

    m = Mod()
    m.box(0, 40, 0, 30, 0, 4, "#d9a441", "massing")
    m.poly(blob(20, 20, 8, 6), 0.05, "#8cc5de", "water")
    scene_prims = m.prims          # 直接塞进 scene.json 的 primitives
"""
import math


# ---------------------------------------------------------------- 数值
def q(v, n=2):
    """统一小数位，减小 JSON 体积。"""
    return round(float(v), n)


# ---------------------------------------------------------------- 几何
def rect_pts(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rr(x0, x1, y0, y1, r, seg=8):
    """圆角矩形轮廓（逆时针）。r=0 时退化为矩形。"""
    if r <= 1e-6:
        return rect_pts(x0, x1, y0, y1)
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
    return [(q(p[0]), q(p[1])) for p in pts]


def circ(cx, cy, r, seg=32):
    return [(cx + r * math.cos(2 * math.pi * i / seg),
             cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def blob(cx, cy, rx, ry, seed=1.0, n=40, wob=0.06):
    """自然形状（湖面、草坪、花池）。"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + wob * math.sin(3 * a + seed) + 0.03 * math.cos(5 * a + seed * 2)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def ring_pts(cx, cy, r0, r1, seg=32):
    """圆环（单多边形：外圈 + 内圈回程）。"""
    return circ(cx, cy, r1, seg) + list(reversed(circ(cx, cy, r0, seg)))


def arc_band(cx, cy, r0, r1, a0, a1, seg=16):
    """弧形环带（扇形、跑道弯道）。"""
    outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * i / seg),
              cy + r1 * math.sin(a0 + (a1 - a0) * i / seg)) for i in range(seg + 1)]
    inner = [(cx + r0 * math.cos(a1 - (a1 - a0) * i / seg),
              cy + r0 * math.sin(a1 - (a1 - a0) * i / seg)) for i in range(seg + 1)]
    return outer + inner


def ribbon(points, width, closed=False):
    """折线 / 闭环 → 带状多边形。做道路、跑道、河道。"""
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


# ---------------------------------------------------------------- 构件收集
LAYERS = ("site", "massing", "detail", "label", "roof")


class Mod:
    """构件收集器：把 box / poly / cyl / 路径 累进 primitives 列表。"""

    def __init__(self):
        self.prims = []

    # -- 基本体块 -------------------------------------------------
    def box(self, x0, x1, y0, y1, z0, z1, c, layer="massing", op=None):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        p = dict(t="box", x0=q(x0), x1=q(x1), y0=q(y0), y1=q(y1),
                 z0=q(z0), z1=q(z1), c=c, layer=layer)
        if op is not None:
            p["op"] = op
        self.prims.append(p)

    def poly(self, pts, z, c, layer="site", holes=None, op=None, th=None):
        p = dict(t="poly", outer=[[q(a), q(b)] for a, b in pts], z=q(z), c=c, layer=layer)
        if holes:
            p["holes"] = [[[q(a), q(b)] for a, b in list(reversed(h))] for h in holes]
        if op is not None:
            p["op"] = op
        if th:
            p["th"] = th
        self.prims.append(p)

    def cyl(self, x, y, r, z0, z1, c, layer="detail", seg=18, op=None):
        p = dict(t="cyl", x=q(x), y=q(y), r=q(r), z0=q(z0), z1=q(z1),
                 c=c, layer=layer, seg=seg)
        if op is not None:
            p["op"] = op
        self.prims.append(p)

    def ring(self, x, y, r0, r1, z0, z1, c, layer="site", sx=1.0, sy=1.0, op=None):
        p = dict(t="ring", x=q(x), y=q(y), r0=q(r0), r1=q(r1),
                 z0=q(z0), z1=q(z1), c=c, layer=layer, sx=sx, sy=sy)
        if op is not None:
            p["op"] = op
        self.prims.append(p)

    # -- 组合 -----------------------------------------------------
    def path(self, points, width, c, layer="site", z=0.1, closed=False):
        self.poly(ribbon(points, width, closed), z, c, layer)

    def tree(self, x, y, r=3.0, h=5.0, c="#78a463"):
        """三段式树冠（低模）。"""
        self.cyl(x, y, 0.22, 0.0, 2.0, "#8a6a4a", "detail", seg=8)
        self.cyl(x, y, r, 1.8, 1.8 + h * 0.6, c, "detail", seg=10)
        self.cyl(x, y, r * 0.68, 1.8 + h * 0.5, 1.8 + h, "#8cb872", "detail", seg=10)
