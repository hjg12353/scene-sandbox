# -*- coding: utf-8 -*-
"""场景套件 · 红线导入（GeoJSON / 坐标表 → scene.json）

    python kit/import_site.py 红线.geojson -o out/my_site.json --name "某地块"
    python kit/import_site.py 坐标.json   -o out/my_site.json     # [[x,y], ...] 或 [[lon,lat], ...]

支持：
  · GeoJSON：FeatureCollection / Feature / Polygon / MultiPolygon
  · 纯坐标表：[[x,y], ...] 一圈；或 [[[x,y],...], ...] 多块
经纬度会自动转成局部米（等距近似），也可以用 --unit m 强制按米处理。

输出一个只有场地红线的 scene.json，之后在上面加建筑、画蓝图、出查看器。
"""
import argparse
import json
import math
import sys
from pathlib import Path

try:  # 包内
    from .paths import out_dir
except ImportError:  # 直接运行脚本
    from paths import out_dir
LAT_M = 110540.0
LON_M = 111320.0


# ---------------------------------------------------------------- 解析
def rings_of(data):
    """把各种输入统一成 [[(x,y), ...], ...]（每个元素是一个外环）。"""
    if isinstance(data, list):
        if not data:
            return []
        first = data[0]
        if isinstance(first, (list, tuple)) and len(first) == 2 and isinstance(first[0], (int, float)):
            return [[(float(p[0]), float(p[1])) for p in data]]
        out = []
        for ring in data:
            out.append([(float(p[0]), float(p[1])) for p in ring])
        return out

    t = data.get("type")
    if t == "FeatureCollection":
        out = []
        for f in data.get("features", []):
            out += rings_of(f)
        return out
    if t == "Feature":
        return rings_of(data.get("geometry") or {})
    if t == "GeometryCollection":
        out = []
        for g in data.get("geometries", []):
            out += rings_of(g)
        return out
    if t == "Polygon":
        return [[(float(p[0]), float(p[1])) for p in data["coordinates"][0]]]
    if t == "MultiPolygon":
        return [[(float(p[0]), float(p[1])) for p in poly[0]] for poly in data["coordinates"]]
    raise SystemExit(f"[FAIL] 不支持的 GeoJSON 类型：{t}")


def looks_geo(rings):
    """判断是不是经纬度坐标。

    规则：超出 ±180/±90 → 米；跨度 >1.5° → 米（红线不会横跨上百公里）；
    且必须落在常见经纬度范围（经度 >60 或纬度 >15），避免把以 0 为原点的
    局部米坐标误判成经纬度。
    """
    pts = [p for r in rings for p in r]
    if not pts:
        return False
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if max(abs(v) for v in xs) > 180.0 or max(abs(v) for v in ys) > 90.0:
        return False
    if (max(xs) - min(xs)) > 1.5 or (max(ys) - min(ys)) > 1.5:
        return False
    return min(xs) > 60.0 or min(ys) > 15.0


def project(rings, geo):
    """经纬度 → 局部米；返回投影后的环列表。"""
    if not geo:
        return rings
    lon0 = sum(p[0] for r in rings for p in r) / sum(len(r) for r in rings)
    lat0 = sum(p[1] for r in rings for p in r) / sum(len(r) for r in rings)
    kx = LON_M * math.cos(math.radians(lat0))
    return [[((x - lon0) * kx, (y - lat0) * LAT_M) for x, y in r] for r in rings]


# ---------------------------------------------------------------- 几何
def area_m2(ring):
    s = 0.0
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        s += x0 * y1 - x1 * y0
    return abs(s) / 2.0


def perimeter(ring):
    s = 0.0
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        s += math.hypot(x1 - x0, y1 - y0)
    return s


def ribbon_ring(ring, w):
    """沿环画一圈带状线（做红线用）。"""
    n = len(ring)
    left, right = [], []
    for i in range(n):
        p0, p1 = ring[(i - 1) % n], ring[(i + 1) % n]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        x, y = ring[i]
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
    return left + list(reversed(right))


