# -*- coding: utf-8 -*-
"""城市公园 + 活力广场 · 方案蓝图（v2）

一环 · 三境 · 十二景
  公园 340×230m ≈ 7.8ha｜广场 300×230m ≈ 6.9ha
  图纸：平面（2.5px/m）+ 两张剖面 + 十二景索引 + 时段使用表 + 指标/用地/案例

输出：park_plan.png（2800×1800）
"""
import math
import pathlib
import random
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = ROOT
DIST = ROOT / "dist"
PLANS = ROOT / "plans"
BUILD = ROOT / "buildings"

# ---------------------------------------------------------------- 画布 / 坐标
CW, CH = 2800, 1800
SC = 2.5
VX0, VX1 = 20, 720          # 视图范围（x）
VY0, VY1 = 235, 515         # 视图范围（y）
OX = 60 - VX0 * SC
OY = 865 + VY0 * SC

FONT = [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"]


def font(size):
    size = int(round(size))
    for p in FONT:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def P(x, y):
    return (OX + x * SC, OY - y * SC)


def W_(m):
    return max(1, int(round(m * SC)))


# ---------------------------------------------------------------- 颜色
C_BG = "#eef2f6"
C_PAPER = "#ffffff"
C_INK = "#17222e"
C_SUB = "#54626f"
C_MUTED = "#8794a1"
C_LINE = "#dde3e8"

C_LAWN = "#b4d79a"
C_LAWN2 = "#a9cf8d"
C_WOOD = "#78a463"
C_WOOD2 = "#5f8a4e"
C_WOOD3 = "#94bb7a"
C_WATER = "#8cc5de"
C_WATER2 = "#a6d4e7"
C_PATH = "#efe3cc"
C_RUN = "#c2643f"
C_RUN2 = "#d98a6b"
C_PAVE = "#e8e2d5"
C_PAVE2 = "#ded7c7"
C_PAVE3 = "#f1ece0"
C_STONE = "#c8c2b3"
C_PLAY = "#f0c49a"
C_SAND = "#eedcb6"
C_ROOF = "#a9623c"
C_ROOF2 = "#c07a4e"
C_STAGE = "#d6c9b0"
C_SKATE = "#c6c0b2"
C_BUILD = "#dfe4e8"
C_BUILD_L = "#9aa5b0"
C_LBL = "#20303d"

# 分区范围
PARK = (40, 380, 270, 500)
PLAZA = (400, 700, 270, 500)
LINK = (380, 400, 270, 500)
MALL = (40, 182.8, 80, 222.8)
SPORT = (300, 540, 80, 240)


# ---------------------------------------------------------------- 基础绘图
def rr(d, x0, y0, x1, y1, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([P(x0, y1), P(x1, y0)], radius=r * SC,
                        fill=fill, outline=outline, width=width)


def box(d, x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([P(x0, y1), P(x1, y0)], fill=fill, outline=outline, width=width)


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([P(x, y) for x, y in pts], fill=fill, outline=outline, width=width)


def circ(d, x, y, r, fill=None, outline=None, width=1):
    c = P(x, y)
    d.ellipse([c[0] - r * SC, c[1] - r * SC, c[0] + r * SC, c[1] + r * SC],
              fill=fill, outline=outline, width=width)


def line(d, pts, width_m, color, joint="curve"):
    d.line([P(x, y) for x, y in pts], fill=color, width=W_(width_m), joint=joint)


def text(d, x, y, s, size=14, color=C_INK, anchor="lm"):
    d.text((x, y), s, font=font(size), fill=color, anchor=anchor)


def blob(cx, cy, rx, ry, seed=1.0, n=44, wob=0.06):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + wob * math.sin(3 * a + seed) + 0.03 * math.cos(5 * a + seed * 2)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def tree_circle(d, x, y, r, fill=C_WOOD, rim=C_WOOD2):
    circ(d, x, y, r, fill=fill, outline=rim, width=2)
    c = P(x, y)
    d.ellipse([c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2], fill=rim)


def tree_mass(d, cx, cy, rx, ry, n, rmin=2.4, rmax=4.4, seed=1, fill=C_WOOD, rim=C_WOOD2):
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr_ = math.sqrt(rnd.random())
        x = cx + rx * rr_ * math.cos(a)
        y = cy + ry * rr_ * math.sin(a)
        tree_circle(d, x, y, rnd.uniform(rmin, rmax), fill, rim)


def tree_symbol(d, x, y, r=8, fill="#e4efd9"):
    c = P(x, y)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=fill, outline=C_WOOD2, width=1)
    d.line([c[0], c[1] - r + 2, c[0], c[1] + r - 2], fill=C_WOOD2, width=1)
    d.line([c[0] - r + 2, c[1], c[0] + r - 2, c[1]], fill=C_WOOD2, width=1)


def bench(d, x, y, w=1.8, color="#a8804f"):
    box(d, x - w / 2, y - 0.18, x + w / 2, y + 0.18, fill=color, outline=None)


def pavilion(d, x, y, s=5.0, sides=6, rot=0.2, roof=C_ROOF, base="#f1ebdd"):
    circ(d, x, y, s * 0.72, fill=base, outline="#c2b394", width=1)
    pts = []
    for i in range(sides):
        a = rot + 2 * math.pi * i / sides
        pts.append((x + s * 0.52 * math.cos(a), y + s * 0.52 * math.sin(a)))
    poly(d, pts, fill=None, outline=roof, width=2)
    circ(d, x, y, 0.7, fill=roof)


def pergola(d, x0, y0, x1, y1, color=C_ROOF2):
    box(d, x0, y0, x1, y1, fill="#f4ead6", outline=color, width=2)
    step = 1.1
    x = x0 + step
    while x < x1:
        line(d, [(x, y0), (x, y1)], 0.18, color)
        x += step


def badge(d, n, x, y, r=15, fill="#c2643f"):
    c = P(x, y)
    d.ellipse([c[0] - r - 2, c[1] - r - 2, c[0] + r + 2, c[1] + r + 2], fill="#ffffff")
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=fill)
    d.text((c[0], c[1] + 1), str(n), font=font(15), fill="#ffffff", anchor="mm")


# ---------------------------------------------------------------- 平面：底图
def draw_base(d):
    # 场地
    box(d, VX0, VY0, VX1, VY1, fill="#e7ecdc", outline=None)
    # 道路
    box(d, VX0, 10, VX1, 28, fill="#b8b2a5", outline=None)
    box(d, 236, VY0, 258, 268, fill="#b8b2a5", outline=None)
    line(d, [(VX0, 19), (VX1, 19)], 0.7, "#f4f1e8")
    line(d, [(247, VY0), (247, 268)], 0.7, "#f4f1e8")
    # 建筑（现状）
    for (x0, x1, y0, y1, name) in [(MALL[0], MALL[1], MALL[2], MALL[3], "商业综合体"),
                                   (SPORT[0], SPORT[1], SPORT[2], SPORT[3], "体育中心")]:
        box(d, x0, y0, x1, y1, fill=C_BUILD, outline=C_BUILD_L, width=2)
        text(d, *P((x0 + x1) / 2, (y0 + y1) / 2), name, 15, "#7d8a96", "mm")
    # 建筑北边界（本方案起点）
    for (a, b) in [(40, 182.8), (300, 540)]:
        line(d, [(a, 240), (b, 240)], 0.5, "#a8b0b8")


# ---------------------------------------------------------------- 平面：公园
def draw_promenade(d):
    """建筑与公园之间的北侧步行带（商业外摆 + 市集外延）。"""
    box(d, 40, 240, 700, 270, fill="#e6e0cf", outline=None)
    for x in range(58, 700, 26):
        tree_symbol(d, x, 250, 6)
    for x in range(70, 176, 12):
        box(d, x, 260, x + 6, 265, fill="#c9a06a", outline="#a8804f")
    text(d, *P(300, 263), "北侧步行带 · 商业外摆 · 市集外延", 11, "#8a7a5a", "mm")


def draw_park(d):
    x0, x1, y0, y1 = PARK
    box(d, x0, y0, x1, y1, fill=C_LAWN, outline=None)
    # 草坪纹理（割草条纹）
    x = x0 + 8
    while x < x1:
        d.line([P(x, y0), P(x, y1)], fill="#aacf8e", width=W_(4.0))
        x += 16
    # 外围密林
    tree_mass(d, 62, 392, 20, 92, 30, 2.6, 4.4, 11)
    tree_mass(d, 210, 494, 168, 8, 34, 2.4, 4.0, 12)
    tree_mass(d, 366, 392, 12, 92, 18, 2.4, 4.0, 13)
    tree_mass(d, 160, 286, 118, 12, 16, 2.4, 3.8, 14)
    # ---- 湖面
    water = blob(134, 350, 44, 31, seed=1.7)
    poly(d, water, fill=C_WATER, outline="#5f9fbc", width=2)
    poly(d, blob(134, 350, 34, 23, seed=1.7), fill=C_WATER2, outline=None)
    # 涟漪
    for r in (10, 18, 26):
        c = P(132, 352)
        d.ellipse([c[0] - r * SC * 0.6, c[1] - r * SC * 0.3,
                   c[0] + r * SC * 0.6, c[1] + r * SC * 0.3],
                  outline="#bfe0ee", width=1)
    # 曲桥（穿湖）
    line(d, [(84, 338), (108, 346), (136, 353), (166, 359)], 3.0, "#b98a58")
    line(d, [(84, 338), (108, 346), (136, 353), (166, 359)], 0.25, "#8f6335")
    # 环湖栈道
    line(d, [(168, 326), (176, 360), (150, 388), (106, 390), (78, 374)], 2.0, "#b98a58")
    # 湖心岛
    circ(d, 146, 342, 4.2, fill="#9ec27f", outline="#7fa863", width=1)
    # ---- 环形跑道（自然曲线）
    loop = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        k = 1 + 0.035 * math.sin(3 * a + 0.8) + 0.02 * math.cos(4 * a)
        loop.append((205 + 132 * k * math.cos(a), 386 + 92 * k * math.sin(a)))
    line(d, loop + [loop[0]], 3.2, "#e9d6c4")
    line(d, loop + [loop[0]], 2.4, C_RUN)
    line(d, loop + [loop[0]], 0.35, "#f0c8b3")
    # 里程点
    for i in range(8):
        a = 2 * math.pi * i / 8
        k = 1 + 0.035 * math.sin(3 * a + 0.8) + 0.02 * math.cos(4 * a)
        circ(d, 205 + 132 * k * math.cos(a), 386 + 92 * k * math.sin(a), 1.1, fill="#ffffff",
             outline=C_RUN)
    # ---- 次级园路
    for pts in [[(170, 266), (172, 300), (168, 330)],
                [(96, 400), (110, 424), (126, 440)],
                [(196, 402), (216, 424), (236, 438)],
                [(286, 400), (300, 424), (312, 438)],
                [(200, 478), (206, 496)],
                [(300, 470), (330, 492)]]:
        line(d, pts, 2.6, "#e6d8c0")
        line(d, pts, 1.8, C_PATH)
    # ---- 阳光草坪
    poly(d, blob(268, 352, 62, 40, seed=2.4), fill="#bfe0a4", outline=None)
    circ(d, 268, 352, 30, fill=C_LAWN, outline="#9cc781", width=1)
    circ(d, 268, 352, 14, fill="#bfe0a4", outline=None)
    tree_circle(d, 300, 330, 6.5, "#8fb877", "#6f9a5a")
    # 野餐桌
    for (px, py) in [(232, 330), (244, 372), (286, 372), (300, 388)]:
        box(d, px - 1.2, py - 0.7, px + 1.2, py + 0.7, fill="#c9a06a", outline="#a8804f")
    # ---- 儿童游乐场
    rr(d, 202, 408, 288, 474, 10, fill="#dcefcb", outline="#a8c48f", width=2)
    rr(d, 208, 414, 248, 466, 6, fill=C_SAND, outline="#d8bf8e", width=2)
    # 攀爬架
    for i in range(4):
        box(d, 214 + i * 7, 420, 218 + i * 7, 424, fill="#e08a5a", outline="#b96a3a")
    circ(d, 228, 444, 3.2, fill="#e08a5a", outline="#b96a3a")
    # 幼儿区
    box(d, 254, 414, 282, 438, fill=C_PLAY, outline="#d8a878", width=2)
    for i in range(3):
        circ(d, 260 + i * 8, 426, 2.2, fill="#f2dcc0", outline="#d8a878")
    # 浅水戏水
    box(d, 254, 444, 282, 466, fill="#bcd9e8", outline="#8fb8cc", width=2)
    for i in range(4):
        line(d, [(256, 448 + i * 4.5), (280, 448 + i * 4.5)], 0.15, "#ffffff")
    # 器械
    for i in range(3):
        box(d, 210 + i * 9, 470, 216 + i * 9, 473, fill="#e8b06a", outline="#c08a4a")
    # ---- 棋亭区
    rr(d, 296, 408, 352, 476, 8, fill="#eaddc4", outline="#c2b394", width=2)
    pergola(d, 300, 412, 338, 428)
    pergola(d, 300, 448, 338, 464)
    for (tx, ty) in [(320, 435), (344, 420), (346, 442), (346, 460), (322, 470), (310, 470)]:
        circ(d, tx, ty, 1.5, fill="#8a6a4a", outline="#6b4f34")
    # ---- 健身区
    rr(d, 80, 408, 172, 474, 10, fill="#e6eedb", outline="#b9cf9f", width=2)
    for i in range(6):
        circ(d, 92 + i * 12, 420, 1.8, fill="#7f9a6a", outline="#5d7a4c")
        box(d, 90 + i * 12, 428, 94 + i * 12, 430, fill="#8fa87a", outline=None)
    for i in range(4):
        circ(d, 96 + i * 16, 452, 1.8, fill="#7f9a6a", outline="#5d7a4c")
    # ---- 花境
    for i in range(11):
        y = 316 + i * 15
        for k in range(3):
            circ(d, 354 + k * 4.2, y + (k % 2) * 2.2, 1.4,
                 fill=["#e7b6c4", "#f0d08a", "#c9b6dd"][k], outline=None)
    # ---- 南入口广场
    box(d, 116, 266, 224, 292, fill=C_PAVE, outline=C_STONE, width=1)
    for tx in (128, 148, 168, 188, 208):
        tree_symbol(d, tx, 279, 7.5)
    # 台阶
    for i in range(3):
        box(d, 120 + i * 1.4, 264 - i * 1.6, 220 - i * 1.4, 266 - i * 1.6,
            fill="#d8d1c0", outline=None)
    # ---- 驿站
    box(d, 44, 476, 82, 494, fill="#ece5d4", outline="#b9a98a", width=2)
    text(d, *P(63, 485), "驿站·厕所", 9.5, "#7a6a4a", "mm")


# ---------------------------------------------------------------- 平面：广场
def draw_plaza(d):
    x0, x1, y0, y1 = PLAZA
    box(d, x0, y0, x1, y1, fill="#dfe0cf", outline=None)
    # 周边绿化带
    box(d, 400, 268, 700, 300, fill=C_LAWN2, outline=None)
    box(d, 400, 452, 700, 500, fill=C_LAWN2, outline=None)
    box(d, 640, 300, 700, 452, fill=C_LAWN2, outline=None)
    box(d, 400, 300, 430, 452, fill=C_LAWN2, outline=None)
    tree_mass(d, 550, 292, 120, 6, 22, 2.2, 3.6, 21)
    tree_mass(d, 550, 488, 120, 6, 22, 2.2, 3.6, 22)
    tree_mass(d, 688, 375, 8, 60, 14, 2.2, 3.4, 23)
    tree_mass(d, 412, 375, 8, 60, 14, 2.2, 3.4, 24)
    # 主广场
    rr(d, 430, 300, 640, 452, 8, fill=C_PAVE, outline="#cfc9bb", width=2)
    # 铺装：横向大带 + 分缝
    y = 312
    while y < 452:
        d.line([P(430, y), P(640, y)], fill="#ddd7c9", width=2)
        y += 12
    x = 442
    while x < 640:
        d.line([P(x, 300), P(x, 452)], fill="#e2dccd", width=1)
        x += 6
    # 中心圆形铺装
    circ(d, 535, 380, 44, fill="#ece5d5", outline="#cfc3ab", width=2)
    circ(d, 535, 380, 33, fill=None, outline="#d8cdb8", width=1)
    circ(d, 535, 380, 20, fill=C_PAVE3, outline="#d8cdb8", width=1)
    circ(d, 535, 380, 7, fill="#efe8da", outline="#cfc3ab", width=1)
    # 旱喷
    circ(d, 458, 320, 14, fill="#bfe0ef", outline="#6fa8c2", width=2)
    for i in range(12):
        a = 2 * math.pi * i / 12
        circ(d, 458 + 8 * math.cos(a), 320 + 8 * math.sin(a), 0.8, fill="#ffffff", outline=None)
    circ(d, 458, 320, 4.5, fill="#a9d6e8", outline="#6fa8c2", width=1)
    # 舞台 + 后台 + 草阶看台
    box(d, 480, 452, 600, 474, fill=C_STAGE, outline="#b9a98a", width=2)
    for i in range(12):
        line(d, [(482 + i * 10, 452), (482 + i * 10, 474)], 0.22, "#c9bda3")
    box(d, 600, 452, 632, 474, fill="#e2dbc9", outline="#b9a98a", width=2)
    text(d, *P(616, 463), "后台", 9.5, "#7a6a4a", "mm")
    for i in range(5):
        box(d, 432, 452 + i * 4.4, 476, 456.4 + i * 4.4, fill="#bfe0a4", outline="#9cc781", width=1)
        box(d, 604, 452 + i * 4.4, 640, 456.4 + i * 4.4, fill="#bfe0a4", outline="#9cc781", width=1)
    # 滑板公园
    box(d, 646, 316, 698, 448, fill=C_SKATE, outline="#a8a294", width=2)
    rr(d, 654, 326, 690, 370, 9, fill="#d9d3c5", outline="#9a9488", width=2)
    rr(d, 662, 338, 682, 358, 5, fill="#c0baac", outline="#8f8a7e", width=1)
    rr(d, 666, 342, 678, 354, 3, fill="#a8a294", outline="#8f8a7e", width=1)
    box(d, 654, 380, 676, 394, fill="#d9d3c5", outline="#9a9488", width=1)
    box(d, 680, 382, 690, 398, fill="#d9d3c5", outline="#9a9488", width=1)
    box(d, 654, 404, 688, 416, fill="#d9d3c5", outline="#9a9488", width=1)
    box(d, 654, 424, 670, 440, fill="#d9d3c5", outline="#9a9488", width=1)
    for i in range(4):
        line(d, [(650, 322 + i * 2.2), (694, 322 + i * 2.2)], 0.2, "#b4ae9f")
    # 泵道 / 轮滑
    box(d, 646, 456, 698, 496, fill="#d9d3c5", outline="#a8a294", width=2)
    for i in range(3):
        rr(d, 652 + i * 15, 462, 664 + i * 15, 490, 5, fill=None, outline="#9a9488", width=2)
    # 云廊市集
    pergola(d, 404, 326, 424, 386)
    for i in range(6):
        box(d, 406, 330 + i * 9, 409, 336 + i * 9, fill="#d8a878", outline="#b98858")
    # 树阵（广场周边）
    for tx in (418, 438, 458, 478, 498, 518, 538, 558, 578, 598, 618, 636):
        tree_symbol(d, tx, 306, 7)
    for tx in (418, 438, 458, 478, 498, 518, 538, 558, 578, 598, 618, 636):
        tree_symbol(d, tx, 478, 7)
    for ty in (316, 336, 356, 376, 396, 416, 436):
        tree_symbol(d, 414, ty, 7)
    for ty in (316, 336, 356, 376, 396, 416, 436):
        tree_symbol(d, 690, ty, 7)
    # 高杆灯
    for (lx, ly) in [(444, 312), (628, 312), (444, 440), (628, 440), (535, 300)]:
        c = P(lx, ly)
        d.ellipse([c[0] - 4, c[1] - 4, c[0] + 4, c[1] + 4], fill="#f7dc8e", outline="#c9a94a", width=1)
        d.line([c[0] - 7, c[1], c[0] + 7, c[1]], fill="#c9a94a", width=1)
        d.line([c[0], c[1] - 7, c[0], c[1] + 7], fill="#c9a94a", width=1)
    # 驿站 / 厕所
    box(d, 636, 478, 668, 496, fill="#ece5d4", outline="#b9a98a", width=2)
    text(d, *P(652, 487), "驿站", 9.5, "#7a6a4a", "mm")
    # 南入口落客 + 非机动车
    box(d, 470, 262, 620, 270, fill="#d5cfc0", outline=None)
    for i in range(12):
        line(d, [(432 + i * 4.2, 262), (432 + i * 4.2, 270)], 0.18, "#a8a294")


# ---------------------------------------------------------------- 平面：连接
def draw_link(d):
    box(d, 380, 268, 400, 500, fill="#cfe3bb", outline=None)
    line(d, [(390, 266), (390, 500)], 5.0, "#e9dcc4")
    line(d, [(390, 266), (390, 500)], 4.0, C_PATH)
    for ty in (278, 300, 322, 344, 366, 388, 410, 432, 454, 476, 498):
        tree_symbol(d, 384, ty, 6.5)
        tree_symbol(d, 396, ty, 6.5)


# ---------------------------------------------------------------- 平面：亭子
def draw_pavilions(d):
    rnd = random.Random(7788)
    spots = [(96, 306, 6, 0.2), (166, 392, 6, 0.6), (62, 436, 6, 1.1),
             (196, 480, 6, 0.3), (300, 306, 6, 0.8), (184, 300, 6, 0.1),
             (352, 452, 4, 0.0), (424, 466, 4, 0.4), (648, 306, 4, 0.2)]
    for (x, y, sides, rot) in spots:
        jx, jy = rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.2)
        pavilion(d, x + jx, y + jy, 5.0, sides, rot)


