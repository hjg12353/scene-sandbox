# -*- coding: utf-8 -*-
"""场景套件 · GLB 导出（scene.json → .glb）

    python kit/export_glb.py examples/minimal/scene.json -o out/minimal.glb

零额外依赖：只用 numpy + 标准库，直接写 glTF 2.0 二进制（GLB）。
导出的模型可以拖进 Blender / Unreal / Unity / three.js 查看器。

坐标：场景是 Z 向上；glTF 是 Y 向上，导出时自动转 (x, z, -y)。
"""
import argparse
import json
import math
import struct
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:  # pragma: no cover
    raise SystemExit("[FAIL] 缺少 numpy：pip install numpy")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

try:  # 包内
    from .paths import out_dir
except ImportError:  # 直接运行脚本
    from paths import out_dir
try:  # 包内
    from .scene_io import load
except ImportError:  # 直接运行脚本
    from scene_io import load


# ---------------------------------------------------------------- 颜色
def hex_rgb(c):
    c = str(c or "#cccccc").lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0)


def srgb_to_linear(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


# ---------------------------------------------------------------- 几何
def box(x0, x1, y0, y1, z0, z1):
    """24 顶点 + 36 索引，带法线。"""
    v = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], dtype=np.float64)
    faces = [
        (0, 1, 2, 3, (0, 0, -1)), (7, 6, 5, 4, (0, 0, 1)),
        (0, 4, 5, 1, (0, -1, 0)), (1, 5, 6, 2, (1, 0, 0)),
        (2, 6, 7, 3, (0, 1, 0)), (3, 7, 4, 0, (-1, 0, 0)),
    ]
    pos, nor, idx = [], [], []
    for a, b, c, d, n in faces:
        base = len(pos)
        for i in (a, b, c, d):
            pos.append(v[i]); nor.append(n)
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return (np.array(pos, np.float64), np.array(nor, np.float64),
            np.array(idx, np.uint32))


def cylinder(x, y, r, z0, z1, seg=18):
    seg = max(6, int(seg))
    pos, nor, idx = [], [], []
    for i in range(seg):
        a0 = 2 * math.pi * i / seg
        a1 = 2 * math.pi * (i + 1) / seg
        n0 = (math.cos(a0), math.sin(a0), 0.0)
        n1 = (math.cos(a1), math.sin(a1), 0.0)
        base = len(pos)
        p0 = (x + r * n0[0], y + r * n0[1], z0)
        p1 = (x + r * n1[0], y + r * n1[1], z0)
        p2 = (x + r * n1[0], y + r * n1[1], z1)
        p3 = (x + r * n0[0], y + r * n0[1], z1)
        pos += [p0, p1, p2, p3]; nor += [n0, n1, n1, n0]
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    # 顶 / 底
    for z, nz in ((z1, 1.0), (z0, -1.0)):
        base = len(pos)
        pos.append((x, y, z)); nor.append((0.0, 0.0, nz))
        for i in range(seg):
            a = 2 * math.pi * i / seg
            pos.append((x + r * math.cos(a), y + r * math.sin(a), z))
            nor.append((0.0, 0.0, nz))
        for i in range(seg):
            i2 = (i + 1) % seg
            if nz > 0:
                idx += [base, base + 1 + i, base + 1 + i2]
            else:
                idx += [base, base + 1 + i2, base + 1 + i]
    return (np.array(pos, np.float64), np.array(nor, np.float64),
            np.array(idx, np.uint32))


def ring_geo(x, y, r0, r1, z, sx=1.0, sy=1.0, seg=48):
    pos, nor, idx = [], [], []
    for i in range(seg):
        a0 = 2 * math.pi * i / seg
        a1 = 2 * math.pi * (i + 1) / seg
        base = len(pos)
        pos += [(x + r0 * math.cos(a0) * sx, y + r0 * math.sin(a0) * sy, z),
                (x + r1 * math.cos(a0) * sx, y + r1 * math.sin(a0) * sy, z),
                (x + r1 * math.cos(a1) * sx, y + r1 * math.sin(a1) * sy, z),
                (x + r0 * math.cos(a1) * sx, y + r0 * math.sin(a1) * sy, z)]
        nor += [(0, 0, 1)] * 4
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return (np.array(pos, np.float64), np.array(nor, np.float64),
            np.array(idx, np.uint32))


