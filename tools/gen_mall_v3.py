# -*- coding: utf-8 -*-
"""入口：商城 3D → dist/building_preview.html

python tools/gen_mall_v3.py
"""
import json
import sys

from paths import ROOT, DIST
from mall.data import DATA
from mall.preview import TEMPLATE, APP_JS
from viewer_common import FLY_JS


def main():
    three = (ROOT / "kit/vendor/package/build/three.min.js").read_text(encoding="utf-8")
    orbit = (ROOT / "kit/vendor/package/examples/js/controls/OrbitControls.js").read_text(encoding="utf-8")
    data_js = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
    html = (TEMPLATE
            .replace("%%THREE%%", three)
            .replace("%%ORBIT%%", orbit)
            .replace("%%DATA%%", data_js)
            .replace("%%APP%%", APP_JS)
            .replace("%%FLY%%", FLY_JS))
    out = DIST / "building_preview.html"
    out.write_text(html, encoding="utf-8")
    zones = sum(len(f["zones"]) for f in DATA["floors"])
    units = sum(len(f["units"]) for f in DATA["floors"])
    DIST.mkdir(exist_ok=True)
    print("[OK] dist/building_preview.html 生成完成")
    print(f"     文件大小 {out.stat().st_size/1024:.0f} KB（three.min.js 内联 {len(three)//1024} KB）")
    print(f"     楼层 {len(DATA['floors'])} · 区域 {zones} · 店铺/车位 {units} · 结构柱 {len(DATA['columns'])} · 屋顶设施 {len(DATA['roofItems'])}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()