# ---------------------------------------------------------------- 平面：标注
def draw_nodes(d):
    nodes = [
        (1, 96, 306, "林泉听风", 6.0, 7.4),
        (2, 126, 352, "曲桥荷影", 5.0, 6.6),
        (3, 268, 352, "阳光草坡", 6.0, 7.0),
        (4, 246, 440, "童趣沙洲", 5.0, -7.4),
        (5, 324, 440, "棋亭对弈", 5.4, -7.4),
        (6, 354, 370, "花境漫步", 5.0, 3.0),
        (7, 126, 440, "林下健身", 5.4, -7.4),
        (8, 535, 380, "星火广场", 6.0, 8.4),
        (9, 458, 320, "旱喷戏水", 5.0, -6.6),
        (10, 672, 384, "街头滑场", 5.6, -7.4),
        (11, 414, 350, "云廊市集", 5.0, 5.6),
        (12, 540, 463, "星光舞台", 5.6, 7.0),
    ]
    for (n, x, y, name, dx, dy) in nodes:
        badge(d, n, x, y, 14)
        tx, ty = P(x + dx, y + dy)
        anchor = "lm" if dx >= 0 else "rm"
        d.text((tx, ty), name, font=font(14), fill=C_LBL, anchor=anchor,
               stroke_width=3, stroke_fill="#ffffff")


