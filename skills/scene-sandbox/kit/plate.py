# -*- coding: utf-8 -*-
"""场景套件 · 蓝图版面

把“图纸”这套东西抽出来：坐标变换、标注、图例、指标面板、比例尺、指北针、剖面。
不关心画的是什么内容，只负责版面和排版。

用法：
    from kit.plate import Plate

    p = Plate(2400, 1600, "我的场景 · 方案蓝图", "160×110m")
    p.fit(0, 0, 160, 110, (60, 200, 1900, 1300))   # 世界坐标 → 图纸
    p.zone(10, 60, 10, 50, "#a9cf8d", "草坪")
    p.circle(40, 30, 8, fill="#8cc5de", label="水池")
    p.panel([("用地", "1.76ha"), ("绿化率", "62%")])
    p.save("out/plan.png")
"""
import math
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    raise SystemExit("[FAIL] 缺少 Pillow：pip install pillow")

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]

INK = "#17222e"
SUB = "#54626f"
MUTED = "#8794a1"
LINE = "#dde3e8"
PAPER = "#ffffff"


def font(size):
    size = int(round(size))
    for p in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


class Plate:
    """一张图纸：画布 + 世界坐标变换 + 常用图元。"""

    def __init__(self, w=2400, h=1600, title="", sub="", bg="#eef2f6"):
        self.W, self.H = w, h
        self.img = Image.new("RGB", (w, h), bg)
        self.d = ImageDraw.Draw(self.img)
        self.title = title
        self.sub = sub
        self._ox = self._oy = 0.0
        self._sc = 1.0
        if title:
            self.d.text((60, 44), title, font=font(38), fill=INK)
        if sub:
            self.d.text((62, 96), sub, font=font(15), fill=SUB)

    # ---------------------------------------------------------- 坐标
    def fit(self, x0, y0, x1, y1, box):
        """把世界范围 [x0..x1]×[y0..y1] 放进像素框 (l, t, r, b)。y 轴向上。"""
        l, t, r, b = box
        sc = min((r - l) / max(1e-6, x1 - x0), (b - t) / max(1e-6, y1 - y0))
        self._sc = sc
        self._ox = l + ((r - l) - (x1 - x0) * sc) / 2 - x0 * sc
        self._oy = b - ((b - t) - (y1 - y0) * sc) / 2 + y0 * sc
        return sc

    def P(self, x, y):
        return (self._ox + x * self._sc, self._oy - y * self._sc)

    def w(self, m):
        return max(1, int(round(m * self._sc)))

    # ---------------------------------------------------------- 图元
    def rect_px(self, l, t, r, b, fill=None, outline=None, width=1):
        self.d.rectangle([l, t, r, b], fill=fill, outline=outline, width=width)

    def zone(self, x0, x1, y0, y1, c, label=None, outline=None):
        self.d.rectangle([self.P(x0, y1), self.P(x1, y0)], fill=c, outline=outline, width=1)
        if label:
            self.text_c(x0 + (x1 - x0) / 2, y0 + (y1 - y0) / 2, label, 11, "#3a4750")

    def poly_holes(self, pts, holes, fill):
        """带洞多边形：先画到透明图层再擦洞，避免把下层内容擦掉。"""
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.polygon([self.P(x, y) for x, y in pts], fill=fill)
        for h in holes or []:
            if len(h) >= 3:
                d.polygon([self.P(x, y) for x, y in h], fill=(0, 0, 0, 0))
        self.img.paste(layer, (0, 0), layer)

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon([self.P(x, y) for x, y in pts], fill=fill, outline=outline, width=width)

    def circle(self, x, y, r, fill=None, outline=None, width=1, label=None):
        cx, cy = self.P(x, y)
        rr = r * self._sc
        self.d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill, outline=outline, width=width)
        if label:
            self.text_c(x, y, label, 10, "#3a4750")

    def line(self, pts, width=1, color=SUB):
        self.d.line([self.P(x, y) for x, y in pts], fill=color, width=width, joint="curve")

    def path(self, pts, width_m, c):
        self.d.line([self.P(x, y) for x, y in pts], fill=c, width=self.w(width_m), joint="curve")

    def text(self, x, y, s, size=12, color=INK, anchor="lm"):
        px, py = self.P(x, y)
        self.d.text((px, py), s, font=font(size), fill=color, anchor=anchor)

    def text_c(self, x, y, s, size=10, color=INK):
        px, py = self.P(x, y)
        self.d.text((px, py), s, font=font(size), fill=color, anchor="mm")

    def dim(self, x0, y0, x1, y1, s, color=SUB):
        a, b = self.P(x0, y0), self.P(x1, y1)
        self.d.line([a, b], fill=color, width=1)
        for c in (a, b):
            self.d.line([c[0] - 4, c[1] - 4, c[0] + 4, c[1] + 4], fill=color, width=1)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        self.d.text((mx, my - 10), s, font=font(11), fill=color, anchor="mm")

    # ---------------------------------------------------------- 版面零件
    def scalebar(self, x, y, total_m=50, color=INK):
        px = x
        pw = total_m * self._sc / 5
        for i in range(5):
            self.d.rectangle([px + i * pw, y, px + (i + 1) * pw, y + 5],
                             fill=color if i % 2 == 0 else PAPER, outline=color)
        self.d.text((px, y + 16), "0", font=font(10), fill=SUB, anchor="lm")
        self.d.text((px + 5 * pw, y + 16), f"{total_m}m", font=font(10), fill=SUB, anchor="lm")

    def north(self, x, y, color=INK):
        self.d.polygon([(x, y - 26), (x - 7, y + 8), (x, y + 1), (x + 7, y + 8)], fill=color)
        self.d.text((x, y + 20), "N", font=font(13), fill=color, anchor="mm")

    def legend(self, items, x, y, cols=2, size=10.5):
        """items = [(颜色, 名称), ...]"""
        col_w = 130
        for i, (c, name) in enumerate(items):
            cx = x + (i % cols) * col_w
            cy = y + (i // cols) * 22
            self.d.rectangle([cx, cy - 8, cx + 14, cy + 6], fill=c, outline="#9aa5b0")
            self.d.text((cx + 20, cy), name, font=font(size), fill=SUB, anchor="lm")

    def panel(self, rows, x, y, w, title="指标", row_h=21):
        """右侧指标表。rows = [(名称, 数值), ...]"""
        self.d.rounded_rectangle([x, y, x + w, y + 52 + len(rows) * row_h],
                                 radius=12, fill=PAPER, outline=LINE, width=2)
        self.d.text((x + 22, y + 20), title, font=font(16), fill=INK, anchor="lm")
        yy = y + 50
        for k, v in rows:
            self.d.text((x + 22, yy), k, font=font(11.5), fill=SUB, anchor="lm")
            self.d.text((x + 132, yy), str(v), font=font(11.5), fill=INK, anchor="lm")
            yy += row_h
            self.d.line([x + 22, yy - 8, x + w - 22, yy - 8], fill="#eef1f4")

    def section(self, x, y, w, h, title, items, note=""):
        """简化剖面：items = [(0..1 位置, 类型, 标注)]，类型见下。"""
        self.d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=PAPER, outline=LINE, width=2)
        self.d.text((x + 18, y + 24), title, font=font(14), fill=INK, anchor="lm")
        if note:
            self.d.text((x + w - 18, y + 24), note, font=font(10), fill=MUTED, anchor="rm")
        gy = y + h - 56
        self.d.rectangle([x + 20, gy, x + w - 20, gy + 6], fill="#b9b2a2")
        self.d.rectangle([x + 20, gy + 6, x + w - 20, gy + 24], fill="#e7e1d1")
        self.d.line([x + 20, gy, x + w - 20, gy], fill="#333f4a", width=2)
        for u, kind, label in items:
            px = x + 30 + (w - 60) * u
            if kind == "tree":
                self.d.rectangle([px - 2, gy - 34, px + 2, gy], fill="#8a6a4a")
                self.d.ellipse([px - 22, gy - 86, px + 22, gy - 32], fill="#78a463",
                               outline="#5f8a4e", width=2)
            elif kind == "building":
                self.d.rectangle([px - 34, gy - 56, px + 34, gy], fill="#dfe4e8",
                                 outline="#9aa5b0", width=2)
            elif kind == "water":
                self.d.rectangle([px - 34, gy + 2, px + 34, gy + 9], fill="#8cc5de")
            elif kind == "person":
                self.d.ellipse([px - 3, gy - 24, px + 3, gy - 18], fill="#3f4b57")
                self.d.line([px, gy - 18, px, gy - 6], fill="#3f4b57", width=2)
                self.d.line([px, gy - 6, px - 5, gy], fill="#3f4b57", width=2)
                self.d.line([px, gy - 6, px + 5, gy], fill="#3f4b57", width=2)
            if label:
                self.d.text((px, gy - (100 if kind == "tree" else 68)), label,
                            font=font(10), fill=SUB, anchor="mm")

    def save(self, path):
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(p)
        return p
