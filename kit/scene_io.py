# -*- coding: utf-8 -*-
"""场景套件 · 读取

把两种输入统一成：
    {site: {W, H}, scenes: [ {id, name, x, y, W, D, floors, primitives, meta} ]}

· 单场景：scene.json 直接是一个场景
· 总图：site.json = {site:{W,H}, buildings:[{file, x, y}, ...]}，相对 site.json 解析
"""
import json
from pathlib import Path

try:  # 包内
    from .normalize import to_kit, normalize_site
except ImportError:  # 直接运行脚本
    from normalize import to_kit, normalize_site


def _resolve(base, rel):
    """相对 site.json 解析；兼容带 buildings/ 前缀的旧写法；限制在项目目录内。"""
    p = Path(str(rel))
    if p.is_absolute():
        raise ValueError(f"file 必须是相对路径：{rel}")
    cand = (base / p)
    if not cand.exists():
        alt = base.parent / p
        if alt.exists():
            cand = alt
    cand = cand.resolve()
    root = base.resolve()
    if root not in cand.parents and cand != root and root.parent not in cand.parents:
        raise ValueError(f"file 越出项目目录：{rel}")
    return cand


def load(path):
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8-sig"))

    if "scenes" in data:
        return normalize_site(data)

    if "buildings" in data:
        scenes = []
        for b in data["buildings"]:
            if b.get("file"):
                f = _resolve(p.parent, b["file"])
                s = json.loads(f.read_text(encoding="utf-8-sig"))
            else:
                s = dict(b)
            s["x"] = b.get("x", s.get("x", 0.0))
            s["y"] = b.get("y", s.get("y", 0.0))
            scenes.append(s)
        site = data.get("site") or fit_site(scenes)
        return normalize_site(dict(site=site, scenes=scenes, meta=data.get("meta", {})))

    return dict(site={"W": data.get("W", 100), "H": data.get("D", 100)},
                scenes=[to_kit(data)], meta=data.get("meta", {}))


def fit_site(scenes):
    w = max((s.get("x", 0) + s.get("W", 0)) for s in scenes) if scenes else 100
    h = max((s.get("y", 0) + s.get("D", 0)) for s in scenes) if scenes else 100
    return {"W": w, "H": h}


def bounds(data):
    """所有场景的整体范围（含偏移）。"""
    xs, ys = [], []
    for s in data["scenes"]:
        x, y = s.get("x", 0), s.get("y", 0)
        xs += [x, x + s.get("W", 0)]
        ys += [y, y + s.get("D", 0)]
    return min(xs), min(ys), max(xs), max(ys)
