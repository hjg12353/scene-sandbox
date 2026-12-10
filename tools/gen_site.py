# -*- coding: utf-8 -*-
"""入口：多建筑总图 → dist/site_preview.html + buildings/site.json

python tools/gen_site.py
"""
import json
import sys

from paths import ROOT, DIST, BUILD
from siteplan.layout import MALL, SPORT, PARK, STADIUM, SITE_DATA
from siteplan.preview import TEMPLATE, SITE_APP
from viewer_common import FLY_JS


def main():
    three = (ROOT / "vendor/package/build/three.min.js").read_text(encoding="utf-8")
    orbit = (ROOT / "vendor/package/examples/js/controls/OrbitControls.js").read_text(encoding="utf-8")
    data_js = json.dumps(SITE_DATA, ensure_ascii=False, separators=(",", ":"))
    html = (TEMPLATE
            .replace("%%THREE%%", three)
            .replace("%%ORBIT%%", orbit)
            .replace("%%DATA%%", data_js)
            .replace("%%APP%%", SITE_APP)
            .replace("%%FLY%%", FLY_JS))
    DIST.mkdir(exist_ok=True)
    (DIST / "site_preview.html").write_text(html, encoding="utf-8")

    BUILD.mkdir(exist_ok=True)
    (BUILD / "mall_20000.json").write_text(json.dumps(MALL, ensure_ascii=False, indent=1), encoding="utf-8")
    (BUILD / "sports_center.json").write_text(json.dumps(SPORT, ensure_ascii=False, indent=1), encoding="utf-8")
    (BUILD / "stadium_demo.json").write_text(json.dumps(STADIUM, ensure_ascii=False, indent=1), encoding="utf-8")
    (BUILD / "site.json").write_text(json.dumps(
        dict(site=SITE_DATA["site"],
             buildings=[dict(id=b["id"], name=b["name"], file="buildings/%s.json" % b["id"],
                             x=b["x"], y=b["y"], W=b["W"], D=b["D"]) for b in SITE_DATA["buildings"]]),
        ensure_ascii=False, indent=1), encoding="utf-8")
    print("[OK] dist/site_preview.html 生成完成")
    print(f"     大小 {(DIST / 'site_preview.html').stat().st_size/1024:.0f} KB")
    print(f"     建筑 {len(SITE_DATA['buildings'])} 栋：{' / '.join(b['name'] for b in SITE_DATA['buildings'])}")
    print("     模块：mall_20000 / sports_center / park_plaza（+ 旧示例 stadium_demo.json）")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
