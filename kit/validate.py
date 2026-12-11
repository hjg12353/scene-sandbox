# -*- coding: utf-8 -*-
"""场景套件 · 校验（scene.json / site.json）

    python kit/validate.py examples/minimal/scene.json
    python kit/validate.py site.json --strict

检查结构、数值、引用，给出带路径的错误（如 primitives[12].x1），
有问题返回码 1，可直接接进 CI。默认把未知 layer 当警告，--strict 视为错误。
"""
import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:  # 包内
    from .scene_io import _resolve
except ImportError:  # 直接运行脚本
    from scene_io import _resolve

KNOWN_LAYERS = {"site", "massing", "roof", "detail", "label"}
KNOWN_TYPES = {"box", "poly", "cyl", "ring"}


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self._layers = set()

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")

    def layer(self, where, layer):
        """未知图层每个只报一次，避免上千条重复。"""
        if layer in self._layers:
            return
        self._layers.add(layer)
        self.warn(where, f"未知图层 {layer!r}（按原样作为分组使用）")

    def show(self):
        for w in self.warnings:
            print(f"  [warn] {w}")
        for e in self.errors:
            print(f"  [err ] {e}")


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def hex_color(c):
    return isinstance(c, str) and c.startswith("#") and len(c) in (4, 7, 9)


def check_rect(rep, where, r):
    if not (isinstance(r, (list, tuple)) and len(r) == 4 and all(num(x) for x in r)):
        rep.err(where, "矩形应为 [x0,x1,y0,y1] 四个数字")
        return None
    x0, x1, y0, y1 = r
    if x1 <= x0 or y1 <= y0:
        rep.err(where, f"矩形退化：x1<=x0 或 y1<=y0（{r}）")
        return None
    return r


def check_zone(rep, where, z):
    if isinstance(z, (list, tuple)):
        if len(z) != 3:
            rep.err(where, "zone 应为 [名称, [x0,x1,y0,y1], 颜色]")
            return
        name, r, c = z
    elif isinstance(z, dict):
        name = z.get("name")
        c = z.get("c")
        r = [z.get("x0"), z.get("x1"), z.get("y0"), z.get("y1")]
    else:
        rep.err(where, "zone 类型应为数组或对象")
        return
    if not isinstance(name, str) or not name:
        rep.err(where + ".name", "缺少名称")
    check_rect(rep, where + ".rect", r)
    if not hex_color(c):
        rep.err(where + ".c", f"颜色应为 #RRGGBB（当前 {c!r}）")


def check_prim(rep, where, p, strict):
    if not isinstance(p, dict):
        rep.err(where, "构件应为对象")
        return
    t = p.get("t")
    if t not in KNOWN_TYPES:
        rep.err(where + ".t", f"未知类型 {t!r}（支持 {sorted(KNOWN_TYPES)}）")
        return
    layer = p.get("layer", "detail")
    if layer not in KNOWN_LAYERS:
        if strict:
            rep.err(where + ".layer", f"未知图层 {layer!r}")
        else:
            rep.layer(where, layer)
    if not hex_color(p.get("c")):
        rep.err(where + ".c", f"颜色应为 #RRGGBB（当前 {p.get('c')!r}）")

    if t == "box":
        for k in ("x0", "x1", "y0", "y1", "z0", "z1"):
            if not num(p.get(k)):
                rep.err(where + "." + k, "缺少或不是数字")
                return
        if p["x1"] <= p["x0"] or p["y1"] <= p["y0"]:
            rep.err(where, "box 平面尺寸退化")
        elif p["z1"] - p["z0"] < 1e-4:
            rep.warn(where, "box 零厚度（z1==z0），不会渲染")
    elif t == "cyl":
        for k in ("x", "y", "r", "z0", "z1"):
            if not num(p.get(k)):
                rep.err(where + "." + k, "缺少或不是数字")
                return
        if p["r"] <= 0:
            rep.err(where + ".r", "半径应 > 0")
        if p["z1"] <= p["z0"]:
            rep.err(where, "z1 应大于 z0")
    elif t == "ring":
        for k in ("x", "y", "r0", "r1", "z0"):
            if not num(p.get(k)):
                rep.err(where + "." + k, "缺少或不是数字")
                return
        if p["z1"] if p.get("z1") is not None else None:
            if num(p.get("z1")) and p["z1"] > p["z0"]:
                rep.warn(where, "ring 只使用 z0 平铺，z1 会被忽略")
        if p["r1"] <= p["r0"]:
            rep.err(where, "r1 应大于 r0")
    elif t == "poly":
        o = p.get("outer")
        if not (isinstance(o, list) and len(o) >= 3):
            rep.err(where + ".outer", "外轮廓至少 3 个点")
            return
        for i, pt in enumerate(o):
            if not (isinstance(pt, (list, tuple)) and len(pt) == 2 and all(num(x) for x in pt)):
                rep.err(f"{where}.outer[{i}]", "点应为 [x,y]")
                return
        if not num(p.get("z")):
            rep.err(where + ".z", "缺少或不是数字")


