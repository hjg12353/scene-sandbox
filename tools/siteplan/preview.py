# -*- coding: utf-8 -*-
"""多建筑总图 · 查看器资源（HTML 模板 + 内嵌 JS 存成独立文件，便于编辑和检查）。"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = (HERE / "template.html").read_text(encoding="utf-8")
SITE_APP = (HERE / "app.js").read_text(encoding="utf-8")
