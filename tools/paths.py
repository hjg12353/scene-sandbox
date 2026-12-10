# -*- coding: utf-8 -*-
"""项目路径：所有生成器共用。"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PLANS = ROOT / "plans"
BUILD = ROOT / "buildings"
