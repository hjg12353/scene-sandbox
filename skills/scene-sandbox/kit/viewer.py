# -*- coding: utf-8 -*-
"""场景套件 · 查看器（scene.json / site.json → 单文件 HTML）

    python kit/viewer.py examples/minimal/scene.json -o out/minimal.html

生成的 HTML 内联 three.js 和数据，双击即可打开，不需要服务器、不需要联网。
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from scene_io import load  # noqa: E402


def build(data, title=None):
    three = (ROOT / "vendor/package/build/three.min.js").read_text(encoding="utf-8")
    orbit = (ROOT / "vendor/package/examples/js/controls/OrbitControls.js").read_text(encoding="utf-8")
    tpl = (HERE / "scene/template.html").read_text(encoding="utf-8")
    app = (HERE / "scene/app.js").read_text(encoding="utf-8")
    fly = (HERE / "scene/fly.js").read_text(encoding="utf-8")

    scenes = data.get("scenes", [])
    name = title or (scenes[0].get("name") if len(scenes) == 1 else "多场景总图") or "场景沙盘"
    site = data.get("site", {"W": 200, "H": 120})
    sub = (f"{site.get('W', 0):.0f} × {site.get('H', 0):.0f} m · "
           f"{len(scenes)} 个场景 · 离线单文件")

    html = (tpl
            .replace("%%THREE%%", three)
            .replace("%%ORBIT%%", orbit)
            .replace("%%DATA%%", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
            .replace("%%APP%%", app)
            .replace("%%FLY%%", fly)
            .replace("%%TITLE%%", name)
            .replace("%%NAME%%", name)
            .replace("%%SUBTITLE%%", sub))
    return html, name


def main():
    ap = argparse.ArgumentParser(description="scene.json / site.json → 单文件查看器")
    ap.add_argument("scene", help="scene.json 或 site.json")
    ap.add_argument("-o", "--out", default=None, help="输出 HTML（默认 out/<id>.html）")
    args = ap.parse_args()

    data = load(args.scene)
    html, name = build(data)
    sid = data["scenes"][0].get("id", "scene") if len(data["scenes"]) == 1 else "site"
    out = Path(args.out) if args.out else (ROOT / "out" / f"{sid}.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"[OK] {out}  {out.stat().st_size // 1024} KB  ·  {name}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
