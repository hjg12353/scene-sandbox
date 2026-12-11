# -*- coding: utf-8 -*-
"""scene-kit 包入口。

模块内部用的是扁平 import（from scene_io import ...），这样 `python kit/plan.py`
能直接跑；安装成包之后，把本目录加进 sys.path，同样的 import 依然成立。
"""
import sys as _sys
from pathlib import Path as _Path

_HERE = str(_Path(__file__).resolve().parent)
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)

__version__ = "0.4.0"
