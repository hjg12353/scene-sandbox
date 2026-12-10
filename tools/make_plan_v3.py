# -*- coding: utf-8 -*-
"""阶段12 修正版：20,000㎡ 占地 / 四层整层 / 真实店铺组合 → plan_v3.png"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = ROOT
DIST = ROOT / "dist"
PLANS = ROOT / "plans"
BUILD = ROOT / "buildings"
S = 142.8

FLOORS = [
    dict(
        key="1F", title="1F · 超市 + 零售 + 餐饮", area="20,392㎡",
        foot=(0, 142.8, 0, 142.8),
        zones=[
            ("超市 5,000", (0, 84, 84, 142.8), "#d9a441"),
            ("零售 4,000", (0, 84, 42, 84), "#e8c07a"),
            ("零售 700", (84, 100.8, 0, 42), "#e8c07a"),
            ("餐饮 2,000", (0, 42, 0, 42), "#d97b5a"),
            ("餐饮 350", (42, 58.8, 0, 21), "#d97b5a"),
            ("中庭 2,000", (84, 142.8, 42, 84), "#cfe3f2"),
            ("后勤 3,000", (84, 142.8, 84, 142.8), "#a8b5a2"),
            ("通道", (58.8, 84, 0, 42), "#f5f0e6"),
        ],
        notes=[],
        units=[
            (0, 16, 0, 21, "餐"), (16, 32, 0, 21, "餐"), (32, 48, 0, 21, "餐"),
            (0, 10, 21, 42, "小"), (10, 20, 21, 42, "小"), (20, 30, 21, 42, "小"),
        ],
        voids=[("货车坡道", (30, 40, 124, 142.8))],
        cores=[
            ("梯", (0, 4, 0, 4), "#4b5a63"), ("梯", (138.8, 142.8, 0, 4), "#4b5a63"),
            ("梯", (0, 4, 138.8, 142.8), "#4b5a63"), ("梯", (138.8, 142.8, 138.8, 142.8), "#4b5a63"),
            ("电", (78, 81.6, 42, 45.6), "#4f6d86"), ("电", (81.6, 85.2, 42, 45.6), "#4f6d86"),
            ("货", (30, 33.6, 117.6, 121.2), "#3c5545"),
            ("卫", (42, 50.4, 42, 46.2), "#585c60"),
        ],
        pax=[[(71, 0), (71, 21), (71, 42), (84, 50), (100, 60), (100, 80)]],
        goods=[[(35, 140), (35, 120), (35, 100), (35, 90)]],
    ),
    dict(
        key="2F", title="2F · 餐饮大小店 + 零售 + 娱乐", area="20,392㎡",
        foot=(0, 142.8, 0, 142.8),
        zones=[
            ("餐饮 6,000", (0, 84, 84, 142.8), "#d97b5a"),
            ("后厨 1,058", (42, 84, 117.6, 142.8), "#b85c43"),
            ("餐饮 800", (0, 42, 63, 84), "#d97b5a"),
            ("零售 5,000", (0, 84, 0, 63), "#e6b85c"),
            ("娱乐 2,000", (84, 142.8, 0, 42), "#c5a3d9"),
            ("中庭 2,000", (84, 142.8, 42, 84), "#cfe3f2"),
            ("后勤 2,000", (84, 142.8, 84, 142.8), "#a8b5a2"),
        ],
        notes=[],
        units=[
            (0, 20, 117.6, 142.8, "火锅500"), (20, 40, 117.6, 142.8, "烧烤500"),
            (0, 15, 105.6, 117.6, "中餐180"), (15, 30, 105.6, 117.6, "中餐180"),
            (30, 45, 105.6, 117.6, "中餐180"), (0, 15, 96.6, 108, "中餐180"),
        ],
        voids=[("中庭挑空 2,000", (84, 142.8, 42, 84))],
        cores=[
            ("梯", (0, 4, 0, 4), "#4b5a63"), ("梯", (138.8, 142.8, 0, 4), "#4b5a63"),
            ("梯", (0, 4, 138.8, 142.8), "#4b5a63"), ("梯", (138.8, 142.8, 138.8, 142.8), "#4b5a63"),
            ("电", (78, 81.6, 42, 45.6), "#4f6d86"), ("电", (81.6, 85.2, 42, 45.6), "#4f6d86"),
            ("货", (30, 33.6, 117.6, 121.2), "#3c5545"),
            ("卫", (42, 50.4, 42, 46.2), "#585c60"),
        ],
        pax=[[(100, 50), (100, 70), (84, 80), (70, 90), (50, 100), (30, 100)]],
        goods=[[(35, 140), (35, 120), (35, 100)]],
    ),
    dict(
        key="3F", title="3F · 影院 6 厅 + 电竞 10 厅 + 健身/阅读", area="20,392㎡",
        foot=(0, 142.8, 0, 142.8),
        zones=[
            ("影院 3,000", (0, 84, 84, 142.8), "#6b5b95"),
            # 阅读移到东北角，远离西南角电竞；中间隔影院前厅/后勤
            ("阅读 1,500", (84, 142.8, 84, 142.8), "#c5a3d9"),
            ("电竞 2,000", (0, 50.4, 0, 42), "#4f6d86"),
            ("健身 1,500", (0, 42, 42, 84), "#7fb069"),
            ("餐饮零售 4,000", (50.4, 84, 0, 42), "#e6b85c"),
            ("餐饮零售 2,000", (84, 142.8, 0, 42), "#e6b85c"),
            ("中庭 2,000", (84, 142.8, 42, 84), "#cfe3f2"),
            ("后勤 2,000", (42, 84, 42, 84), "#a8b5a2"),
        ],
        notes=[],
        units=[
            (0, 20, 84, 108, "400"), (20, 40, 84, 108, "400"),
            (0, 20, 108, 132, "400"), (20, 40, 108, 132, "400"),
            (40, 70, 84, 116, "700"), (40, 70, 116, 142.8, "700"),
        ],
        voids=[("中庭挑空 2,000", (84, 142.8, 42, 84))],
        cores=[
            ("梯", (0, 4, 0, 4), "#4b5a63"), ("梯", (138.8, 142.8, 0, 4), "#4b5a63"),
            ("梯", (0, 4, 138.8, 142.8), "#4b5a63"), ("梯", (138.8, 142.8, 138.8, 142.8), "#4b5a63"),
            ("电", (78, 81.6, 42, 45.6), "#4f6d86"), ("电", (81.6, 85.2, 42, 45.6), "#4f6d86"),
            ("货", (30, 33.6, 117.6, 121.2), "#3c5545"),
            ("卫", (42, 50.4, 42, 46.2), "#585c60"),
        ],
        pax=[[(100, 50), (100, 70), (84, 80), (70, 90), (50, 100), (30, 100)]],
        goods=[[(35, 140), (35, 120), (35, 100), (35, 90)]],
    ),
    dict(
        key="B1", title="B1 · 400 车位 + 卸货/仓储/设备", area="20,392㎡",
        foot=(0, 142.8, 0, 142.8),
        zones=[
            ("停车 12,000", (0, 100.8, 0, 84), "#b8c4d0"),
            ("停车 2,258", (0, 67.2, 84, 117.6), "#b8c4d0"),
            ("卸货 3,000", (0, 58.8, 84, 142.8), "#c9a227"),
            ("仓储 2,500", (58.8, 100.8, 84, 142.8), "#a8b5a2"),
            ("设备 1,500", (100.8, 142.8, 84, 142.8), "#8c8c8c"),
        ],
        notes=[("约 400 辆 · 30㎡/辆", (50, 65)), ("货车坡道 → 卸货 → 货梯", (29, 130))],
        units=[],
        voids=[("货车坡道", (30, 40, 124, 142.8))],
        cores=[
            ("梯", (0, 4, 0, 4), "#4b5a63"), ("梯", (138.8, 142.8, 0, 4), "#4b5a63"),
            ("梯", (0, 4, 138.8, 142.8), "#4b5a63"), ("梯", (138.8, 142.8, 138.8, 142.8), "#4b5a63"),
            ("电", (78, 81.6, 42, 45.6), "#4f6d86"), ("电", (81.6, 85.2, 42, 45.6), "#4f6d86"),
            ("货", (30, 33.6, 117.6, 121.2), "#3c5545"),
        ],
        pax=[],
        goods=[[(35, 140), (35, 130), (35, 120), (35, 100), (52, 100)]],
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


def arrow(d, p0, p1, color, width=3):
    d.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = 9
    for s in (+1, -1):
        a = ang + s * 0.45
        d.line([p1, (p1[0] - L * math.cos(a), p1[1] - L * math.sin(a))], fill=color, width=width)


def draw_panel(img, floor, px, py, pw, ph):
    d = ImageDraw.Draw(img)
    ox, oy = px + 16, py + 44
    sc = (pw - 32) / S
    d.rectangle([px, py, px + pw, py + ph], fill="#ffffff", outline="#c9d2dc", width=2)
    d.text((px + 14, py + 10), floor["title"] + "   " + floor["area"], fill="#1a2634", font=font(16))

    x0, y0 = to_px(0, S, ox, oy, sc)
    x1, y1 = to_px(S, 0, ox, oy, sc)
    d.rectangle([x0, y0, x1, y1], fill="#eef2e8", outline="#9aa88f", width=1)
    for g in range(0, 18):
        v = g * 8.4
        gx, _ = to_px(v, 0, ox, oy, sc)
        d.line([(gx, y0), (gx, y1)], fill="#dfe5d8", width=1)
        _, gy = to_px(0, v, ox, oy, sc)
        d.line([(x0, gy), (x1, gy)], fill="#dfe5d8", width=1)

    fx0, fx1, fy0, fy1 = floor["foot"]
    a = to_px(fx0, fy1, ox, oy, sc)
    b = to_px(fx1, fy0, ox, oy, sc)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#fbfbf8", outline="#26313d", width=3)

    for name, r, col in floor["zones"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=col, outline="#ffffff", width=2)
        d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), name, fill="#1f2a33", font=font(12), anchor="mm")

    for r in floor.get("units", []):
        rx0, rx1, ry0, ry1, label = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], outline="#7a4a2a", width=1)

    for name, r in floor["voids"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill="#dfe8ee", outline="#7c9bb0", width=2)
        d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), name, fill="#31556b", font=font(10), anchor="mm")

    for name, r, col in floor["cores"]:
        rx0, rx1, ry0, ry1 = r
        p0 = to_px(rx0, ry1, ox, oy, sc)
        p1 = to_px(rx1, ry0, ox, oy, sc)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=col, outline="#ffffff", width=1)
        d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), name, fill="#ffffff", font=font(9), anchor="mm")

    for txt, (x, y) in floor.get("notes", []):
        px2, py2 = to_px(x, y, ox, oy, sc)
        d.text((px2, py2), txt, fill="#4a2d18", font=font(9), anchor="mm")

    for path in floor["pax"]:
        pts = [to_px(x, y, ox, oy, sc) for x, y in path]
        for i in range(len(pts) - 1):
            arrow(d, pts[i], pts[i + 1], "#1e88e5", 3)
    for path in floor["goods"]:
        pts = [to_px(x, y, ox, oy, sc) for x, y in path]
        for i in range(len(pts) - 1):
            arrow(d, pts[i], pts[i + 1], "#f57c00", 3)

    if floor["key"] == "1F":
        ex, ey = to_px(71, 0, ox, oy, sc)
        d.polygon([(ex, ey - 18), (ex - 9, ey - 4), (ex + 9, ey - 4)], fill="#c62828")
        d.text((ex, ey + 13), "南主入口", fill="#c62828", font=font(11), anchor="ma")

    nx, ny = to_px(136, 138, ox, oy, sc)
    d.line([(nx, ny + 22), (nx, ny)], fill="#26313d", width=2)
    d.polygon([(nx, ny - 2), (nx - 5, ny + 8), (nx + 5, ny + 8)], fill="#26313d")
    d.text((nx, ny + 26), "N", fill="#26313d", font=font(10), anchor="ma")


def main():
    W, H = 1760, 1900
    img = Image.new("RGB", (W, H), "#f3f5f2")
    d = ImageDraw.Draw(img)
    d.text((36, 24), "mall_20000 · 阶段12 修正版 · 四层整层平面", fill="#1a2634", font=font(29))
    d.text((38, 68), "占地 20,392㎡｜地上 1F/2F/3F 各 20,392㎡（地上 FAR 3.0）｜含 B1 总建面 81,568㎡｜可租 36,000㎡ + 400 车位",
           fill="#5b6b7b", font=font(14))

    pw, ph = 840, 795
    positions = [(30, 108), (890, 108), (30, 923), (890, 923)]
    for floor, (px, py) in zip(FLOORS, positions):
        draw_panel(img, floor, px, py, pw, ph)

    ly = 1745
    d.text((36, ly), "图例", fill="#1a2634", font=font(16))
    items = [
        ("超市", "#d9a441"), ("零售", "#e8c07a"), ("餐饮", "#d97b5a"),
        ("娱乐/阅读", "#c5a3d9"), ("影院", "#6b5b95"), ("电竞", "#4f6d86"),
        ("健身", "#7fb069"), ("中庭/洞口", "#cfe3f2"), ("通道", "#f5f0e6"),
        ("车库", "#b8c4d0"), ("卸货", "#c9a227"), ("后勤", "#a8b5a2"),
        ("核心筒", "#4b5a63"),
    ]
    for i, (name, col) in enumerate(items):
        colx = 36 + (i % 7) * 245
        rowy = ly + 30 + (i // 7) * 30
        d.rectangle([colx, rowy, colx + 18, rowy + 18], fill=col, outline="#8a97a5")
        d.text((colx + 24, rowy + 2), name, fill="#33414f", font=font(12))
    d.line([(36, ly + 95), (66, ly + 95)], fill="#1e88e5", width=4)
    d.text((74, ly + 84), "客流", fill="#33414f", font=font(12))
    d.line([(150, ly + 95), (180, ly + 95)], fill="#f57c00", width=4)
    d.text((188, ly + 84), "货流", fill="#33414f", font=font(12))
    d.text((280, ly + 84), "注：同一业态内按真实店铺需求分大/中/小；2F 餐饮 2×500 火锅烧烤、6×180 中型、10×50 奶茶面包、4×25 档口、1,200 共享座位。",
           fill="#5b6b7b", font=font(12))

    PLANS.mkdir(exist_ok=True)
    out = PLANS / "plan_v3.png"
    img.save(out)
    print(f"[OK] {out}  {out.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
