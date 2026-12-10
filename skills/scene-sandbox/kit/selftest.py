# -*- coding: utf-8 -*-
"""套件自检：校验示例 → 出蓝图 → 出查看器，全流程跑一遍。

    python kit/selftest.py

任何一步失败返回码非 0，可直接接 CI。
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
OUT = ROOT / "out"

CASES = [
    ("examples/minimal/scene.json", "minimal"),
    ("examples/site/红线示例.geojson", "redline"),
]


def run(args, check_file=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env)
    ok = r.returncode == 0
    if check_file:
        p = Path(check_file)
        ok = ok and p.exists() and p.stat().st_size > 1024
    msg = (r.stdout or "").strip().splitlines()
    print(f"  {'OK ' if ok else 'FAIL'} {' '.join(args[:2])} {('- ' + msg[-1]) if msg else ''}")
    if not ok and r.stderr:
        print(r.stderr.strip()[-800:])
    return ok


def main():
    OUT.mkdir(exist_ok=True)
    all_ok = True

    print("[1] 最小示例：生成")
    all_ok &= run(["examples/minimal/make_scene.py"], ROOT / "examples/minimal/scene.json")

    print("[2] 校验")
    all_ok &= run([str(KIT / "validate.py"), "examples/minimal/scene.json", "--quiet"])

    print("[3] 蓝图")
    all_ok &= run([str(KIT / "plan.py"), "examples/minimal/scene.json",
                   "-o", str(OUT / "minimal_plan.png"), "--dims", "--grid", "20"],
                  OUT / "minimal_plan.png")

    print("[4] 查看器")
    all_ok &= run([str(KIT / "viewer.py"), "examples/minimal/scene.json",
                   "-o", str(OUT / "minimal.html")], OUT / "minimal.html")

    print("[5] 多层示例：分层平面图")
    all_ok &= run(["examples/multifloor/make_scene.py"], ROOT / "examples/multifloor/scene.json")
    all_ok &= run([str(KIT / "validate.py"), "examples/multifloor/scene.json", "--quiet"])
    all_ok &= run([str(KIT / "plan.py"), "examples/multifloor/scene.json",
                   "-o", str(OUT / "multifloor_plan.png")], OUT / "multifloor_plan.png")

    print("[6] GLB 导出")
    all_ok &= run([str(KIT / "export_glb.py"), "examples/minimal/scene.json",
                   "-o", str(OUT / "minimal.glb")], OUT / "minimal.glb")

    print("[7] 红线导入")
    src = ROOT / "examples/site/红线示例.geojson"
    if src.exists():
        all_ok &= run([str(KIT / "import_site.py"), str(src), "-o", str(OUT / "redline.json")],
                      OUT / "redline.json")
        all_ok &= run([str(KIT / "validate.py"), str(OUT / "redline.json"), "--quiet"])
        all_ok &= run([str(KIT / "plan.py"), str(OUT / "redline.json"),
                       "-o", str(OUT / "redline_plan.png"), "--dims"], OUT / "redline_plan.png")
    else:
        print("  skip（没有示例红线）")

    print()
    print("自检通过" if all_ok else "自检失败")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
