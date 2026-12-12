# -*- coding: utf-8 -*-
"""入口：体育中心 3D（模块 JSON + 单栋查看器）

python tools/gen_sports_center.py
"""
import json
import sys

from paths import BUILD
from sports.module import DATA, DATA_BASE
from sports.preview import write_preview


def main():
    BUILD.mkdir(exist_ok=True)
    # 导出的模块带上总图位置（导入 site_preview.html 时直接落位；单栋查看器只用局部坐标）
    out_low = dict(DATA, x=300.0, y=80.0)
    out_base = dict(DATA_BASE, x=300.0, y=80.0)
    (BUILD / "sports_center.json").write_text(
        json.dumps(out_low, ensure_ascii=False, indent=1), encoding="utf-8")
    (BUILD / "sports_center_base.json").write_text(
        json.dumps(out_base, ensure_ascii=False, indent=1), encoding="utf-8")
    p1 = write_preview(DATA, "sports_preview.html", "低模")
    p2 = write_preview(DATA_BASE, "sports_base_preview.html", "基础模型")
    counts = {}
    for p in DATA["primitives"]:
        counts[p["layer"]] = counts.get(p["layer"], 0) + 1
    print("[OK] buildings/sports_center.json")
    print(f"     低模构件 {len(DATA['primitives'])} · 基础模型 {len(DATA_BASE['primitives'])}")
    print("     图层：" + "、".join(f"{k} {v}" for k, v in sorted(counts.items())))
    print(f"     {p1.name} {(p1.stat().st_size/1024):.0f} KB · {p2.name} {(p2.stat().st_size/1024):.0f} KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()