def _box_fields(rep, where, o, keys):
    for k in keys:
        if not num(o.get(k)):
            rep.err(where + "." + k, "缺少或不是数字")
            return False
    return True


def check_tools(rep, d, where):
    """tools 方言：env / roofItems / columns / corridors / ducts / escalators / site 等。"""
    n = 0
    for key in ("env", "roofItems"):
        for i, o in enumerate(d.get(key) or []):
            n += 1
            w = f"{where}.{key}[{i}]"
            if not isinstance(o, dict):
                rep.err(w, "应为对象")
                continue
            if _box_fields(rep, w, o, ("x0", "x1", "y0", "y1", "z0", "z1")):
                if o["x1"] <= o["x0"] or o["y1"] <= o["y0"] or o["z1"] <= o["z0"]:
                    rep.err(w, "尺寸退化")
            if o.get("c") and not hex_color(o.get("c")):
                rep.err(w + ".c", "颜色应为 #RRGGBB")
    for key in ("corridors", "ducts"):
        for i, o in enumerate(d.get(key) or []):
            n += 1
            w = f"{where}.{key}[{i}]"
            if not isinstance(o, dict):
                rep.err(w, "应为对象")
                continue
            zk = "z" if key == "corridors" else None
            if zk:
                if not num(o.get(zk)):
                    rep.err(w + ".z", "缺少或不是数字")
            else:
                _box_fields(rep, w, o, ("z0", "z1"))
            check_rect(rep, w, [o.get("x0"), o.get("x1"), o.get("y0"), o.get("y1")])
    for i, o in enumerate(d.get("columns") or []):
        n += 1
        w = f"{where}.columns[{i}]"
        if not isinstance(o, dict) or not num(o.get("x")) or not num(o.get("y")):
            rep.err(w, "应为 {x,y}")
    for i, o in enumerate(d.get("escalators") or []):
        n += 1
        w = f"{where}.escalators[{i}]"
        if not isinstance(o, dict):
            rep.err(w, "应为对象")
            continue
        _box_fields(rep, w, o, ("x0", "x1", "ybot", "ytop", "zbot", "ztop"))
    site = d.get("site")
    if isinstance(site, dict):
        for k in ("W", "D"):
            if site.get(k) is not None and not num(site.get(k)):
                rep.err("site." + k, "应为数字")
    return n


def check_floor(rep, where, f, strict, keys):
    if not isinstance(f, dict):
        rep.err(where, "楼层应为对象")
        return None
    k = f.get("key")
    if not isinstance(k, str) or not k:
        rep.err(where + ".key", "缺少楼层名")
    elif k in keys:
        rep.err(where + ".key", f"楼层名重复：{k}")
    else:
        keys.add(k)
    if f.get("z") is not None and not num(f.get("z")):
        rep.err(where + ".z", "应为数字")
    for i, z in enumerate(f.get("zones") or []):
        check_zone(rep, f"{where}.zones[{i}]", z)
    for i, u in enumerate(f.get("units") or []):
        if not isinstance(u, dict):
            rep.err(f"{where}.units[{i}]", "应为 {x0,x1,y0,y1,c}")
            continue
        check_rect(rep, f"{where}.units[{i}]", [u.get("x0"), u.get("x1"), u.get("y0"), u.get("y1")])
        if u.get("c") and not hex_color(u.get("c")):
            rep.err(f"{where}.units[{i}].c", "颜色应为 #RRGGBB")
    for i, c in enumerate(f.get("cores") or []):
        if isinstance(c, (list, tuple)) and len(c) == 3:
            check_rect(rep, f"{where}.cores[{i}].rect", c[1])
        elif isinstance(c, dict):
            check_rect(rep, f"{where}.cores[{i}]", [c.get("x0"), c.get("x1"), c.get("y0"), c.get("y1")])
        else:
            rep.err(f"{where}.cores[{i}]", "应为 [名称, 矩形, 颜色]")
    for key in ("pax", "goods"):
        for i, line in enumerate(f.get(key) or []):
            if not (isinstance(line, list) and len(line) >= 2 and
                    all(isinstance(pt, (list, tuple)) and len(pt) == 2 and
                        all(num(v) for v in pt) for pt in line)):
                rep.err(f"{where}.{key}[{i}]", "应为 [[x,y], ...] 折线")
    for i, fac in enumerate(f.get("facades") or []):
        if not isinstance(fac, dict):
            rep.err(f"{where}.facades[{i}]", "应为对象")
    for i, lb in enumerate(f.get("labels") or []):
        if not isinstance(lb, dict) or not isinstance(lb.get("t"), str):
            rep.err(f"{where}.labels[{i}]", "应为 {t,x,y,z,s}")
            continue
        for kk in ("x", "y"):
            if not num(lb.get(kk)):
                rep.err(f"{where}.labels[{i}].{kk}", "应为数字")
    return k