def draw_scale(d):
    # 北
    c = P(700, 486)
    d.polygon([(c[0], c[1] - 26), (c[0] - 7, c[1] + 8), (c[0], c[1] + 1), (c[0] + 7, c[1] + 8)],
              fill="#2f3d4a")
    d.text((c[0], c[1] + 20), "N", font=font(13), fill="#2f3d4a", anchor="mm")
    # 比例尺
    c = P(40, 258)
    for i in range(5):
        d.rectangle([c[0] + i * 12, c[1], c[0] + (i + 1) * 12, c[1] + 5],
                    fill="#2f3d4a" if i % 2 == 0 else "#ffffff", outline="#2f3d4a")
    d.text((c[0] - 4, c[1] + 14), "0", font=font(10), fill=C_SUB, anchor="lm")
    d.text((c[0] + 60, c[1] + 14), "50m", font=font(10), fill=C_SUB, anchor="lm")


def draw_keyplan(d, kx, ky, sw=248, sh=174):
    """区位小图：整块场地 + 本方案范围。"""
    d.rounded_rectangle([kx - 8, ky - 26, kx + sw + 8, ky + sh + 8], radius=8,
                        fill="#ffffff", outline=C_LINE, width=1)
    text(d, kx, ky - 12, "区位图（本方案范围）", 10, C_SUB)
    s = sw / 740.0
    def KP(x, y):
        return (kx + x * s, ky + sh - y * s)
    d.rectangle([KP(0, 520)[0], KP(0, 520)[1], KP(740, 0)[0], KP(740, 0)[1]],
                fill="#e8ecdf", outline="#c9d0bf")
    d.rectangle([KP(MALL[0], MALL[3])[0], KP(MALL[0], MALL[3])[1],
                 KP(MALL[1], MALL[2])[0], KP(MALL[1], MALL[2])[1]], fill="#cfd6dc", outline="#9aa5b0")
    d.rectangle([KP(SPORT[0], SPORT[3])[0], KP(SPORT[0], SPORT[3])[1],
                 KP(SPORT[1], SPORT[2])[0], KP(SPORT[1], SPORT[2])[1]], fill="#cfd6dc", outline="#9aa5b0")
    d.rectangle([KP(PARK[0], PARK[3])[0], KP(PARK[0], PARK[3])[1],
                 KP(PARK[1], PARK[2])[0], KP(PARK[1], PARK[2])[1]], fill="#a9cf8d", outline="#5f8a4e")
    d.rectangle([KP(PLAZA[0], PLAZA[3])[0], KP(PLAZA[0], PLAZA[3])[1],
                 KP(PLAZA[1], PLAZA[2])[0], KP(PLAZA[1], PLAZA[2])[1]], fill="#e2d8c0", outline="#a8804f")
    text(d, *KP(210, 385), "公园", 9, "#3c6b34", "mm")
    text(d, *KP(550, 385), "广场", 9, "#7a5a3a", "mm")
    text(d, *KP(111, 151), "商城", 8, "#6b7a8b", "mm")
    text(d, *KP(420, 160), "体育", 8, "#6b7a8b", "mm")


