# -*- coding: utf-8 -*-
"""场景套件 · 查看器（scene.json / site.json → 单文件 HTML）

    python kit/viewer.py examples/minimal/scene.json -o out/minimal.html

生成的 HTML 内联 three.js 和数据，双击即可打开，不需要服务器、不需要联网。
"""
import argparse
import html as _html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:  # 包内
    from .paths import out_dir, scene_asset, vendor
except ImportError:  # 直接运行脚本
    from paths import out_dir, scene_asset, vendor
try:  # 包内
    from .scene_io import load
except ImportError:  # 直接运行脚本
    from scene_io import load


_TOKEN = re.compile(r"%%([A-Z_]+)%%")


def _render(tpl, mapping):
    """一次性扫描替换，避免数据里的 %%X%% 被二次展开。"""
    out, last = [], 0
    for m in _TOKEN.finditer(tpl):
        out.append(tpl[last:m.start()])
        out.append(mapping.get(m.group(1), m.group(0)))
        last = m.end()
    out.append(tpl[last:])
    return "".join(out)


def build(data, title=None):
    three = vendor("package/build/three.min.js").read_text(encoding="utf-8")
    orbit = vendor("package/examples/js/controls/OrbitControls.js").read_text(encoding="utf-8")
    tpl = scene_asset("template.html").read_text(encoding="utf-8")
    app = scene_asset("app.js").read_text(encoding="utf-8")
    fly = scene_asset("fly.js").read_text(encoding="utf-8")

    scenes = data.get("scenes", [])
    name = title or (scenes[0].get("name") if len(scenes) == 1 else "多场景总图") or "场景沙盘"
    site = data.get("site", {"W": 200, "H": 120})
    sub = (f"{site.get('W', 0):.0f} × {site.get('H', 0):.0f} m · "
           f"{len(scenes)} 个场景 · 离线单文件")

    data_js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = _render(tpl, {
        "THREE": three,
        "ORBIT": orbit,
        "DATA": data_js,
        "APP": app,
        "FLY": fly,
        "TITLE": _html.escape(name, quote=True),
        "NAME": _html.escape(name, quote=True),
        "SUBTITLE": _html.escape(sub, quote=True),
    })
    return out, name


def main():
    ap = argparse.ArgumentParser(description="scene.json / site.json → 单文件查看器")
    ap.add_argument("scene", help="scene.json 或 site.json")
    ap.add_argument("-o", "--out", default=None, help="输出 HTML（默认 out/<id>.html）")
    args = ap.parse_args()

    data = load(args.scene)
    html, name = build(data)
    sid = data["scenes"][0].get("id", "scene") if len(data["scenes"]) == 1 else "site"
    out = Path(args.out) if args.out else (out_dir() / f"{sid}.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"[OK] {out}  {out.stat().st_size // 1024} KB  ·  {name}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (FileNotFoundError, IsADirectoryError) as e:
        print(f"[FAIL] 文件不存在：{getattr(e, 'filename', None) or e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"[FAIL] JSON 解析失败：第 {e.lineno} 行第 {e.colno} 列 — {e.msg}")
        sys.exit(1)
    except RecursionError:
        print("[FAIL] JSON 嵌套过深")
        sys.exit(1)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e:
        print(f"[FAIL] 数据格式不对：{type(e).__name__}: {e}")
        sys.exit(1)