def centroid(ring):
    """多边形质心（面积加权）。"""
    a = cx = cy = 0.0
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    if abs(a) < 1e-9:
        return sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    return cx / (3 * a), cy / (3 * a)


# ---------------------------------------------------------------- 主流程
def main():
    ap = argparse.ArgumentParser(description="红线 / 坐标 → scene.json")
    ap.add_argument("source", help="GeoJSON 或 JSON 坐标表")
    ap.add_argument("-o", "--out", default=None, help="输出 scene.json")
    ap.add_argument("--id", default=None, help="场景 id（默认取文件名）")
    ap.add_argument("--name", default=None, help="场景名")
    ap.add_argument("--margin", type=float, default=6.0, help="四周留白（米），默认 6")
    ap.add_argument("--unit", choices=["auto", "geo", "m"], default="auto",
                    help="坐标系：auto 自动判断 / geo 经纬度 / m 米")
    ap.add_argument("--fill", default="#e7ebdf", help="用地填充色")
    ap.add_argument("--edge", default="#b5493a", help="红线颜色")
    ap.add_argument("--no-outline", action="store_true", help="不画红线描边")
    args = ap.parse_args()

    src = Path(args.source)
    if not src.exists():
        print(f"[FAIL] 文件不存在：{src}")
        return 1
    raw = json.loads(src.read_text(encoding="utf-8-sig"))

    rings = rings_of(raw)
    if not rings:
        print("[FAIL] 没读到任何多边形")
        return 1
    for r in rings:
        if len(r) >= 4 and r[0] == r[-1]:
            r.pop()

    geo = (args.unit == "geo") or (args.unit == "auto" and looks_geo(rings))
    rings = project(rings, geo)

    minx = min(p[0] for r in rings for p in r)
    miny = min(p[1] for r in rings for p in r)
    maxx = max(p[0] for r in rings for p in r)
    maxy = max(p[1] for r in rings for p in r)
    dx, dy = minx - args.margin, miny - args.margin
    rings = [[(x - dx, y - dy) for x, y in r] for r in rings]

    W = maxx - minx + 2 * args.margin
    D = maxy - miny + 2 * args.margin
    area = sum(area_m2(r) for r in rings)
    peri = sum(perimeter(r) for r in rings)

    prims = []
    for k, r in enumerate(rings):
        prims.append(dict(t="poly", outer=[[round(x, 2), round(y, 2)] for x, y in r],
                          z=0.05, c=args.fill, layer="site"))
        if not args.no_outline:
            prims.append(dict(t="poly", outer=[[round(x, 2), round(y, 2)] for x, y in ribbon_ring(r, 1.2)],
                              z=0.12, c=args.edge, layer="site"))

    cx, cy = centroid(rings[0])
    sid = args.id or src.stem.replace(" ", "_")
    scene = {
        "id": sid,
        "name": args.name or src.stem,
        "W": round(W, 1),
        "D": round(D, 1),
        "slab": False,
        "meta": {
            "用地面积": f"{area:,.0f}㎡（{area / 10000:.2f}ha）",
            "周长": f"{peri:,.0f}m",
            "坐标系": "经纬度 → 局部米" if geo else "米（本地坐标）",
        },
        "floors": [],
        "labels": [
            {"t": args.name or src.stem, "x": round(cx, 1), "y": round(cy + 4, 1), "z": 3, "s": 1.1},
            {"t": f"{area:,.0f}㎡", "x": round(cx, 1), "y": round(cy - 6, 1), "z": 3, "s": 0.8},
        ],
        "primitives": prims,
    }

    out = Path(args.out) if args.out else (out_dir() / f"{sid}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(scene, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[OK] {out}  {W:.0f}×{D:.0f}m · {len(rings)} 个地块 · 用地 {area:,.0f}㎡")
    print(f"     下一步：python kit/plan.py {out} -o out/{sid}/plan.png")
    return 0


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
    except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e:
        print(f"[FAIL] 数据格式不对：{type(e).__name__}: {e}")
        sys.exit(1)
