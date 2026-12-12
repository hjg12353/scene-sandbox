# -*- coding: utf-8 -*-
"""把 skill 打成 zip（解压即用）：python tools/build_skill.py

产物：out/scene-sandbox-skill-v<version>.zip，解压后得到 scene-sandbox/。
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skills" / "scene-sandbox"
OUT = ROOT / "out"

SKIP_DIRS = {"__pycache__", "out", ".git"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}


def main():
    if not (SRC / "SKILL.md").exists():
        print("[FAIL] 找不到 skills/scene-sandbox/SKILL.md")
        return 1
    ver = (ROOT / "VERSION").read_text(encoding="utf-8").strip() or "0.0.0"
    OUT.mkdir(exist_ok=True)
    dest = OUT / f"scene-sandbox-skill-v{ver}.zip"

    n = 0
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in SRC.rglob("*"):
            if f.is_dir() or any(part in SKIP_DIRS for part in f.parts):
                continue
            if f.name in SKIP_FILES:
                continue
            z.write(f, "scene-sandbox/" + str(f.relative_to(SRC)).replace("\\", "/"))
            n += 1
    print(f"[OK] {dest}  {dest.stat().st_size // 1024} KB · {n} 个文件")
    print("     发布时把它作为 GitHub Release 附件；解压后整个 scene-sandbox/ 放进 <tool>/skills/")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