def _signed_area(pts):
    s = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        s += x0 * y1 - x1 * y0
    return s / 2.0


def _dedupe(pts, eps=1e-9):
    """去掉相邻重复点（rr() 的圆弧端点会重复）。"""
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def _cross(o, u, v):
    return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])


def _point_in_tri(p, a, b, c):
    """严格在三角形内部才算（边界点不算，否则耳切会全部被拒）。"""
    return (_cross(a, b, p) > 1e-12 and _cross(b, c, p) > 1e-12 and _cross(c, a, p) > 1e-12)


def _on_seg(p, a, b, eps=1e-9):
    if abs(_cross(a, b, p)) > 1e-7:
        return False
    return (min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps and
            min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps)


def _seg_hit(a, b, c, d):
    """线段 ab 与 cd 是否相交（含端点接触）。"""
    def sgn(v):
        return 1 if v > 1e-12 else (-1 if v < -1e-12 else 0)
    d1 = sgn(_cross(c, d, a)); d2 = sgn(_cross(c, d, b))
    d3 = sgn(_cross(a, b, c)); d4 = sgn(_cross(a, b, d))
    if d1 * d2 < 0 and d3 * d4 < 0:
        return True
    for p_, u_, v_ in ((a, c, d), (b, c, d), (c, a, b), (d, a, b)):
        if sgn(_cross(u_, v_, p_)) == 0 and _on_seg(p_, u_, v_):
            return True
    return False


def _visible(poly, a, b):
    """a、b 都在 poly 的顶点上；检查线段 ab 是否穿过 poly 的某条边。"""
    for i in range(len(poly)):
        c = poly[i]
        d = poly[(i + 1) % len(poly)]
        if c is a or d is a or c is b or d is b:
            continue
        if _on_seg(a, c, d) or _on_seg(b, c, d):
            continue
        if _seg_hit(a, b, c, d):
            return False
    return True


def _bridge_holes(outer, holes):
    """把洞用“桥”连到外环上，合成一条可耳切的多边形。"""
    poly = _dedupe([(float(x), float(y)) for x, y in outer])
    if _signed_area(poly) < 0:
        poly.reverse()
    for hole in holes or []:
        h = _dedupe([(float(x), float(y)) for x, y in hole])
        if len(h) < 3:
            continue
        if _signed_area(h) > 0:
            h.reverse()
        hi = max(range(len(h)), key=lambda i: h[i][0])
        hv = h[hi]
        # 候选外环顶点：按距离排序，找第一个可见的
        cand = sorted(range(len(poly)), key=lambda i: (poly[i][0] - hv[0]) ** 2 + (poly[i][1] - hv[1]) ** 2)
        idx = None
        for i in cand:
            if _visible(poly, hv, poly[i]):
                idx = i
                break
        if idx is None:
            idx = cand[0]
        ov = poly[idx]
        rot = h[hi:] + h[:hi + 1]
        poly = poly[:idx + 1] + rot + [hv, ov] + poly[idx + 1:]
    return poly


