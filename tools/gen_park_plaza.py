# -*- coding: utf-8 -*-
"""入口：公园 + 活力广场 3D（模块 JSON + 单栋查看器）

python tools/gen_park_plaza.py
"""
import json
import sys

from paths import BUILD
from park.module import DATA, DATA_BASE
from park.preview import write_preview


def main():
    BUILD.mkdir(exist_ok=True)
    (BUILD / "park_plaza.json").write_text(
        json.dumps(DATA, ensure_ascii=False, indent=1), encoding="utf-8")
    (BUILD / "park_plaza_base.json").write_text(
        json.dumps(DATA_BASE, ensure_ascii=False, indent=1), encoding="utf-8")
    p1 = write_preview(DATA, "park_preview.html", "低模")
    p2 = write_preview(DATA_BASE, "park_base_preview.html", "基础模型")
    counts = {}
    for p in DATA["primitives"]:
        counts[p["layer"]] = counts.get(p["layer"], 0) + 1
    print("[OK] buildings/park_plaza.json")
    print(f"     低模 {len(DATA['primitives'])} · 基础 {len(DATA_BASE['primitives'])}")
    print("     图层：" + "、".join(f"{k} {v}" for k, v in sorted(counts.items())))
    print(f"     {p1.name} {(p1.stat().st_size/1024):.0f} KB · {p2.name} {(p2.stat().st_size/1024):.0f} KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()