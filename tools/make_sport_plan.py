# -*- coding: utf-8 -*-
"""体育中心 · 方案蓝图（2D）

标准 400m 八道跑道 + 105×68m 足球场 + 四边室内球馆：
北羽毛球 8 片、南排球 4 片、东网球 2 片、西乒乓球 16 台。
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = ROOT
DIST = ROOT / "dist"
PLANS = ROOT / "plans"
BUILD = ROOT / "buildings"
W, H = 240.0, 160.0
TRACK_CX, TRACK_CY = 120.0, 80.0
INNER_R = 36.5
STRAIGHT = 84.39
LANE_W = 1.22
LANES = 8
TRACK_W = LANE_W * LANES
OUTER_R = INNER_R + TRACK_W
FIELD_W, FIELD_D = 105.0, 68.0

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]


def font(size, bold=False):
    for p in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def main():
    img = Image.new("RGB", (2200, 1500), "#f3f5f8")
    d = ImageDraw.Draw(img)

    # 标题
    d.text((54, 34), "体育中心 · 方案蓝图", fill="#1b2735", font=font(40, True))
    d.text((54, 86), "240×160m 建筑 / 300×220m 场地｜标准 400m 八道跑道 + 105×68m 足球场 + 四边室内球馆",
           fill="#5b6b7b", font=font(18))

    # 绘图区
    ox, oy, sc = 70.0, 150.0, 6.0
    pw, ph = W * sc, H * sc

    def P(x, y):
        return (ox + x * sc, oy + (H - y) * sc)

    # 场地
    d.rectangle([P(-15, -12), P(W + 15, H + 12)], fill="#e6e9e4", outline="#c9cfc7", width=2)
    d.text(P(-11, H + 7), "场地 300×220m", fill="#6b7a6b", font=font(14))
    d.rectangle([P(0, 0), P(W, H)], fill="#f7f4ec", outline="#2b3440", width=3)
    d.text(P(2, H + 2), "建筑 240×160m", fill="#2b3440", font=font(15, True))

    # 四边馆底色
    d.rectangle([P(0, 126.3), P(W, H)], fill="#e8eef4", outline="#9fb0c2", width=1)
    d.rectangle([P(0, 0), P(W, 33.7)], fill="#f6e8e2", outline="#c9a08f", width=1)
    d.rectangle([P(208.5, 33.7), P(W, 126.3)], fill="#e7f0e3", outline="#9db58f", width=1)
    d.rectangle([P(0, 33.7), P(31.5, 126.3)], fill="#f4ecd8", outline="#c9b17a", width=1)

    # 跑道：外圈 + 内圈
    def stadium_rect(x0, y0, x1, y1, r, fill=None, outline=None, width=1):
        d.rounded_rectangle([P(x0, y1), P(x1, y0)], radius=r * sc, fill=fill, outline=outline, width=width)

    # 跑道底色
    stadium_rect(TRACK_CX - STRAIGHT / 2 - OUTER_R, TRACK_CY - OUTER_R,
                 TRACK_CX + STRAIGHT / 2 + OUTER_R, TRACK_CY + OUTER_R, OUTER_R, fill="#c96b4a")
    # 内场草坪
    stadium_rect(TRACK_CX - STRAIGHT / 2 - INNER_R, TRACK_CY - INNER_R,
                 TRACK_CX + STRAIGHT / 2 + INNER_R, TRACK_CY + INNER_R, INNER_R, fill="#8fbf6f")
    # 分道线
    for i in range(LANES + 1):
        r = INNER_R + i * LANE_W
        stadium_rect(TRACK_CX - STRAIGHT / 2 - r, TRACK_CY - r,
                     TRACK_CX + STRAIGHT / 2 + r, TRACK_CY + r, r, outline="#f2ece0", width=1)
    # 起终点
    d.line([P(TRACK_CX + STRAIGHT / 2 + 0.3, TRACK_CY - INNER_R),
            P(TRACK_CX + STRAIGHT / 2 + 0.3, TRACK_CY + INNER_R)], fill="#ffffff", width=2)

    # 足球场
    fx0, fx1 = TRACK_CX - FIELD_W / 2, TRACK_CX + FIELD_W / 2
    fy0, fy1 = TRACK_CY - FIELD_D / 2, TRACK_CY + FIELD_D / 2
    d.rectangle([P(fx0, fy0), P(fx1, fy1)], fill="#7fb069", outline="#ffffff", width=2)
    d.line([P(TRACK_CX, fy0), P(TRACK_CX, fy1)], fill="#ffffff", width=2)
    d.ellipse([P(TRACK_CX - 9.15, TRACK_CY - 9.15), P(TRACK_CX + 9.15, TRACK_CY + 9.15)],
              outline="#ffffff", width=2)
    d.ellipse([P(TRACK_CX - 0.5, TRACK_CY - 0.5), P(TRACK_CX + 0.5, TRACK_CY + 0.5)], fill="#ffffff")
    # 禁区/球门区
    for sx in (fx0, fx1 - 16.5):
        d.rectangle([P(sx, TRACK_CY - 20.16), P(sx + 16.5, TRACK_CY + 20.16)], outline="#ffffff", width=2)
    for sx in (fx0, fx1 - 5.5):
        d.rectangle([P(sx, TRACK_CY - 9.16), P(sx + 5.5, TRACK_CY + 9.16)], outline="#ffffff", width=2)
    # 球门
    d.rectangle([P(fx0 - 2.0, TRACK_CY - 3.66), P(fx0, TRACK_CY + 3.66)], outline="#ffffff", width=2)
    d.rectangle([P(fx1, TRACK_CY - 3.66), P(fx1 + 2.0, TRACK_CY + 3.66)], outline="#ffffff", width=2)
    d.text(P(TRACK_CX - 16, TRACK_CY + 21.5), "105×68m 足球场", fill="#1f4a24", font=font(15, True))
    d.text(P(TRACK_CX - 36, TRACK_CY - 49.5), "标准 400m 八道跑道｜内径 36.5m｜直道 84.39m｜道宽 1.22m",
           fill="#7a3520", font=font(13))

    # 北：羽毛球 8 片
    d.text(P(4, 154), "北馆 · 室内羽毛球 8 片", fill="#1e3a5c", font=font(16, True))
    court_w, court_h = 17.4, 10.1
    for row in range(2):
        for col in range(4):
            cx0 = 18 + col * (court_w + 2.0)
            cy0 = 131.0 + row * (court_h + 2.0)
            d.rectangle([P(cx0, cy0), P(cx0 + court_w, cy0 + court_h)],
                        fill="#dfe9d6", outline="#4f7a3f", width=1)
            d.line([P(cx0 + court_w / 2, cy0), P(cx0 + court_w / 2, cy0 + court_h)],
                   fill="#6f9a5a", width=1)
            d.text(P(cx0 + 1.2, cy0 + 7.6), "羽毛球", fill="#2f5a24", font=font(8))

    # 南：排球 4 片
    d.text(P(4, 26), "南馆 · 室内排球 4 片", fill="#6b2e1f", font=font(16, True))
    for row in range(2):
        for col in range(2):
            cx0 = 82 + col * 27.0
            cy0 = 2.0 + row * 15.8
            d.rectangle([P(cx0, cy0), P(cx0 + 24.0, cy0 + 15.0)],
                        fill="#f0d9cc", outline="#9a5b3f", width=1)
            d.line([P(cx0 + 12, cy0), P(cx0 + 12, cy0 + 15)], fill="#b37a5a", width=1)
            d.text(P(cx0 + 1.2, cy0 + 12.0), "排球", fill="#7a3a24", font=font(8))

    # 东：网球 2 片
    d.text(P(210, 120), "东馆 · 室内网球 2 片", fill="#24503a", font=font(14, True))
    for i in range(2):
        cy0 = 44 + i * 38.0
        d.rectangle([P(213, cy0), P(213 + 18.3, cy0 + 36.6)],
                    fill="#d9ead9", outline="#3f7a55", width=1)
        d.line([P(213 + 9.15, cy0), P(213 + 9.15, cy0 + 36.6)], fill="#6a9a7a", width=1)
        d.text(P(214, cy0 + 33), "网球", fill="#2f5a40", font=font(8))

    # 西：乒乓球 16 台
    d.text(P(3, 120), "西馆 · 乒乓球 16 台", fill="#5b4418", font=font(14, True))
    for row in range(4):
        for col in range(4):
            tx = 3.0 + col * 7.0
            ty = 52.0 + row * 16.0
            d.rectangle([P(tx, ty), P(tx + 5.0, ty + 9.0)],
                        fill="#efe2be", outline="#a8893f", width=1)
            d.text(P(tx + 1.2, ty + 6.5), "乒", fill="#6b531f", font=font(8))

    # 四角
    corners = [
        ("西南 · 主入口/票务", 0, 0, 31.5, 33.7, "#e8dcc4"),
        ("东南 · 更衣/淋浴", 208.5, 0, 240, 33.7, "#e8dcc4"),
        ("西北 · 器材/急救", 0, 126.3, 31.5, 160, "#e8dcc4"),
        ("东北 · 媒体/办公", 208.5, 126.3, 240, 160, "#e8dcc4"),
    ]
    for name, x0, y0, x1, y1, c in corners:
        d.rectangle([P(x0, y0), P(x1, y1)], fill=c, outline="#b9a98a", width=1)
        d.text(P(x0 + 1.5, y0 + 1.5), name, fill="#5b4a2a", font=font(8))

    # 看台
    d.text(P(72, 130.8), "北看台 1,000 座（伸缩）", fill="#5b4a2a", font=font(9))
    d.text(P(72, 32.0), "南看台 1,000 座（伸缩）", fill="#5b4a2a", font=font(9))

    # 入口
    d.rectangle([P(105, -2), P(135, 1.2)], fill="#c96b4a")
    d.text(P(106, -5.5), "南主入口", fill="#7a2f1c", font=font(11, True))
    d.rectangle([P(238.8, 70), P(242, 90)], fill="#c96b4a")
    d.text(P(225, 92), "东入口", fill="#7a2f1c", font=font(10))
    d.rectangle([P(-2, 70), P(1.2, 90)], fill="#c96b4a")
    d.text(P(3, 92), "西入口", fill="#7a2f1c", font=font(10))
    d.rectangle([P(105, 158.8), P(135, 162)], fill="#8a9a6a")
    d.text(P(106, 163), "北运动员/器材入口", fill="#4a5a2a", font=font(9))

    # 跑道标注
    d.line([P(TRACK_CX, TRACK_CY), P(TRACK_CX + OUTER_R, TRACK_CY)], fill="#7a3520", width=1)
    d.text(P(TRACK_CX + 22, TRACK_CY + 1.5), "外径 46.26m", fill="#7a3520", font=font(9))
    d.line([P(TRACK_CX - STRAIGHT / 2 - OUTER_R, TRACK_CY), P(TRACK_CX - STRAIGHT / 2 - OUTER_R, TRACK_CY + 10)],
           fill="#7a3520", width=1)
    d.text(P(TRACK_CX - 74, TRACK_CY - 9), "内场 157.39×73m", fill="#2f5a24", font=font(8))

    # 右侧指标表
    tx, ty = 1545, 150
    d.rectangle([tx - 12, ty - 12, 2185, 1390], fill="#ffffff", outline="#d8dfe6", width=2)
    d.text((tx, ty), "方案指标", fill="#1b2735", font=font(24, True))
    rows = [
        ("建筑占地", "240×160m = 38,400㎡"),
        ("场地", "300×220m = 66,000㎡"),
        ("标准跑道", "400m / 8 道 / 内径 36.5m"),
        ("直道 / 道宽", "84.39m / 1.22m"),
        ("跑道外廓", "176.91×92.52m"),
        ("足球场", "105×68m"),
        ("北馆 羽毛球", "8 片（13.4×6.1m）"),
        ("南馆 排球", "4 片（18×9m）"),
        ("东馆 网球", "2 片（23.77×10.97m）"),
        ("西馆 乒乓球", "16 台（2.74×1.525m）"),
        ("看台", "南北各 1,000 座，伸缩"),
        ("1F 建筑面积", "38,400㎡"),
        ("2F 配套", "6,000㎡（健身/办公/媒体）"),
        ("总建筑面积", "44,400㎡"),
        ("建筑高度", "中央 24m / 四馆 12m"),
        ("结构", "中央钢桁架 177m + 四馆 30m 跨"),
        ("停车", "300 辆（南/东侧）"),
        ("容积率", "0.67（44,400/66,000）"),
    ]
    yy = ty + 48
    for k, v in rows:
        d.text((tx, yy), k, fill="#5b6b7b", font=font(14))
        d.text((tx + 210, yy), v, fill="#1b2735", font=font(14, True))
        d.line([tx, yy + 27, 2170, yy + 27], fill="#edf0f4", width=1)
        yy += 42

    # 底部剖面示意
    sy = 1135
    d.text((70, sy), "剖面示意（南北向）", fill="#1b2735", font=font(18, True))
    base_y = sy + 150
    d.line([70, base_y, 1500, base_y], fill="#6b7a8b", width=2)
    # 四馆
    d.rectangle([90, base_y - 72, 380, base_y], fill="#e8eef4", outline="#6b7a8b", width=1)
    d.text((100, base_y - 92), "北馆 12m", fill="#33414f", font=font(13))
    d.rectangle([1210, base_y - 72, 1490, base_y], fill="#f6e8e2", outline="#6b7a8b", width=1)
    d.text((1220, base_y - 92), "南馆 12m", fill="#33414f", font=font(13))
    # 中央
    d.rectangle([380, base_y - 140, 1210, base_y], fill="#f2f6fa", outline="#6b7a8b", width=1)
    d.arc([430, base_y - 88, 1160, base_y + 6], 180, 360, fill="#c96b4a", width=3)
    d.text((620, base_y - 160), "中央赛场 24m｜钢桁架 177m 跨", fill="#33414f", font=font(13))
    d.text((620, base_y - 112), "400m 跑道 / 足球场 / 可伸缩看台", fill="#5b6b7b", font=font(12))

    # 图例
    ly = 1380
    legend = [
        ("#c96b4a", "跑道"), ("#7fb069", "足球场"), ("#dfe9d6", "羽毛球"),
        ("#f0d9cc", "排球"), ("#d9ead9", "网球"), ("#efe2be", "乒乓球"),
        ("#e8dcc4", "配套"), ("#f7f4ec", "环廊/看台"),
    ]
    lx = 70
    for c, name in legend:
        d.rectangle([lx, ly, lx + 16, ly + 16], fill=c, outline="#9aa5b0")
        d.text((lx + 22, ly), name, fill="#33414f", font=font(12))
        lx += 150

    d.text((70, 1430), "注：跑道按 World Athletics 标准 400m、8 道、内径 36.5m、道宽 1.22m；球馆尺寸含缓冲区，"
                       "足球场 105×68m，四馆围绕中央赛场布置。",
           fill="#7b8794", font=font(12))

    PLANS.mkdir(exist_ok=True)
    out = PLANS / "sports_center_plan.png"
    img.save(out)
    print(f"[OK] {out}  {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
