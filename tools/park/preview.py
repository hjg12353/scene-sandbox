# -*- coding: utf-8 -*-
"""公园 + 活力广场 · 查看器资源（HTML 模板 + 内嵌 JS 存成独立文件，便于编辑和检查）。"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = (HERE / "template.html").read_text(encoding="utf-8")
APP_JS = (HERE / "app.js").read_text(encoding="utf-8")


def write_preview(module, filename, title):
    import json
    from paths import ROOT, DIST
    from viewer_common import FLY_JS

    three = (ROOT / "kit/vendor/package/build/three.min.js").read_text(encoding="utf-8")
    orbit = (ROOT / "kit/vendor/package/examples/js/controls/OrbitControls.js").read_text(encoding="utf-8")
    data_js = json.dumps(module, ensure_ascii=False, separators=(",", ":"))
    html = (TEMPLATE
            .replace("%%THREE%%", three)
            .replace("%%ORBIT%%", orbit)
            .replace("%%DATA%%", data_js)
            .replace("%%APP%%", APP_JS)
            .replace("%%TITLE%%", title)
            .replace("%%FLY%%", FLY_JS))
    DIST.mkdir(exist_ok=True)
    out = DIST / filename
    out.write_text(html, encoding="utf-8")
    return out