def ear_clip(pts, holes=None):
    """耳切法三角化；支持洞。返回三角形索引列表。"""
    if holes:
        pts = _bridge_holes(pts, holes)
    pts = _dedupe(pts)
    n = len(pts)
    if n < 3:
        return []
    idx = list(range(n))
    if _signed_area(pts) < 0:
        idx.reverse()
    tris = []
    guard = 0
    while len(idx) > 3 and guard < n * n:
        guard += 1
        ear = False
        for i in range(len(idx)):
            a = idx[i - 1]
            b = idx[i]
            c = idx[(i + 1) % len(idx)]
            if _cross(pts[a], pts[b], pts[c]) <= 1e-12:
                continue
            bad = False
            for j in idx:
                if j in (a, b, c):
                    continue
                if _point_in_tri(pts[j], pts[a], pts[b], pts[c]):
                    bad = True
                    break
            if bad:
                continue
            tris.append((a, b, c))
            idx.pop(i)
            ear = True
            break
        if not ear:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def _trapezoid_tris(outer, holes):
    """水平梯形分解：按顶点 y 切条带，even-odd 配对求内部区间。

    对凹多边形、带洞多边形（跑道环、内场）都成立；面积精确。
    返回 (顶点列表[(x,y)], 三角形索引列表)。
    """
    rings = [[(float(x), float(y)) for x, y in outer]]
    for h in holes or []:
        h = [(float(x), float(y)) for x, y in h]
        if len(h) >= 3:
            rings.append(h)
    ys = sorted({round(p[1], 6) for r in rings for p in r})
    verts, tris = [], []

    def vid(pt):
        verts.append(pt)
        return len(verts) - 1

    for i in range(len(ys) - 1):
        y0, y1 = ys[i], ys[i + 1]
        if y1 - y0 < 1e-9:
            continue
        ym = (y0 + y1) / 2.0
        xs = []
        for r in rings:
            n = len(r)
            for j in range(n):
                a, b = r[j], r[(j + 1) % n]
                if (a[1] <= ym < b[1]) or (b[1] <= ym < a[1]):
                    t = (ym - a[1]) / (b[1] - a[1])
                    xs.append((a[0] + (b[0] - a[0]) * t, a, b))
        xs.sort(key=lambda t: t[0])
        for k in range(0, len(xs) - 1, 2):
            (_, al, bl), (_, ar, br) = xs[k], xs[k + 1]

            def xe(a, b, y):
                if abs(b[1] - a[1]) < 1e-12:
                    return a[0]
                return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])

            p0 = (xe(al, bl, y0), y0)
            p1 = (xe(ar, br, y0), y0)
            p2 = (xe(ar, br, y1), y1)
            p3 = (xe(al, bl, y1), y1)
            if abs(p1[0] - p0[0]) < 1e-9 and abs(p2[0] - p3[0]) < 1e-9:
                continue
            i0, i1, i2, i3 = vid(p0), vid(p1), vid(p2), vid(p3)
            tris.append((i0, i1, i2))
            tris.append((i0, i2, i3))
    return verts, tris


def poly_geo(outer, z, th=0.0, holes=None):
    # 去重
    o = _dedupe([(float(p[0]), float(p[1])) for p in outer])
    hs = []
    for h in holes or []:
        hh = _dedupe([(float(p[0]), float(p[1])) for p in h])
        if len(hh) >= 3:
            hs.append(hh)
    if len(o) < 3:
        return None
    verts, tris = _trapezoid_tris(o, hs)
    if not tris:
        return None
    z0, z1 = (z, z + th) if th else (z, z)
    pos, nor, idx = [], [], []
    for x, y in verts:
        pos.append((x, y, z1)); nor.append((0, 0, 1))
    for a, b, c in tris:
        idx += [a, b, c]
    if th:
        base = len(pos)
        for x, y in verts:
            pos.append((x, y, z0)); nor.append((0, 0, -1))
        for a, b, c in tris:
            idx += [base + c, base + b, base + a]
        # 侧墙：外环 + 每个洞（洞的法线反向）
        for ring, flip in [(o, False)] + [(h, True) for h in hs]:
            for i in range(len(ring)):
                j = (i + 1) % len(ring)
                p0, p1 = ring[i], ring[j]
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dx, dy)
                if L < 1e-9:
                    continue
                n = (dy / L, -dx / L, 0.0)
                if flip:
                    n = (-n[0], -n[1], 0.0)
                    a0, a1 = p1, p0
                else:
                    a0, a1 = p0, p1
                base2 = len(pos)
                pos += [(a0[0], a0[1], z0), (a1[0], a1[1], z0),
                        (a1[0], a1[1], z1), (a0[0], a0[1], z1)]
                nor += [n, n, n, n]
                idx += [base2, base2 + 1, base2 + 2, base2, base2 + 2, base2 + 3]
    return (np.array(pos, np.float64), np.array(nor, np.float64),
            np.array(idx, np.uint32))