def draw_header(d):
    text(d, 60, 40, "城市公园 + 活力广场 · 方案蓝图", 38, C_INK)
    text(d, 62, 92, "一环 · 三境 · 十二景｜公园 340×230m（7.8ha）+ 广场 300×230m（6.9ha）"
                     "｜跑步 / 野餐 / 遛娃 / 下棋 / 广场舞 / 滑板 / 市集", 15, C_SUB)
    text(d, 62, 118, "目标：从“路过的地方”变成“每天都想来的地方”——安静与热闹分区、全龄友好、"
                     "白天有树荫、晚上有灯光。", 12, C_MUTED)
    # 三条设计策略
    for i, (t1, t2) in enumerate([
        ("① 一环串联", "1.05km 塑胶跑道把公园、广场、两栋建筑串起来"),
        ("② 三境分区", "林泉安静区 / 草坪家庭区 / 广场活力区，互不打扰"),
        ("③ 十二景留人", "亭、桥、坡、旱喷、舞台、市集，每个点都有理由停一下"),
    ]):
        x = 1180 + i * 210
        text(d, x, 40, t1, 12, "#c2643f")
        text(d, x, 58, t2, 9.5, C_SUB)


# ---------------------------------------------------------------- 面板
def panel(d):
    x0, y0, x1, y1 = 1870, 60, 2750, 1740
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=C_PAPER, outline=C_LINE, width=2)
    x = x0 + 26
    text(d, x, y0 + 36, "设计指标 / PROGRAM", 13, C_MUTED)
    yy = y0 + 64
    # 关键指标
    rows = [
        ("总用地", "14.7ha（公园 7.82 + 广场 6.90）"),
        ("综合绿化率", "66.5%"),
        ("水体", "6,000㎡（景观湖 + 浅水戏水）"),
        ("慢跑道", "2.4m 宽 × 1,050m，塑胶 + 夜灯"),
        ("硬质广场", "30,000㎡（活动容量约 15,000 人）"),
        ("儿童游乐", "4,800㎡（0–6 / 7–12 分龄）"),
        ("滑板场", "6,000㎡（街式 600 + 碗池 400）"),
        ("舞台 / 看台", "120×20m / 600 座草阶"),
        ("亭 · 廊架", "9 座亭 + 5 处廊架"),
        ("棋牌桌 / 市集", "12 张 / 24 个摊位"),
        ("停车", "体育中心 300 位 + 大巴 4 + 非机动车 300"),
    ]
    for k, v in rows:
        text(d, x, yy, k, 11.5, C_SUB)
        text(d, x + 104, yy, v, 11.5, C_INK)
        yy += 21
        d.line([x, yy - 8, x1 - 26, yy - 8], fill="#eef1f4", width=1)
    # 用地平衡
    yy += 14
    text(d, x, yy, "用地平衡", 16, C_INK)
    yy += 26
    for s, tx in [("用地", x), ("面积(㎡)", x + 150), ("占比", x + 262)]:
        text(d, tx, yy, s, 10.5, C_MUTED)
    yy += 18
    for k, a, p in [("公园绿地", "63,900", "43.4%"), ("广场绿地", "34,000", "23.1%"),
                    ("硬质铺装", "39,100", "26.6%"), ("水体", "6,000", "4.1%"),
                    ("建筑/构筑", "1,800", "1.2%"), ("园路", "2,400", "1.6%")]:
        text(d, x, yy, k, 11.5, C_SUB)
        text(d, x + 150, yy, a, 11.5, C_INK)
        text(d, x + 262, yy, p, 11.5, C_INK)
        yy += 19
    text(d, x, yy + 2, "合计 147,200㎡", 11.5, C_INK)

    # 时段使用
    yy += 34
    text(d, x, yy, "一天的使用场景", 16, C_INK)
    yy += 24
    times = [("06:00", "晨练 · 太极 / 跑步 / 健身"), ("09:00", "遛娃 · 沙坑 / 浅水 / 滑梯"),
             ("14:00", "下棋 · 棋亭 / 廊架 / 树荫"), ("16:00", "野餐 · 草坡 / 湖边"),
             ("19:00", "广场舞 · 舞台 / 主广场"), ("21:00", "夜跑 · 跑道 / 散步")]
    for t, s in times:
        text(d, x, yy, t, 11, "#c2643f")
        text(d, x + 60, yy, s, 11, C_INK)
        yy += 20

    # 参考案例
    yy += 26
    text(d, x, yy, "参考案例", 16, C_INK)
    yy += 22
    refs = [
        ("镇江口袋公园", "外环跑道 400m / 2.4m + 内部棋牌、儿童、廊架分区"),
        ("马鞍山南湖体育公园", "25,400㎡，“休闲核 + 运动核”双核结构"),
        ("月季主题园", "“一环六园”全龄友好：亲子园 + 康养园"),
        ("滑板场规范", "街式 ≥600㎡、碗池 ≥400㎡、坡道 6×2m"),
        ("江阴 Docklands Park", "亭子 + 棋桌 + 野餐草坪的滨江公园"),
    ]
    for k, v in refs:
        text(d, x, yy, "· " + k, 11, C_INK)
        text(d, x + 8, yy + 16, v, 10, C_SUB)
        yy += 34

    # 图例
    yy += 4
    text(d, x, yy, "图例", 16, C_INK)
    yy += 22
    legend = [(C_WOOD, "乔木"), (C_LAWN, "草坪"), (C_WATER, "水体"), (C_RUN, "跑道"),
              (C_PAVE, "铺装"), (C_SAND, "沙坑"), (C_ROOF, "亭/廊架"), (C_SKATE, "滑板")]
    lx = x
    for c, name in legend:
        d.rectangle([lx, yy - 8, lx + 14, yy + 6], fill=c, outline="#9aa5b0")
        text(d, lx + 20, yy, name, 10, C_SUB)
        lx += 128
        if lx > x1 - 150:
            lx = x
            yy += 22

    # 设计要点
    yy += 40
    text(d, x, yy, "设计要点", 16, C_INK)
    yy += 26
    points = [
        ("安静/热闹分区", "林泉区远离广场音响；亭子沿路散点，间距 25m 左右"),
        ("全龄友好", "0–6 沙坑、7–12 攀爬、老人棋桌、青年滑板，各得其所"),
        ("气候适应", "廊架遮阳避雨，乔木覆盖率 60%，夏季体感低 3–4℃"),
        ("夜间活力", "跑道 / 广场 / 滑板三套照明，广场可独立控光办活动"),
        ("海绵城市", "透水铺装 + 雨水花园 + 湖体调蓄，年径流控制 75%"),
    ]
    for k, v in points:
        text(d, x, yy, "▸ " + k, 11, "#c2643f")
        text(d, x + 10, yy + 16, v, 10, C_SUB)
        yy += 34

    # 区位图
    draw_keyplan(d, x + 4, yy + 40)


