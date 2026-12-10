# -*- coding: utf-8 -*-
"""最小示例：用 kit.Mod 拼一个场景，输出 scene.json

    python examples/minimal/make_scene.py
    python kit/plan.py   examples/minimal/scene.json -o out/minimal_plan.png
    python kit/viewer.py examples/minimal/scene.json -o out/minimal.html

这个示例故意做得很小：一块场地、一栋 40×30 的小楼、一个广场、一个水池、几棵树。
换成学校、医院、展馆、厂区，只是换掉这里的几行坐标和构件。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "kit"))

from kit import Mod, blob, rr  # noqa: E402

m = Mod()

# ---- 场地
m.poly(rr(0, 160, 0, 110, 6), 0.02, "#e8ecdf", "site")
m.poly(blob(110, 70, 38, 26, seed=2.0), 0.05, "#a9cf8d", "site")       # 草坪
m.box(78, 142, 14, 54, 0.05, 0.06, "#e8e2d5", "site")                  # 广场铺装
# ---- 水池
m.poly(blob(30, 86, 13, 9, seed=1.2), 0.07, "#8cc5de", "site")
m.poly(blob(30, 86, 10, 6.5, seed=1.2), 0.08, "#a6d4e7", "site")
# ---- 建筑 40×30（体量 + 屋面 + 入口雨棚）
m.box(18, 58, 44, 74, 0.02, 6.0, "#e9e6de", "massing")
m.box(18, 58, 44, 74, 6.0, 6.35, "#e2ded2", "roof")
m.box(18, 58, 44, 46, 6.35, 6.45, "#d9a441", "roof")
m.box(34, 42, 38, 44, 3.2, 3.6, "#cfc9bb", "roof")
# ---- 亭子
m.box(100, 106, 86, 92, 0.02, 0.3, "#e6dfcf", "detail")
m.cyl(103, 89, 3.4, 2.9, 3.3, "#a9623c", "detail", seg=6)
# ---- 路径
m.path([(38, 44), (38, 20), (78, 20)], 3.0, "#e9dcc4", "site", z=0.06)
m.path([(58, 60), (90, 70), (120, 60)], 2.4, "#e9dcc4", "site", z=0.06)
# ---- 树
for (x, y) in [(14, 20), (24, 16), (100, 30), (130, 30), (146, 60),
               (70, 96), (120, 96), (140, 86)]:
    m.tree(x, y, 3.0, 5.0)

scene = {
    "id": "minimal",
    "name": "最小示例 · 社区中心",
    "W": 160, "D": 110,
    "slab": False,
    "meta": {"占地": "160×110m", "绿化率": "58%", "说明": "示例场景，可替换成任何内容"},
    "floors": [{
        "key": "1F", "z": 0, "slab": False,
        "zones": [["草坪", [76, 144, 44, 96], "#a9cf8d"]],
        "units": [],
        "cores": [["入口", [34, 42, 40, 44], "#4b5a63"]],
        "labels": [
            {"t": "社区中心", "x": 38, "y": 59, "z": 8, "s": 1.0},
            {"t": "广场", "x": 110, "y": 34, "z": 2, "s": 0.8},
            {"t": "水池", "x": 30, "y": 86, "z": 2, "s": 0.7},
            {"t": "亭", "x": 103, "y": 89, "z": 4.6, "s": 0.7},
            {"t": "草坪", "x": 118, "y": 82, "z": 2, "s": 0.8},
        ],
    }],
    "primitives": m.prims,
}

out = HERE / "scene.json"
out.write_text(json.dumps(scene, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[OK] {out}  {out.stat().st_size // 1024} KB · {len(m.prims)} 构件")
