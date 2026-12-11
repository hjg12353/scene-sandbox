# -*- coding: utf-8 -*-
"""把 kit 和示例同步进 skill，让 skill 自包含（不依赖原仓库）。

    python skills/scene-sandbox/sync_kit.py          # 复制
    python skills/scene-sandbox/sync_kit.py --check  # 只检查是否与仓库一致
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent
ROOT = SKILL.parent.parent

PAIRS = [
    ("kit", "kit"),
    ("examples/minimal", "examples/minimal"),
    ("examples/site", "examples/site"),
    ("examples/multifloor", "examples/multifloor"),
]

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "out", ".DS_Store")


def digest(p):
    h = hashlib.sha256()
    for f in sorted(p.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
            h.update(str(f.relative_to(p)).encode())
            h.update(f.read_bytes())
    return h.hexdigest()


def files(p):
    return {str(f.relative_to(p)) for f in p.rglob("*")
            if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc"}


def check():
    bad = 0
    for src_rel, dst_rel in PAIRS:
        src, dst = ROOT / src_rel, SKILL / dst_rel
        if not src.exists():
            print(f"  [skip] {src_rel} 不存在")
            continue
        if not dst.exists():
            print(f"  [diff] {dst_rel}: skill 里没有")
            bad += 1
            continue
        a, b = files(src), files(dst)
        only_src = a - b
        only_dst = b - a
        same = digest(src) == digest(dst)
        if only_src or only_dst or not same:
            print(f"  [diff] {dst_rel}: 多 {sorted(only_src)[:3]} 少 {sorted(only_dst)[:3]} hash={'同' if same else '异'}")
            bad += 1
        else:
            print(f"  [ok  ] {dst_rel} ({len(a)} 个文件)")
    return 1 if bad else 0


def sync():
    stale = SKILL / "vendor"
    if stale.exists():
        shutil.rmtree(stale)
    for src_rel, dst_rel in PAIRS:
        src, dst = ROOT / src_rel, SKILL / dst_rel
        if not src.exists():
            print(f"  [skip] {src_rel} 不存在")
            continue
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=IGNORE)
        print(f"  [copy] {src_rel} → skills/scene-sandbox/{dst_rel}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只检查，不复制")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    code = check() if args.check else sync()
    if args.check:
        print("一致" if code == 0 else "skill 与仓库不一致，跑一次 sync_kit.py")
    sys.exit(code)
