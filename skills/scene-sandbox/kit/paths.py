# -*- coding: utf-8 -*-
"""路径解析

同一份代码要能在两种布局下工作：

1. 仓库里（`python kit/plan.py ...`）
   kit/ 与 vendor/ 平级
2. pip 安装后（`scene-plan ...`）
   vendor/ 和 scene/ 在包目录内

所以不要写死 `parent.parent`，统一从这里取。
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _first(*cands):
    for c in cands:
        if c.exists():
            return c
    return cands[0]


def vendor(*parts):
    """three.min.js / OrbitControls.js 的位置。"""
    return _first(HERE / "vendor" / Path(*parts), REPO / "vendor" / Path(*parts))


def scene_asset(name):
    """查看器模板 / app.js / fly.js。"""
    return _first(HERE / "scene" / name, REPO / "kit" / "scene" / name)


def out_dir():
    """默认输出目录：仓库里用 <repo>/out，安装后用当前目录的 out/。"""
    return _first(REPO / "out", Path.cwd() / "out") if (REPO / "examples").exists() else Path.cwd() / "out"


def examples():
    return _first(HERE / "examples", REPO / "examples", Path.cwd() / "examples")