# ---------------------------------------------------------------- 材质/合并
def scene_materials(scene):
    """(layer, 颜色, 透明度) → 材质键。"""
    keys = set()
    for f in scene.get("floors", []):
        for z in f.get("zones") or []:
            c = z[2] if isinstance(z, (list, tuple)) else z.get("c", "#cccccc")
            keys.add(c)
        for u in f.get("units") or []:
            keys.add(u.get("c", "#d8b06a"))
        for c in f.get("cores") or []:
            keys.add(c[2] if isinstance(c, (list, tuple)) else "#4b5a63")
    for p in scene.get("primitives") or []:
        keys.add(p.get("c", "#cccccc"))
    return sorted(keys)


def build_scene_arrays(scene, group_by_layer):
    """把场景几何合并成 {key: (pos, nor, idx)}。"""
    buckets = {}

    def add(key, geo):
        if geo is None:
            return
        p, n, i = geo
        if len(p) == 0:
            return
        if key not in buckets:
            buckets[key] = {"p": [], "n": [], "i": [], "off": 0}
        b = buckets[key]
        b["p"].append(p)
        b["n"].append(n)
        b["i"].append(i.astype(np.uint32) + b["off"])
        b["off"] += len(p)

    for f in scene.get("floors", []):
        fz = float(f.get("z") or 0)
        for z in f.get("zones") or []:
            if isinstance(z, (list, tuple)):
                name, r, c = z
            else:
                name, r, c = z.get("name"), (z["x0"], z["x1"], z["y0"], z["y1"]), z.get("c")
            key = ("zones", c)
            add(key, box(r[0], r[1], r[2], r[3], fz + 0.01, fz + 0.06))
        for u in f.get("units") or []:
            key = ("units", u.get("c", "#d8b06a"))
            add(key, box(u["x0"], u["x1"], u["y0"], u["y1"], fz + 0.08, fz + 0.12))
        for c in f.get("cores") or []:
            r = c[1] if isinstance(c, (list, tuple)) else (c["x0"], c["x1"], c["y0"], c["y1"])
            ccol = c[2] if isinstance(c, (list, tuple)) else "#4b5a63"
            add(("cores", ccol), box(r[0], r[1], r[2], r[3], fz, fz + 4.0))

    for p in scene.get("primitives") or []:
        t = p.get("t")
        c = p.get("c", "#cccccc")
        layer = p.get("layer", "detail")
        key = (layer if group_by_layer else "all", c)
        try:
            if t == "box":
                if (p["x1"] - p["x0"] < 1e-4 or p["y1"] - p["y0"] < 1e-4
                        or p["z1"] - p["z0"] < 1e-4):
                    continue
                add(key, box(p["x0"], p["x1"], p["y0"], p["y1"], p["z0"], p["z1"]))
            elif t == "cyl":
                add(key, cylinder(p["x"], p["y"], p["r"], p["z0"], p["z1"], p.get("seg", 18)))
            elif t == "ring":
                add(key, ring_geo(p["x"], p["y"], p["r0"], p["r1"], p["z0"],
                                  p.get("sx", 1.0), p.get("sy", 1.0)))
            elif t == "poly":
                add(key, poly_geo(p["outer"], p.get("z", 0.0), p.get("th", 0.0) or 0.0, p.get("holes")))
        except (KeyError, TypeError, ValueError):
            continue

    out = {}
    for k, b in buckets.items():
        out[k] = (np.concatenate(b["p"], axis=0),
                  np.concatenate(b["n"], axis=0),
                  np.concatenate(b["i"], axis=0))
    return out


def to_gltf_coords(pos):
    """Z-up → Y-up（x, z, -y）。"""
    out = np.empty_like(pos)
    out[:, 0] = pos[:, 0]
    out[:, 1] = pos[:, 2]
    out[:, 2] = -pos[:, 1]
    return out


