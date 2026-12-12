# -*- coding: utf-8 -*-
"""场景套件 · 蓝图（scene.json → 平面图 PNG）

    python kit/plan.py examples/minimal/scene.json -o out/minimal_plan.png

支持两种输入：
  · 单个场景：{id,name,W,D,floors,primitives,meta}
  · 总图：{site:{W,H}, buildings:[{file:"a.json", x,y}, ...]}（相对 site.json 解析）
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:  # 包内
    from .plate import Plate, INK, SUB, MUTED, font
except ImportError:  # 直接运行脚本
    from plate import Plate, INK, SUB, MUTED, font

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

# 常用色（可按需在 scene.json 里覆盖）
C_PLATE = "#eef2e4"


try:  # 包内
    from .paths import out_dir
except ImportError:  # 直接运行脚本
    from paths import out_dir
try:  # 包内
    from .scene_io import load, bounds as scene_bounds
except ImportError:  # 直接运行脚本
    from scene_io import load, bounds as scene_bounds


def _pz(p):
    z = p.get("z0", p.get("z"))
    return z if isinstance(z, (int, float)) else 0.0


def draw_scene(pl, s, ox=0.0, oy=0.0, floor=None, zmax=None):
    """画一个场景。

    顺序（从下到上）：场地/细节构件 → 楼层区域/单元 → 核心筒 → 体量/屋面 → 标签。
    floor: 只画该楼层的区域/单元/核心筒/标签；None 或 "all" 画全部。
    zmax:  跳过 z0 高于该值的构件。
    """
    sx, sy = s.get("x", 0), s.get("y", 0)
    prims = [p for p in s.get("primitives", [])
             if not (zmax is not None and _pz(p) > zmax)]
    lows = sorted([p for p in prims if p.get("layer") in ("site", "detail")], key=_pz)
    highs = sorted([p for p in prims if p.get("layer") not in ("site", "detail")], key=_pz)

    def draw_prim(p):
        t = p.get("t")
        if t == "box":
            edge = "#a8b0b8" if p.get("layer") == "massing" else None
            pl.rect_px(*_rect_px(pl, (p["x0"], p["x1"], p["y0"], p["y1"]), sx + ox, sy + oy),
                       fill=p["c"], outline=edge)
        elif t == "poly":
            pts = [(x + sx + ox, y + sy + oy) for x, y in p["outer"]]
            holes = [[(x + sx + ox, y + sy + oy) for x, y in h] for h in p.get("holes") or []]
            if holes:
                pl.poly_holes(pts, holes, p["c"])
            else:
                pl.poly(pts, fill=p["c"], outline=None)
        elif t == "cyl":
            pl.circle(p["x"] + sx + ox, p["y"] + sy + oy, p["r"], fill=p["c"], outline=None)
        elif t == "ring":
            pl.circle(p["x"] + sx + ox, p["y"] + sy + oy, (p["r0"] + p["r1"]) / 2,
                      fill=None, outline=p["c"], width=max(1, pl.w(p["r1"] - p["r0"])))

    for p in lows:
        draw_prim(p)

    for f in s.get("floors", []):
        if floor not in (None, "all") and f.get("key") != floor:
            continue
        fz = float(f.get("z") or 0)
        for z in f.get("zones", []):
            if isinstance(z, (list, tuple)):
                name, r, c = z[0], z[1], z[2]
            else:
                name, r, c = z.get("name"), (z["x0"], z["x1"], z["y0"], z["y1"]), z.get("c")
            pl.rect_px(*_rect_px(pl, r, sx + ox, sy + oy), fill=c, outline=None)
        for u in f.get("units", []):
            pl.rect_px(*_rect_px(pl, (u["x0"], u["x1"], u["y0"], u["y1"]), sx + ox, sy + oy),
                       fill=u.get("c", "#d8b06a"), outline=None)
        for c in f.get("cores", []):
            r = c[1] if isinstance(c, (list, tuple)) else (c["x0"], c["x1"], c["y0"], c["y1"])
            ccol = c[2] if isinstance(c, (list, tuple)) else "#e2dbc9"
            pl.rect_px(*_rect_px(pl, r, sx + ox, sy + oy), fill=ccol, outline="#c2b394")

    for p in highs:
        draw_prim(p)

    for f in s.get("floors", []):
        if floor not in (None, "all") and f.get("key") != floor:
            continue
        for lb in f.get("labels", []):
            if lb.get("t"):
                pl.text(lb["x"] + sx + ox, lb["y"] + sy + oy, lb["t"],
                        max(11, int(15 * (lb.get("s", 1.0)))), INK)
    for lb in s.get("labels", []):
        if lb.get("t"):
            pl.text(lb["x"] + sx + ox, lb["y"] + sy + oy, lb["t"],
                    max(11, int(15 * (lb.get("s", 1.0)))), INK)


def _rect_px(pl, r, ox, oy):
    x0, x1, y0, y1 = r[0] + ox, r[1] + ox, r[2] + oy, r[3] + oy
    a, b = pl.P(x0, y1), pl.P(x1, y0)
    return a[0], a[1], b[0], b[1]


def floor_area(s, floor_key):
    """楼层面积：区域 + 单元 + 核心筒（㎡）。"""
    total = 0.0
    for f in s.get("floors", []):
        if floor_key not in (None, "all") and f.get("key") != floor_key:
            continue
        for z in f.get("zones") or []:
            r = z[1] if isinstance(z, (list, tuple)) else (z.get("x0"), z.get("x1"), z.get("y0"), z.get("y1"))
            total += max(0.0, r[1] - r[0]) * max(0.0, r[3] - r[2])
        for u in f.get("units") or []:
            total += max(0.0, u["x1"] - u["x0"]) * max(0.0, u["y1"] - u["y0"])
        for c in f.get("cores") or []:
            if isinstance(c, (list, tuple)):
                r = c[1]
            else:
                r = (c.get("x0"), c.get("x1"), c.get("y0"), c.get("y1"))
            total += max(0.0, r[1] - r[0]) * max(0.0, r[3] - r[2])
    return total


def nice_scale(m):
    for v in (5, 10, 20, 25, 50, 100, 200):
        if v >= m:
            return v
    return 200


def metrics(data):
    rows = []
    multi = len(data.get("scenes", [])) > 1
    if multi:
        W = data["site"]["W"]
        H = data["site"]["H"]
        rows.append(("总图尺寸", f"{W:.0f}×{H:.0f}m"))
        rows.append(("场景数", len(data["scenes"])))
        prims = sum(len(s.get("primitives", [])) for s in data["scenes"])
    else:
        s = data["scenes"][0]
        rows.append(("场景尺寸", f"{s.get('W', 0):.0f}×{s.get('D', 0):.0f}m"))
        if s.get("floors"):
            rows.append(("楼层", len(s["floors"])))
        prims = len(s.get("primitives", []))
    rows.append(("构件数", prims))
    meta = data.get("meta") or data["scenes"][0].get("meta") or {}
    for k, v in meta.items():
        rows.append((str(k), str(v)))
    return rows


LAYER_CN = {
    "site": "场地", "massing": "体量", "roof": "屋面", "detail": "细节", "label": "标注",
    "track": "跑道", "field": "足球场", "court": "球场", "seat": "看台", "facade": "围护",
    "light": "灯具", "mark": "标线", "structure": "钢结构", "equip": "设备",
    "pav": "亭廊", "play": "游乐", "tree": "乔木", "water": "水景", "lawn": "草坪",
    "ground": "地面", "plaza": "广场", "extra": "配套",
}


def legend_items(data):
    """图例：楼层区域 + 构件颜色，按颜色去重。"""
    seen, items = set(), []
    for s in data["scenes"]:
        for f in s.get("floors", []):
            for z in f.get("zones", []):
                if isinstance(z, (list, tuple)):
                    name, c = z[0], z[2]
                else:
                    name, c = z.get("name"), z.get("c")
                if c and c not in seen:
                    seen.add(c)
                    items.append((c, name))
        for p in s.get("primitives", []):
            c = p.get("c")
            if c and c not in seen:
                seen.add(c)
                items.append((c, LAYER_CN.get(p.get("layer"), "细节")))
    return items[:12]


def main():
    ap = argparse.ArgumentParser(description="scene.json → 蓝图 PNG")
    ap.add_argument("scene", help="scene.json 或 site.json")
    ap.add_argument("-o", "--out", default=None, help="输出 PNG（默认 out/<id>_plan.png）")
    ap.add_argument("--size", default="2400x1600", help="画布尺寸，如 2400x1600")
    ap.add_argument("--floor", default=None, help="只画某层（默认第一层；all=全部叠加）")
    ap.add_argument("--zmax", type=float, default=None, help="跳过 z0 高于该值的构件（米）")
    ap.add_argument("--dims", action="store_true", help="画总尺寸（宽/深）")
    ap.add_argument("--sheet", action="store_true", help="分层平面图（每层一格）")
    ap.add_argument("--grid", type=float, default=None, help="画网格，间隔（米）")
    args = ap.parse_args()

    data = load(args.scene)
    try:
        W, H = (int(x) for x in args.size.lower().split("x"))
        if W < 200 or H < 200:
            raise ValueError
    except ValueError:
        print("[FAIL] --size 应形如 2400x1600（且不小于 200）")
        return 1
    multi = len(data["scenes"]) > 1
    if multi:
        name = "多场景总图"
        sub = f"{data['site']['W']:.0f} × {data['site']['H']:.0f} m · {len(data['scenes'])} 个场景"
    else:
        name = data["scenes"][0].get("name", "场景")
        sub = f"{scene_bounds(data)[2] - scene_bounds(data)[0]:.0f} × " \
              f"{scene_bounds(data)[3] - scene_bounds(data)[1]:.0f} m"
    pl = Plate(W, H, f"{name} · 方案蓝图", sub)

    # 图框
    pl.rect_px(48, 150, W - 560, H - 60, fill=C_PLATE, outline="#dde3e8", width=2)
    x0, y0, x1, y1 = scene_bounds(data)
    pl.fit(x0 - 16, y0 - 16, x1 + 16, y1 + 16, (90, 190, W - 610, H - 110))

    # 网格（垫在内容下面）
    if args.grid:
        gx = math.floor(x0 / args.grid) * args.grid
        while gx <= x1 + 0.01:
            if gx >= x0:
                pl.line([(gx, y0), (gx, y1)], 1, "#e4eaee")
            gx += args.grid
        gy = math.floor(y0 / args.grid) * args.grid
        while gy <= y1 + 0.01:
            if gy >= y0:
                pl.line([(x0, gy), (x1, gy)], 1, "#e4eaee")
            gy += args.grid

    # 楼层列表
    floors = []
    for s in data["scenes"]:
        for f in s.get("floors") or []:
            k = f.get("key")
            if k and k not in floors:
                floors.append(k)

    # 多楼层默认出“分层平面图”，每层一格
    sheet = args.sheet or (args.floor is None and len(floors) > 1)
    if sheet and floors:
        n = len(floors)
        cols = 2 if n > 1 else 1
        rows = (n + cols - 1) // cols
        l, t, r, b = 74, 176, W - 592, H - 86
        gap = 24
        cw = (r - l - gap * (cols - 1)) / cols
        ch = (b - t - gap * (rows - 1)) / rows
        span_x = max(1.0, x1 - x0)
        for i, k in enumerate(floors):
            row, col = divmod(i, cols)
            in_row = min(cols, n - row * cols)
            total_w = cols * cw + (cols - 1) * gap
            row_w = in_row * cw + (in_row - 1) * gap
            off = (total_w - row_w) / 2 if in_row < cols else 0.0
            cx = l + col * (cw + gap) + off
            cy = t + row * (ch + gap)
            pl.rect_px(cx, cy, cx + cw, cy + ch, fill="#f8faf6", outline="#cfd8d2", width=2)
            area = sum(floor_area(s, k) for s in data["scenes"])
            pl.d.text((cx + 18, cy + 24), k, font=font(20), fill=INK, anchor="lm")
            pl.d.text((cx + 52, cy + 25), f"{area:,.0f} ㎡", font=font(11.5), fill=SUB, anchor="lm")
            pl.fit(x0 - 6, y0 - 6, x1 + 6, y1 + 6,
                   (cx + 22, cy + 48, cx + cw - 22, cy + ch - 40))
            for s in data["scenes"]:
                draw_scene(pl, s, floor=k, zmax=args.zmax)
            pl.scalebar(cx + 22, cy + ch - 18, nice_scale(span_x / 4))
        pl.north(W - 610, H - 96)
        pl.d.text((W - 540, 112), f"分层平面图 · {n} 层", font=font(12), fill=SUB, anchor="rm")
    else:
        fl = args.floor
        if fl in (None, "all") and floors:
            fl = floors[0]
        for s in data["scenes"]:
            draw_scene(pl, s, floor=fl, zmax=args.zmax)
        if fl not in (None, "all"):
            pl.d.text((W - 540, 118), f"平面层：{fl}", font=font(12), fill=SUB, anchor="rm")

    # 总尺寸
    if args.dims and not sheet:
        pl.dim(x0, y0 - 8, x1, y0 - 8, f"{x1 - x0:.0f} m")
        pl.dim(x0 - 8, y0, x0 - 8, y1, f"{y1 - y0:.0f} m")
    for d in (data.get("dims") or []):
        if isinstance(d, (list, tuple)) and len(d) == 3:
            (ax, ay), (bx, by), label = d[0], d[1], d[2]
            pl.dim(ax, ay, bx, by, str(label))
        elif isinstance(d, (list, tuple)) and len(d) == 2:
            (ax, ay), (bx, by) = d[0], d[1]
            pl.dim(ax, ay, bx, by, "")
        elif isinstance(d, dict):
            a, b, t = d.get("a"), d.get("b"), d.get("t", "")
            if a and b:
                pl.dim(a[0], a[1], b[0], b[1], str(t))

    # 比例尺 / 指北针
    if not sheet:
        pl.scalebar(90, H - 92, nice_scale((x1 - x0) / 4))
        pl.north(W - 620, H - 120)

    # 面板 + 图例
    rows = metrics(data)
    pl.panel(rows, W - 540, 150, 480, title="指标")
    items = legend_items(data)
    if items:
        ly = 200 + 52 + len(rows) * 21
        pl.d.text((W - 518, ly), "图例", font=font(15), fill=INK, anchor="lm")
        pl.legend(items, W - 518, ly + 30, cols=2)

    out = Path(args.out) if args.out else (out_dir() / f"{data['scenes'][0].get('id', 'scene')}_plan.png")
    p = pl.save(out)
    print(f"[OK] {p}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (FileNotFoundError, IsADirectoryError) as e:
        print(f"[FAIL] 文件不存在：{getattr(e, 'filename', None) or e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"[FAIL] JSON 解析失败：第 {e.lineno} 行第 {e.colno} 列 — {e.msg}")
        sys.exit(1)
    except RecursionError:
        print("[FAIL] JSON 嵌套过深")
        sys.exit(1)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, SystemError) as e:
        print(f"[FAIL] 数据格式不对：{type(e).__name__}: {e}")
        sys.exit(1)
