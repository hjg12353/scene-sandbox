# -*- coding: utf-8 -*-
"""阶段12：生成四层重排平面图 plan_v2.png（用于确认面积/分区/动线）。"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

BASE = pathlib.Path(__file__).resolve().parent
S = 142.8

FLOORS = [
    dict(
        key="1F", area="7,762㎡", title="1F · 超市 + 精品 + 中庭",
        foot=(16.8, 100.8, 25.2, 117.6),
        zones=[
            ("超市 3,951", (16.8, 84.0, 58.8, 117.6), "#d9a441"),
            ("精品 1,270", (16.8, 67.2, 25.2, 50.4), "#e8c07a"),
            ("中庭 635", (75.6, 100.8, 33.6, 58.8), "#cfe3f2"),
            ("次主力 423", (88.2, 100.8, 58.8, 92.4), "#d8c9a8"),
        ],
        corridors=[
            ("南入口", (75.6, 92.4, 25.2, 33.6)),
            ("纵向通道", (67.2, 75.6, 25.2, 58.8)),
            ("8.4m 主通道", (16.8, 67.2, 50.4, 58.8)),
            ("东侧次通道", (84.0, 88.2, 58.8, 92.4)),
            ("前场", (88.2, 100.8, 92.4, 117.6)),
            ("东侧北", (84.0, 88.2, 92.4, 117.6)),
            ("入口东", (92.4, 100.8, 25.2, 33.6)),
        ],
        cores=[
            ("梯", (34.0, 37.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (88.0, 91.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (34.0, 37.0, 114.0, 117.0), "#4b5a63"),
            ("梯", (88.0, 91.0, 114.0, 117.0), "#4b5a63"),
            ("电", (72.0, 75.6, 75.6, 79.2), "#4f6d86"),
            ("货", (50.4, 54.0, 112.0, 117.6), "#3c5545"),
            ("卫", (58.8, 67.2, 50.4, 54.6), "#585c60"),
        ],
        voids=[],
        pax=[[(84, 26), (84, 40), (84, 50), (70, 55), (45, 55), (45, 80), (45, 100)]],
        goods=[[(52, 117), (52, 100), (52, 80), (52, 62)]],
    ),
    dict(
        key="2F", area="5,080㎡", title="2F · 餐饮 + 零售",
        foot=(25.2, 92.4, 42.0, 117.6),
        zones=[
            ("餐饮 2,117", (25.2, 75.6, 75.6, 117.6), "#d97b5a"),
            ("后厨 847", (25.2, 75.6, 100.8, 117.6), "#b85c43"),
            ("零售 706", (25.2, 58.8, 42.0, 63.0), "#e6b85c"),
            ("零售 635", (84.0, 92.4, 42.0, 117.6), "#e6b85c"),
        ],
        corridors=[
            ("环廊 423", (25.2, 58.8, 63.0, 75.6)),
            ("南廊 212", (58.8, 84.0, 42.0, 50.4)),
            ("东廊 106", (84.0, 88.2, 50.4, 75.6)),
            ("北廊 212", (58.8, 84.0, 75.6, 84.0)),
        ],
        cores=[
            ("梯", (34.0, 37.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (88.0, 91.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (34.0, 37.0, 114.0, 117.0), "#4b5a63"),
            ("梯", (88.0, 91.0, 114.0, 117.0), "#4b5a63"),
            ("电", (72.0, 75.6, 75.6, 79.2), "#4f6d86"),
            ("货", (50.4, 54.0, 112.0, 117.6), "#3c5545"),
            ("卫", (80.0, 88.0, 63.0, 71.4), "#585c60"),
        ],
        voids=[("中庭挑空 635", (58.8, 84.0, 50.4, 75.6))],
        pax=[[(60, 50), (60, 60), (60, 70), (50, 80), (50, 100), (70, 100), (70, 80), (60, 75)]],
        goods=[[(52, 117), (52, 105), (52, 90)]],
    ),
    dict(
        key="3F", area="3,457㎡", title="3F · 影院 + 电竞 + 健身/阅读",
        foot=(33.6, 92.4, 58.8, 117.6),
        zones=[
            ("影院 1,129", (58.8, 92.4, 84.0, 117.6), "#6b5b95"),
            ("电竞 847", (33.6, 58.8, 84.0, 117.6), "#4f6d86"),
            ("健身 423", (33.6, 58.8, 58.8, 75.6), "#7fb069"),
            ("阅读 423", (67.2, 92.4, 58.8, 75.6), "#c5a3d9"),
        ],
        corridors=[
            ("8.4m 主通道 494", (33.6, 92.4, 75.6, 84.0)),
        ],
        cores=[
            ("梯", (34.0, 37.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (88.0, 91.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (34.0, 37.0, 114.0, 117.0), "#4b5a63"),
            ("梯", (88.0, 91.0, 114.0, 117.0), "#4b5a63"),
            ("电", (72.0, 75.6, 75.6, 79.2), "#4f6d86"),
            ("货", (50.4, 54.0, 112.0, 117.6), "#3c5545"),
            ("卫", (84.0, 92.4, 84.0, 88.2), "#585c60"),
        ],
        voids=[("扶梯中庭 141", (58.8, 67.2, 58.8, 75.6))],
        pax=[[(60, 75), (45, 80), (45, 100), (75, 100), (75, 80), (60, 75)]],
        goods=[[(52, 117), (52, 105), (52, 95)]],
    ),
    dict(
        key="B1", area="3,951㎡", title="B1 · 车库 + 后勤",
        foot=(25.2, 84.0, 75.6, 142.8),
        zones=[
            ("停车 1,482", (25.2, 84.0, 84.0, 109.2), "#b8c4d0"),
            ("卸货 635", (25.2, 50.4, 117.6, 142.8), "#c9a227"),
            ("仓储 564", (50.4, 84.0, 117.6, 134.4), "#a8b5a2"),
            ("设备 282", (50.4, 84.0, 134.4, 142.8), "#8c8c8c"),
        ],
        corridors=[
            ("后勤通道 494", (25.2, 84.0, 109.2, 117.6)),
        ],
        cores=[
            ("梯", (34.0, 37.0, 76.0, 79.0), "#4b5a63"),
            ("梯", (34.0, 37.0, 114.0, 117.0), "#4b5a63"),
            ("货", (50.4, 54.0, 112.0, 117.6), "#3c5545"),
            ("电", (72.0, 75.6, 75.6, 79.2), "#4f6d86"),
        ],
        voids=[("货车坡道", (30.0, 40.0, 124.0, 142.8))],
        pax=[],
        goods=[[(35, 140), (35, 130), (35, 120), (52, 120), (52, 95)]],
    ),
]

FONT = None
for p in ["C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf",
          "C:/Windows/Fonts/simsun.ttc"]:
    if pathlib.Path(p).exists():
        FONT = p
        break


def font(size):
    if FONT:
        return ImageFont.truetype(FONT, size)
    return ImageFont.load_default()


def to_px(x, y, ox, oy, sc):
    return ox + x * sc, oy + (S - y) * sc


def draw_arrow(d, p0, p1, color, width=3):
    d.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = 9
    for s in (+1, -1):
        a = ang + s * 0.45
        d.line([p1, (p1[0] - L * math.cos(a), p1[1] - L * math.sin(a))], fill=color, width=width)


def draw_panel(img, floor, px, py, pw, ph):
    d = ImageDraw.Draw(img)
    ox, oy = px + 18, py + 46
    sc = (pw - 36) / S
    d.rectangle([px, py, px + pw, py + ph], fill="#ffffff", outline="#c9d2dc", width=2)
    d.text((px + 16, py + 12), floor["title"] + "   " + floor["area"], fill="#1a2634", font=font(17))

    # 场地 + 网格
    x0, y0 = to_px(0, S, ox, oy, sc)
    x1, y1 = to_px(S, 0, ox, oy, sc)
    d.rectangle([x0, y0, x1, y1], fill="#eef2e8", outline="#9aa88f", width=1)
    for g in range(0, 18):
        v = g * 8.4
        gx, _ = to_px(v, 0, ox, oy, sc)
        d.line([(gx, y0), (gx, y1)], fill="#dfe5d8", width=1)
        _, gy = to_px(0, v, ox, oy, sc)
        d.line([(x0, gy), (x1, gy)], fill="#dfe5d8", width=1)

    # 楼板轮廓（foot 元组统一为 x0,x1,y0,y1）
    fx0, fx1, fy0, fy1 = floor["foot"]
    a = to_px(fx0, fy1, ox, oy, sc)
    b = to_px(fx1, fy0, ox, oy, sc)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#fbfbf8", outline="#26313d", width=3)

    # 区域
    for name, r, col in floor["zones"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=col, outline="#ffffff", width=2)
        cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        d.text((cx, cy), name, fill="#1f2a33", font=font(12), anchor="mm")

    # 通道
    for name, r in floor["corridors"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill="#f5f0e6", outline="#c8bda8", width=1)
        if (p1[0] - p0[0]) > 55 and (p1[1] - p0[1]) > 16:
            d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), name, fill="#6b6252", font=font(9), anchor="mm")

    # 中庭/洞口
    for name, r in floor["voids"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill="#dfe8ee", outline="#7c9bb0", width=2)
        d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), name, fill="#31556b", font=font(10), anchor="mm")

    # 核心筒
    for name, r, col in floor["cores"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=col, outline="#ffffff", width=1)
        d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), name, fill="#ffffff", font=font(9), anchor="mm")

    # 人流/货流
    for path in floor["pax"]:
        pts = [to_px(x, y, ox, oy, sc) for x, y in path]
        for i in range(len(pts) - 1):
            draw_arrow(d, pts[i], pts[i + 1], "#1e88e5", 3)
    for path in floor["goods"]:
        pts = [to_px(x, y, ox, oy, sc) for x, y in path]
        for i in range(len(pts) - 1):
            draw_arrow(d, pts[i], pts[i + 1], "#f57c00", 3)

    # 主入口/北货场标记
    if floor["key"] == "1F":
        ex, ey = to_px(84, 25.2, ox, oy, sc)
        d.polygon([(ex, ey - 18), (ex - 9, ey - 4), (ex + 9, ey - 4)], fill="#c62828")
        d.text((ex, ey + 13), "南主入口", fill="#c62828", font=font(11), anchor="ma")
    if floor["key"] in ("B1", "1F", "2F", "3F"):
        nx, ny = to_px(136, 138, ox, oy, sc)
        d.line([(nx, ny + 22), (nx, ny)], fill="#26313d", width=2)
        d.polygon([(nx, ny - 2), (nx - 5, ny + 8), (nx + 5, ny + 8)], fill="#26313d")
        d.text((nx, ny + 26), "N", fill="#26313d", font=font(10), anchor="ma")

    return sc


def main():
    W, H = 1760, 1900
    img = Image.new("RGB", (W, H), "#f3f5f2")
    d = ImageDraw.Draw(img)
    d.text((36, 26), "mall_20000 · 阶段12 重排方案 · 四层平面", fill="#1a2634", font=font(30))
    d.text((38, 70), "总板面积 20,250㎡（+1.25%）｜1F 7,762 · 2F 5,080 · 3F 3,457 · B1 3,951｜净使用 15,522㎡ · 通道/中庭 23%",
           fill="#5b6b7b", font=font(14))

    pw, ph = 840, 795
    positions = [(30, 110), (890, 110), (30, 925), (890, 925)]
    for floor, (px, py) in zip(FLOORS, positions):
        draw_panel(img, floor, px, py, pw, ph)

    # 图例
    ly = 1745
    d.text((36, ly), "图例", fill="#1a2634", font=font(16))
    items = [
        ("超市", "#d9a441"), ("精品", "#e8c07a"), ("餐饮", "#d97b5a"),
        ("零售", "#e6b85c"), ("影院", "#6b5b95"), ("电竞", "#4f6d86"),
        ("健身", "#7fb069"), ("阅读", "#c5a3d9"), ("中庭/洞口", "#cfe3f2"),
        ("通道", "#f5f0e6"), ("车库", "#b8c4d0"), ("后勤", "#c9a227"),
        ("核心筒", "#4b5a63"),
    ]
    x = 100
    for i, (name, col) in enumerate(items):
        colx = 36 + (i % 7) * 245
        rowy = ly + 30 + (i // 7) * 30
        d.rectangle([colx, rowy, colx + 18, rowy + 18], fill=col, outline="#8a97a5")
        d.text((colx + 24, rowy + 2), name, fill="#33414f", font=font(12))
    d.line([(36, ly + 95), (66, ly + 95)], fill="#1e88e5", width=4)
    d.text((74, ly + 84), "客流", fill="#33414f", font=font(12))
    d.line([(150, ly + 95), (180, ly + 95)], fill="#f57c00", width=4)
    d.text((188, ly + 84), "货流", fill="#33414f", font=font(12))
    d.text((280, ly + 84), "注：图中数字为分区面积（㎡），面积按 8.4m 柱网整数跨/半跨计算；B1 停车按 30㎡/辆。",
           fill="#5b6b7b", font=font(12))

    out = BASE / "plan_v2.png"
    img.save(out)
    print(f"[OK] {out}  {out.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