# ---------------------------------------------------------------- 十二景索引
def scene_index(d):
    x0, y0 = 60, 1290
    w, h = 1810, 400
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=12, fill=C_PAPER, outline=C_LINE, width=2)
    text(d, x0 + 22, y0 + 26, "十二景 · 每个点都有一件事可做", 15, C_INK)
    scenes = [
        (1, "林泉听风", "湖边六角亭，听水乘凉"),
        (2, "曲桥荷影", "木栈桥穿湖，夏日荷花"),
        (3, "阳光草坡", "缓坡草坪，野餐放风筝"),
        (4, "童趣沙洲", "沙坑 / 攀爬 / 浅水，分龄"),
        (5, "棋亭对弈", "两座廊架 + 12 张棋桌"),
        (6, "花境漫步", "300m 宿根花境，四季有花"),
        (7, "林下健身", "智能健身器材 20 件"),
        (8, "星火广场", "15,000㎡ 活动场，容 5,000 人"),
        (9, "旱喷戏水", "直径 26m 旱喷，夏季戏水"),
        (10, "街头滑场", "街式 + 碗池 + 坡道，夜场"),
        (11, "云廊市集", "周末市集 / 文创摊位 24 个"),
        (12, "星光舞台", "120×20m 舞台 + 600 座草阶"),
    ]
    cw, ch = w / 6.0, 158
    for i, (n, name, desc) in enumerate(scenes):
        col, row = i % 6, i // 6
        cx = x0 + 22 + col * cw
        cy = y0 + 76 + row * ch
        c = (cx + 14, cy + 14)
        d.ellipse([c[0] - 13, c[1] - 13, c[0] + 13, c[1] + 13], fill="#c2643f")
        d.text((c[0], c[1] + 1), str(n), font=font(13), fill="#ffffff", anchor="mm")
        text(d, cx + 36, cy + 14, name, 13.5, C_INK)
        text(d, cx + 12, cy + 42, desc, 10.5, C_SUB)
        text(d, cx + 12, cy + 60, "", 10)


