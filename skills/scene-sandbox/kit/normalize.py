# -*- coding: utf-8 -*-
"""tools 方言 → kit 方言

仓库里有两套数据写法：
  · kit 方言：primitives 数组（box/poly/cyl/ring）
  · tools 方言：env / roofItems / columns / corridors / ducts / escalators 等

这个模块把 tools 方言补充成 primitives，让 kit 的 plan / viewer / export_glb
也能读案例层数据。对已经是 kit 方言的场景（sports / park）原样返回。
"""
import copy


def _num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) else d


def _box(x0, x1, y0, y1, z0, z1, c, layer):
    return {
        "t": "box", "x0": round(_num(x0), 2), "x1": round(_num(x1), 2),
        "y0": round(_num(y0), 2), "y1": round(_num(y1), 2),
        "z0": round(_num(z0), 2), "z1": round(_num(z1), 2),
        "c": c, "layer": layer,
    }


def to_kit(data):
    """返回补好 primitives 的副本；已是 kit 方言则原样返回。"""
    if data.get("primitives"):
        return data

    boxes = []
    for e in data.get("env") or []:
        boxes.append(_box(e.get("x0"), e.get("x1"), e.get("y0"), e.get("y1"),
                          e.get("z0"), e.get("z1"), e.get("c", "#cfc9bb"), "detail"))
    for r in data.get("roofItems") or []:
        boxes.append(_box(r.get("x0"), r.get("x1"), r.get("y0"), r.get("y1"),
                          r.get("z0"), r.get("z1"), r.get("c", "#9fb08f"), "roof"))
    for c in data.get("corridors") or []:
        z = _num(c.get("z"))
        boxes.append(_box(c.get("x0"), c.get("x1"), c.get("y0"), c.get("y1"),
                          z, z + 0.03, c.get("c", "#efe6d2"), "site"))
    for d in data.get("ducts") or []:
        boxes.append(_box(d.get("x0"), d.get("x1"), d.get("y0"), d.get("y1"),
                          d.get("z0"), d.get("z1"), d.get("c", "#8f9aa3"), "detail"))
    for e in data.get("escalators") or []:
        boxes.append(_box(e.get("x0"), e.get("x1"), min(_num(e.get("ybot")), _num(e.get("ytop"))),
                          max(_num(e.get("ybot")), _num(e.get("ytop"))),
                          e.get("zbot"), e.get("ztop"), e.get("c", "#8fd0ef"), "detail"))

    roof_z = _num(data.get("roofZ"), 14.0)
    cols = []
    for c in data.get("columns") or []:
        cols.append({
            "t": "cyl", "x": round(_num(c.get("x")), 2), "y": round(_num(c.get("y")), 2),
            "r": round(_num(c.get("r"), 0.7), 2), "z0": 0.0, "z1": roof_z,
            "c": c.get("c", "#a8acb1"), "layer": "structure", "seg": 10,
        })

    if not boxes and not cols:
        return data

    out = copy.deepcopy(data)
    out["primitives"] = boxes + cols
    out.setdefault("meta", {})
    out["meta"].setdefault("方言", "tools → kit（自动补充）")
    return out


def normalize_site(site):
    """site.json 里的每个场景都过一遍。"""
    if "scenes" in site:
        site["scenes"] = [to_kit(s) for s in site["scenes"]]
    return site
