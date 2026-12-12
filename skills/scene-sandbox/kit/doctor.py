# -*- coding: utf-8 -*-
"""环境自检：python kit/doctor.py

检查 Python、Pillow、numpy、three.js 资源是否齐全，缺什么直接给安装命令。
Agent 在跑五步流程之前先跑这个，避免"导入就崩"。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
OK, BAD = "  OK  ", "  FAIL"


def check(name, fn, fix):
    try:
        detail = fn()
        print(f"{OK} {name}{('（' + detail + '）') if detail else ''}")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"{BAD} {name}: {e}")
        print(f"       修复：{fix}")
        return False


def main():
    ok = True
    print(f"Python {sys.version.split()[0]}")
    ok &= check("Python >= 3.9", lambda: None if sys.version_info >= (3, 9) else (_ for _ in ()).throw(RuntimeError("版本过低")), "升级到 Python 3.9+")
    ok &= check("Pillow", lambda: __import__("PIL").__version__, "pip install pillow")
    ok &= check("numpy", lambda: __import__("numpy").__version__, "pip install numpy")

    def vendor():
        try:
            from .paths import vendor as _v
        except ImportError:
            from paths import vendor as _v
        f = _v("package/build/three.min.js")
        return f"{f.stat().st_size // 1024} KB" if f.exists() else (_ for _ in ()).throw(RuntimeError("缺少 three.min.js"))

    ok &= check("three.js", vendor, "重新拉取仓库（vendor/ 不能删）")

    def examples():
        try:
            from .paths import examples as _ex
        except ImportError:
            from paths import examples as _ex
        base = _ex()
        n = len(list(base.glob("*/scene.json")))
        return f"{n} 个示例（{base}）" if n else (_ for _ in ()).throw(RuntimeError("没有示例"))

    ok &= check("examples/", examples, "用 kit/examples 里的最小示例即可")

    # 实际跑一次最小场景
    def smoke():
        try:
            from .paths import examples as _ex
        except ImportError:
            from paths import examples as _ex
        from scene_io import load
        d = load(_ex() / "minimal/scene.json")
        assert d["scenes"], "读不到场景"
        return f"{len(d['scenes'][0].get('primitives', []))} 构件"

    ok &= check("读取 scene.json", smoke, "检查 examples/minimal/scene.json")

    print()
    print("环境就绪" if ok else "环境不完整，先按上面的修复命令处理")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
