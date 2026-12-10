# -*- coding: utf-8 -*-
"""场景套件 · 蓝图（scene.json → 平面图 PNG）

    python kit/plan.py examples/minimal/scene.json -o out/minimal_plan.png

支持两种输入：
  · 单个场景：{id,name,W,D,floors,primitives,meta}
  · 总图：{site:{W,H}, buildings:[{file:"a.json", x,y}, ...]}（相对 site.json 解析）
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plate import Plate, INK, SUB, MUTED, font  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

# 常用色（可按需在 scene.json 里覆盖）
C_PLATE = "#eef2e4"


from scene_io import load, bounds as scene_bounds  # noqa: E402


def draw_scene(pl, s, ox=0.0, oy=0.0, floor=None, zmax=None):
    """画一个场景：区域 → 单元 → 核心筒 → 构件 → 标签。

    floor: 只画该楼层的区域/单元/核心筒/标签；None 或 "all" 画全部。
    zmax:  跳过 z0 高于该值的构件（例如做“地面层平面”时滤掉屋面）。
    """
    sx, sy = s.get("x", 0), s.get("y", 0)
    for f in s.get("floors", []):
        if floor not in (None, "all") and f.get("key") != floor:
            continue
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
            r = (c[1] if isinstance(c, (list, tuple)) else (c["x0"], c["x1"], c["y0"], c["y1"]))
            pl.rect_px(*_rect_px(pl, r, sx + ox, sy + oy), fill="#e2dbc9", outline="#c2b394")

    for p in s.get("primitives", []):
        if zmax is not None:
            z0 = p.get("z0", p.get("z"))
            if isinstance(z0, (int, float)) and z0 > zmax:
                continue
        t = p.get("t")
        if t == "box":
            edge = "#a8b0b8" if p.get("layer") == "massing" else None
            pl.rect_px(*_rect_px(pl, (p["x0"], p["x1"], p["y0"], p["y1"]), sx + ox, sy + oy),
                       fill=p["c"], outline=edge)
        elif t == "poly":
            pts = [(x + sx + ox, y + sy + oy) for x, y in p["outer"]]
            pl.poly(pts, fill=p["c"], outline=None)
        elif t == "cyl":
            pl.circle(p["x"] + sx + ox, p["y"] + sy + oy, p["r"], fill=p["c"], outline=None)
        elif t == "ring":
            pl.circle(p["x"] + sx + ox, p["y"] + sy + oy, (p["r0"] + p["r1"]) / 2,
                      fill=None, outline=p["c"], width=max(1, pl.w(p["r1"] - p["r0"])))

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


def metrics(data):
    rows = []
    if "scenes" in data:
        W = data["site"]["W"]
        H = data["site"]["H"]
        rows.append(("总图尺寸", f"{W:.0f}×{H:.0f}m"))
        rows.append(("场景数", len(data["scenes"])))
        prims = sum(len(s.get("primitives", [])) for s in data["scenes"])
    else:
        s = data["scenes"][0]
        rows.append(("场景尺寸", f"{s.get('W', 0):.0f}×{s.get('D', 0):.0f}m"))
        rows.append(("楼层", len(s.get("floors", []))))
        prims = len(s.get("primitives", []))
    rows.append(("构件数", prims))
    meta = data.get("meta") or data["scenes"][0].get("meta") or {}
    for k, v in meta.items():
        rows.append((str(k), str(v)))
    return rows


def legend_items(data):
    """图例：取各楼层区域的颜色/名称，去重。"""
    seen, items = set(), []
    scenes = data["scenes"]
    for s in scenes:
        for f in s.get("floors", []):
            for z in f.get("zones", []):
                if isinstance(z, (list, tuple)):
                    name, c = z[0], z[2]
                else:
                    name, c = z.get("name"), z.get("c")
                key = (c, name)
                if key not in seen:
                    seen.add(key)
                    items.append((c, name))
    return items[:12]


def main():
    ap = argparse.ArgumentParser(description="scene.json → 蓝图 PNG")
    ap.add_argument("scene", help="scene.json 或 site.json")
    ap.add_argument("-o", "--out", default=None, help="输出 PNG（默认 out/<id>_plan.png）")
    ap.add_argument("--size", default="2400x1600", help="画布尺寸，如 2400x1600")
    ap.add_argument("--floor", default=None, help="只画某层（默认第一层；all=全部叠加）")
    ap.add_argument("--zmax", type=float, default=None, help="跳过 z0 高于该值的构件（米）")
    ap.add_argument("--dims", action="store_true", help="画总尺寸（宽/深）")
    ap.add_argument("--grid", type=float, default=None, help="画网格，间隔（米）")
    args = ap.parse_args()

    data = load(args.scene)
    W, H = (int(x) for x in args.size.lower().split("x"))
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

    fl = args.floor
    if fl is None:
        for s in data["scenes"]:
            floors = s.get("floors") or []
            fl = floors[0].get("key") if floors else "all"
            break
    for s in data["scenes"]:
        draw_scene(pl, s, floor=fl, zmax=args.zmax)
    if fl not in (None, "all"):
        pl.d.text((W - 540, 118), f"平面层：{fl}", font=font(12), fill=SUB, anchor="rm")

    # 总尺寸
    if args.dims:
        pl.dim(x0, y0 - 8, x1, y0 - 8, f"{x1 - x0:.0f} m")
        pl.dim(x0 - 8, y0, x0 - 8, y1, f"{y1 - y0:.0f} m")
    for d in (data.get("dims") or []):
        if isinstance(d, (list, tuple)) and len(d) == 2:
            (ax, ay), (bx, by) = d[0], d[1]
            pl.dim(ax, ay, bx, by, str(d[1] if isinstance(d[1], str) else ""))
        elif isinstance(d, dict):
            a, b, t = d.get("a"), d.get("b"), d.get("t", "")
            if a and b:
                pl.dim(a[0], a[1], b[0], b[1], str(t))

    # 比例尺 / 指北针
    pl.scalebar(90, H - 92, 50)
    pl.north(W - 620, H - 120)

    # 面板 + 图例
    rows = metrics(data)
    pl.panel(rows, W - 540, 150, 480, title="指标")
    items = legend_items(data)
    if items:
        ly = 200 + 52 + len(rows) * 21
        pl.d.text((W - 518, ly), "图例", font=font(15), fill=INK, anchor="lm")
        pl.legend(items, W - 518, ly + 30, cols=2)

    out = Path(args.out) if args.out else (ROOT / "out" / f"{data['scenes'][0].get('id', 'scene')}_plan.png")
    p = pl.save(out)
    print(f"[OK] {p}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