# ---------------------------------------------------------------- GLB 写入
def write_glb(gltf, bin_bytes, path):
    js = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    bn = bin_bytes + b"\x00" * ((4 - len(bin_bytes) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(bn)
    with open(path, "wb") as f:
        f.write(b"glTF")
        f.write(struct.pack("<II", 2, total))
        f.write(struct.pack("<I", len(js)))
        f.write(b"JSON")
        f.write(js)
        f.write(struct.pack("<I", len(bn)))
        f.write(b"BIN\x00")
        f.write(bn)


def export(data, out_path, group_by_layer=True, name=None):
    """一个 glTF mesh，多个 primitive（每个 图层+颜色 一个），各自独立材质。"""
    scenes = data.get("scenes") or []
    buckets = []
    for s in scenes:
        arrs = build_scene_arrays(s, group_by_layer)
        ox = float(s.get("x", 0) or 0)
        oy = float(s.get("y", 0) or 0)
        for key, (p, n, i) in arrs.items():
            p = p.copy()
            p[:, 0] += ox
            p[:, 1] += oy
            buckets.append((key, p, n, i))

    if not buckets:
        raise SystemExit("[FAIL] 场景里没有可导出的几何")

    # ---- 材质（跨场景去重）
    colors = []
    for key, _p, _n, _i in buckets:
        c = key[1]
        if c not in colors:
            colors.append(c)
    gltf_mats, mat_index = [], {}
    for c in colors:
        r, g, b = (srgb_to_linear(v) for v in hex_rgb(c))
        mat_index[c] = len(gltf_mats)
        gltf_mats.append({
            "name": c,
            "pbrMetallicRoughness": {
                "baseColorFactor": [round(r, 4), round(g, 4), round(b, 4), 1.0],
                "metallicFactor": 0.0,
                "roughnessFactor": 0.9,
            },
        })

    buf = bytearray()
    views = []
    accessors = []

    def add_view(arr):
        off = len(buf)
        b = arr.tobytes()
        buf.extend(b)
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b)})
        return len(views) - 1

    prims = []
    total_v = total_t = 0
    for key, p, n, i in buckets:
        pos = to_gltf_coords(p).astype(np.float32)
        nor = to_gltf_coords(n).astype(np.float32)
        idx = i.astype(np.uint32)
        pv = add_view(pos)
        nv = add_view(nor)
        iv = add_view(idx)
        accessors.append({
            "bufferView": pv, "componentType": 5126, "count": len(pos), "type": "VEC3",
            "min": [float(pos[:, k].min()) for k in range(3)],
            "max": [float(pos[:, k].max()) for k in range(3)],
        })
        accessors.append({"bufferView": nv, "componentType": 5126, "count": len(nor), "type": "VEC3"})
        accessors.append({"bufferView": iv, "componentType": 5125, "count": len(idx), "type": "SCALAR"})
        prims.append({
            "attributes": {"POSITION": len(accessors) - 3, "NORMAL": len(accessors) - 2},
            "indices": len(accessors) - 1,
            "material": mat_index[key[1]],
        })
        total_v += len(pos)
        total_t += len(idx) // 3

    mesh_name = name or (scenes[0].get("name") if len(scenes) == 1 else "site")
    mesh = {"primitives": prims, "name": mesh_name}

    gltf = {
        "asset": {"version": "2.0", "generator": "kit · export_glb"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": mesh_name}],
        "meshes": [mesh],
        "materials": gltf_mats or [{"name": "default"}],
        "buffers": [{"byteLength": len(buf)}],
        "bufferViews": views,
        "accessors": accessors,
    }

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_glb(gltf, bytes(buf), out)
    return {
        "path": out,
        "vertices": total_v,
        "triangles": total_t,
        "materials": len(gltf_mats),
        "primitives": len(prims),
        "bytes": out.stat().st_size,
    }


def main():
    ap = argparse.ArgumentParser(description="scene.json → GLB")
    ap.add_argument("scene", help="scene.json / site.json")
    ap.add_argument("-o", "--out", default=None, help="输出 .glb（默认 out/<id>.glb）")
    args = ap.parse_args()

    data = load(args.scene)
    sid = data["scenes"][0].get("id", "scene") if len(data["scenes"]) == 1 else "site"
    out = Path(args.out) if args.out else (out_dir() / f"{sid}.glb")
    info = export(data, out)
    print(f"[OK] {info['path']}  {info['bytes'] / 1024:.0f} KB · "
          f"{info['vertices']:,} 顶点 · {info['triangles']:,} 三角面 · {info['materials']} 材质")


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