def check_scene(rep, s, strict):
    where = s.get("id") or s.get("name") or "scene"
    for k in ("id", "name"):
        if not isinstance(s.get(k), str) or not s.get(k):
            rep.err(where + "." + k, "缺少且必须为字符串")
    for k in ("W", "D"):
        if not num(s.get(k)) or s.get(k) <= 0:
            rep.err(where + "." + k, "应为正数")
    keys = set()
    floors = s.get("floors") or []
    if floors and not isinstance(floors, list):
        rep.err(where + ".floors", "应为数组")
    for i, f in enumerate(floors):
        check_floor(rep, f"{where}.floors[{i}]", f, strict, keys)
    prims = s.get("primitives") or []
    if prims and not isinstance(prims, list):
        rep.err(where + ".primitives", "应为数组")
    for i, p in enumerate(prims):
        check_prim(rep, f"{where}.primitives[{i}]", p, strict)
    tools_n = check_tools(rep, s, where)
    units = sum(len(f.get("units") or []) for f in floors)
    return {"where": where, "prims": len(prims) + tools_n + units,
            "floors": len(floors), "keys": sorted(keys)}


def main():
    ap = argparse.ArgumentParser(description="校验 scene.json / site.json")
    ap.add_argument("scene")
    ap.add_argument("--strict", action="store_true", help="未知 layer 也算错误")
    ap.add_argument("--quiet", action="store_true", help="只输出结论")
    args = ap.parse_args()

    path = Path(args.scene)
    if not path.exists():
        print(f"[FAIL] 文件不存在：{path}")
        return 1
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        print(f"[FAIL] JSON 解析失败：第 {e.lineno} 行第 {e.colno} 列 — {e.msg}")
        return 1

    rep = Report()
    infos = []

    if "buildings" in data and "scenes" not in data:
        site = data.get("site") or {}
        if site:
            for k in ("W", "H"):
                if not num(site.get(k)) or site.get(k) <= 0:
                    rep.err("site." + k, "应为正数")
        for i, b in enumerate(data["buildings"]):
            f = b.get("file")
            if not f:
                rep.err(f"buildings[{i}].file", "缺少 file")
                continue
            try:
                fp = _resolve(path.parent, f)
            except ValueError as e:
                rep.err(f"buildings[{i}].file", str(e))
                continue
            if not fp.exists():
                rep.err(f"buildings[{i}].file", f"找不到 {fp}")
                continue
            try:
                s = json.loads(fp.read_text(encoding="utf-8-sig"))
            except json.JSONDecodeError as e:
                rep.err(f"buildings[{i}].file", f"JSON 解析失败：{e.msg}")
                continue
            infos.append(check_scene(rep, s, args.strict))
    else:
        infos.append(check_scene(rep, data, args.strict))

    ok = not rep.errors
    if not args.quiet:
        rep.show()
    total_p = sum(i["prims"] for i in infos)
    total_f = sum(i["floors"] for i in infos)
    print(f"[{'OK' if ok else 'FAIL'}] {path.name} · "
          f"{len(infos)} 个场景 · {total_f} 层 · {total_p} 构件 · "
          f"{len(rep.warnings)} 警告 · {len(rep.errors)} 错误")
    if not ok:
        for e in rep.errors:
            print(f"   - {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (FileNotFoundError, IsADirectoryError) as e:
        print(f"[FAIL] 文件不存在：{getattr(e, 'filename', None) or e}")
        sys.exit(1)
    except (json.JSONDecodeError, RecursionError) as e:
        print(f"[FAIL] JSON 解析失败：{e}")
        sys.exit(1)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, SystemError) as e:
        print(f"[FAIL] 数据格式不对：{type(e).__name__}: {e}")
        sys.exit(1)