# ---------------------------------------------------------------- 剖面
def section(d, x0, y0, w, h, title, items, note):
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=12, fill=C_PAPER, outline=C_LINE, width=2)
    text(d, x0 + 18, y0 + 24, title, 14, C_INK)
    text(d, x0 + w - 18, y0 + 24, note, 10, C_MUTED, "rm")
    gy = y0 + h - 58
    S = 1.9                     # 竖向放大
    # 土层
    d.rectangle([x0 + 20, gy, x0 + w - 20, gy + 6], fill="#b9b2a2")
    d.rectangle([x0 + 20, gy + 6, x0 + w - 20, gy + 26], fill="#e7e1d1")
    for i in range(x0 + 20, x0 + w - 20, 9):
        d.line([i, gy + 26, i + 9, gy + 8], fill="#d5cebe", width=1)
    d.line([x0 + 20, gy, x0 + w - 20, gy], fill="#333f4a", width=2)
    for (u, kind, label) in items:
        px = x0 + 30 + (w - 60) * u
        if kind == "tree":
            d.ellipse([px - 9, gy - 5, px + 9, gy + 2], fill="#cdc6b6")
            d.rectangle([px - 3, gy - 34 * S, px + 3, gy], fill="#8a6a4a")
            d.ellipse([px - 26, gy - 92, px + 26, gy - 30], fill=C_WOOD, outline=C_WOOD2, width=2)
            d.ellipse([px - 14, gy - 84, px + 8, gy - 58], fill=C_WOOD3, outline=None)
            text(d, px, gy - 104, label, 10, C_SUB, "mm")
        elif kind == "pav":
            d.rectangle([px - 9, gy - 32 * S, px - 5, gy], fill="#a8804f")
            d.rectangle([px + 5, gy - 32 * S, px + 9, gy], fill="#a8804f")
            d.polygon([(px - 26, gy - 32 * S), (px + 26, gy - 32 * S), (px, gy - 46 * S)], fill=C_ROOF)
            d.line([px, gy - 46 * S, px, gy - 50 * S], fill="#8f4f2e", width=2)
            text(d, px, gy - 58 * S, label, 10, C_SUB, "mm")
        elif kind == "water":
            d.polygon([(px - 46, gy), (px - 40, gy + 12), (px - 20, gy + 18), (px + 20, gy + 18),
                       (px + 40, gy + 12), (px + 46, gy)], fill=C_WATER, outline="#5f9fbc")
            d.line([px - 38, gy + 3, px + 38, gy + 3], fill="#ffffff", width=1)
            text(d, px, gy + 30, label, 10, "#3f7590", "mm")
        elif kind == "lawn":
            d.arc([px - 52, gy - 40, px + 52, gy + 20], 180, 360, fill="#8fb877", width=4)
            text(d, px, gy - 52, label, 10, "#4a7d3a", "mm")
        elif kind == "stage":
            d.rectangle([px - 46, gy - 14, px + 46, gy], fill="#cfc3ab", outline="#a8997a", width=1)
            d.rectangle([px - 46, gy - 34 * S, px + 46, gy - 34 * S + 5], fill=C_STAGE)
            d.polygon([(px - 52, gy - 34 * S), (px + 52, gy - 34 * S),
                       (px + 40, gy - 46 * S), (px - 40, gy - 46 * S)], fill="#c9bda3")
            for i in range(-4, 5):
                d.line([px + i * 10, gy - 14, px + i * 10, gy], fill="#b9ad95", width=1)
            text(d, px, gy - 56 * S, label, 10, C_SUB, "mm")
        elif kind == "skate":
            d.arc([px - 52, gy - 26, px + 52, gy + 30], 180, 360, fill="#8f8a7e", width=4)
            text(d, px, gy - 42, label, 10, C_SUB, "mm")
        elif kind == "people":
            d.ellipse([px - 4, gy - 28, px + 4, gy - 20], fill="#3f4b57")
            d.line([px, gy - 20, px, gy - 8], fill="#3f4b57", width=3)
            d.line([px, gy - 8, px - 6, gy], fill="#3f4b57", width=3)
            d.line([px, gy - 8, px + 6, gy], fill="#3f4b57", width=3)
        elif kind == "lamp":
            d.line([px, gy, px, gy - 44 * S], fill="#6b7a8b", width=3)
            d.line([px - 10, gy - 44 * S, px + 10, gy - 44 * S], fill="#6b7a8b", width=3)
            d.ellipse([px - 6, gy - 44 * S - 5, px + 6, gy - 44 * S + 5],
                      fill="#f7dc8e", outline="#c9a94a")
        elif kind == "steps":
            for i in range(4):
                d.rectangle([px - 40 + i * 16, gy - i * 9, px - 40 + i * 16 + 18, gy - (i + 1) * 9],
                            fill="#cfc3ab", outline="#b9ad95")
            text(d, px, gy - 46, label, 10, C_SUB, "mm")


