# -*- coding: utf-8 -*-
"""多层示例：一栋 3 层小办公楼 + 场地

    python examples/multifloor/make_scene.py
    python kit/plan.py   examples/multifloor/scene.json   -o out/multifloor_plan.png
    python kit/viewer.py examples/multifloor/scene.json   -o out/multifloor.html
    python kit/export_glb.py examples/multifloor/scene.json -o out/multifloor.glb

3 层时蓝图默认出“分层平面图”：每层一格，带该层面积。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "kit"))

from kit import Mod, rr  # noqa: E402

m = Mod()

# ---- 场地
m.poly(rr(0, 120, 0, 80, 5), 0.02, "#e8ecdf", "site")
m.path([(6, 6), (40, 6), (40, 26)], 3.0, "#e9dcc4", "site", z=0.06)
m.box(56, 112, 6, 30, 0.05, 0.06, "#e8e2d5", "site")          # 停车 / 广场
for (x, y) in [(100, 50), (108, 56), (96, 60), (12, 50), (18, 58)]:
    m.tree(x, y, 2.6, 4.5)

# ---- 建筑外壳：四面薄墙（平面图上就是轮廓线，不挡楼层）
WALL = "#e6e3da"
m.box(20, 60.4, 30, 30.4, 0, 12, WALL, "massing")
m.box(20, 60.4, 53.6, 54, 0, 12, WALL, "massing")
m.box(20, 20.4, 30, 54, 0, 12, WALL, "massing")
m.box(60, 60.4, 30, 54, 0, 12, WALL, "massing")
# 入口雨棚
m.box(36, 44, 26, 30.4, 3.4, 3.8, "#cfc9bb", "roof")

C_CORE = "#4b5a63"

scene = {
    "id": "multifloor",
    "name": "多层示例 · 小办公楼",
    "W": 120, "D": 80,
    "slab": False,
    "meta": {"建筑": "40×24m，3 层", "总建筑面积": f"{40 * 24 * 3:,}㎡"},
    "labels": [
        {"t": "小办公楼", "x": 40, "y": 42, "z": 14, "s": 1.0},
        {"t": "停车场", "x": 84, "y": 18, "z": 2, "s": 0.8},
    ],
    "floors": [
        {
            "key": "1F", "z": 0,
            "zones": [
                ["大堂", [20, 34, 30, 54], "#e8e2d5"],
                ["咖啡", [34, 46, 30, 42], "#e5d3c0"],
                ["零售", [46, 60, 30, 42], "#e0d7c4"],
                ["后勤", [34, 60, 42, 54], "#dfe3e0"],
            ],
            "units": [],
            "cores": [["电梯厅", [30, 34, 44, 50], C_CORE]],
            "labels": [{"t": "大堂", "x": 27, "y": 42, "z": 1, "s": 0.8}],
        },
        {
            "key": "2F", "z": 4,
            "zones": [
                ["开放办公", [20, 46, 30, 54], "#e3e7ea"],
                ["会议室", [46, 60, 30, 42], "#dfe6ea"],
                ["茶水间", [46, 60, 42, 54], "#e9e3d6"],
            ],
            "units": [],
            "cores": [["电梯厅", [30, 34, 44, 50], C_CORE]],
            "labels": [{"t": "办公", "x": 33, "y": 42, "z": 1, "s": 0.8}],
        },
        {
            "key": "3F", "z": 8,
            "zones": [
                ["屋顶露台", [20, 44, 30, 54], "#d9e3cf"],
                ["设备间", [44, 60, 30, 42], "#d8dcd8"],
                ["楼梯出屋面", [44, 52, 42, 54], "#cfd5d2"],
            ],
            "units": [],
            "cores": [["电梯厅", [30, 34, 44, 50], C_CORE]],
            "labels": [{"t": "露台", "x": 32, "y": 42, "z": 1, "s": 0.8}],
        },
    ],
    "primitives": m.prims,
}

out = HERE / "scene.json"
out.write_text(json.dumps(scene, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[OK] {out}  {len(m.prims)} 构件 · {len(scene['floors'])} 层")
