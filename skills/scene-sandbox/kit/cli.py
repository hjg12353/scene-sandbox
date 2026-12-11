# -*- coding: utf-8 -*-
"""pip 安装后的命令行入口。"""

import importlib
import json
import sys


def _run(modname):
    mod = importlib.import_module("scene_kit." + modname)
    try:
        sys.exit(mod.main())
    except (FileNotFoundError, IsADirectoryError) as e:
        print(f"[FAIL] 文件不存在：{getattr(e, 'filename', None) or e}")
        sys.exit(1)
    except (json.JSONDecodeError, RecursionError) as e:
        print(f"[FAIL] JSON 解析失败：{e}")
        sys.exit(1)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, SystemError) as e:
        print(f"[FAIL] 数据格式不对：{type(e).__name__}: {e}")
        sys.exit(1)


def doctor():
    _run("doctor")


def validate():
    _run("validate")


def plan():
    _run("plan")


def viewer():
    _run("viewer")


def glb():
    _run("export_glb")


def import_site():
    _run("import_site")