def sections(d):
    section(d, 60, 900, 880, 330, "A–A 剖面 · 公园（西→东）", [
        (0.02, "tree", "密林"), (0.15, "pav", "林泉亭"), (0.30, "water", "景观湖"),
        (0.43, "pav", "曲桥"), (0.60, "lawn", "阳光草坡 3.5m"), (0.72, "people", ""),
        (0.80, "people", ""), (0.88, "tree", "林荫"), (0.96, "tree", "背景林"),
    ], "湖畔低点 → 草坡高点，高差 3.5m")
    section(d, 960, 900, 910, 330, "B–B 剖面 · 广场（南→北）", [
        (0.02, "tree", "树阵"), (0.15, "lamp", ""), (0.28, "people", ""),
        (0.42, "people", ""), (0.55, "people", ""), (0.68, "steps", "草阶看台"),
        (0.82, "stage", "星光舞台 +1.2m"), (0.95, "tree", "背景林"),
    ], "广场全平，舞台抬高 1.2m，两侧草阶看台")


def footer(d):
    text(d, 60, 1758,
         "注：尺寸为方案控制尺寸；亭子位置为场地随机布点（避开草坪中心与水面），施工图阶段可微调。"
         "跑道、广场、儿童场地按无障碍与夜间照明设计；广场硬质铺装采用透水材料。", 10.5, C_MUTED)


def main():
    img = Image.new("RGB", (CW, CH), C_BG)
    d = ImageDraw.Draw(img)

    # 平面画在独立图层，按图框裁剪（现状建筑只露出北边界）
    plan = Image.new("RGB", (CW, CH), "#e9eee1")
    pd = ImageDraw.Draw(plan)
    draw_base(pd)
    draw_promenade(pd)
    draw_park(pd)
    draw_plaza(pd)
    draw_link(pd)
    draw_pavilions(pd)
    draw_nodes(pd)
    draw_scale(pd)
    mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(mask).rounded_rectangle([48, 152, 1824, 876], radius=12, fill=255)
    img.paste(plan, (0, 0), mask)
    d.rounded_rectangle([48, 152, 1824, 876], radius=12, outline=C_LINE, width=2)

    draw_header(d)
    panel(d)
    scene_index(d)
    sections(d)
    footer(d)

    PLANS.mkdir(exist_ok=True)
    out = PLANS / "park_plan.png"
    img.save(out)
    print(f"[OK] {out}  {out.stat().st_size // 1024} KB  {CW}x{CH}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()





