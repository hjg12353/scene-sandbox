# -*- coding: utf-8 -*-
"""回归测试：把分析报告里踩过的坑固化成断言。

    python tests/run.py

不依赖 pytest；每个用例失败都会打印原因并返回非 0，可直接接 CI。
"""
import codecs
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "kit"))
sys.path.insert(0, str(ROOT / "tools"))

FAILS = []


def check(name, fn):
    try:
        fn()
        print(f"  OK   {name}")
    except AssertionError as e:
        FAILS.append((name, str(e)))
        print(f"  FAIL {name}: {e}")
    except Exception as e:  # noqa: BLE001
        FAILS.append((name, f"{type(e).__name__}: {e}"))
        print(f"  ERR  {name}: {type(e).__name__}: {e}")


def run(args, **kw):
    return subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", **kw)


# ---------------------------------------------------------------- 1. 校验
def test_validate_all():
    bad = []
    for f in sorted((ROOT / "buildings").glob("*.json")):
        r = run(["kit/validate.py", str(f), "--quiet"])
        if r.returncode != 0:
            bad.append(f.name)
    assert not bad, f"校验失败：{bad}"


# ---------------------------------------------------------------- 2. 方言覆盖
def test_dialect_caught():
    """tools 方言字段写坏必须报错（之前 validate 完全看不见 env/roofItems）。"""
    d = json.loads((ROOT / "buildings/mall_20000.json").read_text(encoding="utf-8"))
    d["env"][0]["x1"] = "这不是数字"
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad.json"
        p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = run(["kit/validate.py", str(p), "--quiet"])
        assert r.returncode != 0, "env 写坏却校验通过"


# ---------------------------------------------------------------- 3. GLB 面积
def test_glb_area():
    import export_glb as E

    def area(pts):
        s = 0.0
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            s += x0 * y1 - x1 * y0
        return abs(s) / 2

    for name in ("sports_center.json", "park_plaza.json"):
        d = json.loads((ROOT / "buildings" / name).read_text(encoding="utf-8"))
        for p in d["primitives"]:
            if p.get("t") != "poly":
                continue
            o = [(x, y) for x, y in p["outer"]]
            holes = p.get("holes") or []
            expect = area(o) - sum(area([(x, y) for x, y in h]) for h in holes)
            geo = E.poly_geo(o, p.get("z", 0), p.get("th", 0) or 0, holes)
            assert geo is not None, f"{name} 有 poly 三角化失败"
            pos, _n, idx = geo
            got = 0.0
            for k in range(0, len(idx), 3):
                got += area([tuple(pos[idx[k]][:2]), tuple(pos[idx[k + 1]][:2]),
                             tuple(pos[idx[k + 2]][:2])])
            assert abs(got - expect) < max(0.5, expect * 0.005), \
                f"{name} poly 面积不符：{got:.1f} vs {expect:.1f}"


# ---------------------------------------------------------------- 4. 注入
def test_injection():
    import viewer
    bad = "</script><script>alert(1)</script>"
    data = {"site": {"W": 50, "H": 50},
            "scenes": [{"id": "x", "name": bad, "W": 50, "D": 50,
                        "labels": [{"t": "%%APP%%", "x": 1, "y": 1}],
                        "floors": [], "primitives": []}]}
    html, _ = viewer.build(data)
    assert bad not in html, "标题未转义"
    assert "%%APP%%" in html, "数据里的占位符被二次展开"
    assert "</script><script>" not in html, "script 块可被闭合"


# ---------------------------------------------------------------- 5. 红色坐标
def test_looks_geo():
    import import_site as I
    assert not I.looks_geo([[(0, 0), (100, 0), (100, 80), (0, 80)]]), "局部米被判成经纬度"
    assert I.looks_geo([[(121.47, 31.23), (121.48, 31.23), (121.48, 31.24)]]), "经纬度被判成米"


# ---------------------------------------------------------------- 6. site.json
def test_site_resolves():
    from scene_io import load
    data = load(ROOT / "buildings/site.json")
    assert len(data["scenes"]) == 3, f"只读到 {len(data['scenes'])} 个场景"


# ---------------------------------------------------------------- 7. 方言归一
def test_normalize_mall():
    """kit 要能直接读 mall（tools 方言），否则"同一份 JSON"就是空话。"""
    from scene_io import load
    data = load(ROOT / "buildings/mall_20000.json")
    s = data["scenes"][0]
    assert s.get("primitives"), "mall 没有被 normalize 成 primitives"
    assert len(s["primitives"]) >= 200, f"只补了 {len(s['primitives'])} 个构件"


# ---------------------------------------------------------------- 8. 边界输入
def test_edge_inputs():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "arr.json"
        p.write_text("[]", encoding="utf-8")
        for args in (["kit/validate.py", str(p)], ["kit/plan.py", str(p)]):
            r = run(args)
            assert r.returncode != 0, f"{args[0]} 对顶层数组没有报错"
            assert "Traceback" not in (r.stderr or ""), f"{args[0]} 仍有堆栈"
    r = run(["kit/plan.py", "examples/minimal/scene.json", "--size", "0x0"])
    assert r.returncode != 0 and "Traceback" not in (r.stderr or ""), "--size 0x0 未兜底"


# ---------------------------------------------------------------- 9. 可复现
def test_reproducible():
    import hashlib

    def digest():
        h = hashlib.sha256()
        for f in sorted(list((ROOT / "buildings").glob("*.json")) +
                        list((ROOT / "dist").glob("*.html"))):
            h.update(f.name.encode())
            h.update(f.read_bytes())
        return h.hexdigest()

    for tool in ("tools/gen_mall_v3.py", "tools/gen_sports_center.py",
                 "tools/gen_park_plaza.py", "tools/gen_site.py"):
        r = run([tool])
        assert r.returncode == 0, f"{tool} 失败"
    h1 = digest()
    for tool in ("tools/gen_mall_v3.py", "tools/gen_sports_center.py",
                 "tools/gen_park_plaza.py", "tools/gen_site.py"):
        run([tool])
    assert digest() == h1, "连续两次生成结果不一致"


# ---------------------------------------------------------------- 10. vendor 副本
def test_vendor_copy():
    """kit/vendor 是打包用的副本，必须和根目录 vendor 一致。"""
    import hashlib

    def h(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    for rel in ("package/build/three.min.js", "package/examples/js/controls/OrbitControls.js"):
        a = ROOT / "kit/vendor" / rel
        b = ROOT / "skills/scene-sandbox/kit/vendor" / rel
        assert a.exists(), f"缺少 kit/vendor/{rel}"
        assert b.exists(), f"skill 里缺少 kit/vendor/{rel}"
        assert h(a) == h(b), f"skill 副本与 kit/vendor/{rel} 不一致"


# ---------------------------------------------------------------- 11. skill 同步
def test_skill_sync():
    """skills/ 里的 kit 必须与仓库 kit 一致（分发用副本不能漂移）。"""
    r = run(["skills/scene-sandbox/sync_kit.py", "--check"])
    assert r.returncode == 0, f"skill 与仓库不一致：{(r.stdout or '').strip()[-200:]}"


# ---------------------------------------------------------------- 12. 生成
def test_generate():
    for tool in ("tools/gen_mall_v3.py", "tools/gen_sports_center.py",
                 "tools/gen_park_plaza.py", "tools/gen_site.py"):
        r = run([tool])
        assert r.returncode == 0, f"{tool} 失败：{r.stderr[-300:]}"


# ---------------------------------------------------------------- 13. 编码容错
def test_bom_input():
    """带 UTF-8 BOM 的输入必须能读（Windows 记事本 / PowerShell 常见）。

    回归：scene-import 曾只按 utf-8 读，带 BOM 的 GeoJSON 直接报错。
    """
    tmp = Path(tempfile.mkdtemp())
    src = tmp / "bom.geojson"
    body = ('{"type":"Polygon","coordinates":[[[121.47,31.23],[121.48,31.23],'
            '[121.48,31.24],[121.47,31.24],[121.47,31.23]]]}')
    src.write_bytes(codecs.BOM_UTF8 + body.encode("utf-8"))
    out = tmp / "site.json"
    r = run(["kit/import_site.py", str(src), "-o", str(out)])
    assert r.returncode == 0, f"带 BOM 的输入被拒：{(r.stdout or r.stderr).strip()[-200:]}"
    assert out.exists(), "没有产出 scene.json"


# ---------------------------------------------------------------- 14. 输出约定
def test_output_convention():
    """文档里的 -o 必须是 out/<场景>/xxx —— out/xxx 会让第二个场景覆盖第一个。"""
    import re
    files = ([ROOT / "README.md"] + list((ROOT / "kit").glob("*.md"))
             + list((ROOT / "skills").rglob("*.md")))
    bad = []
    for f in files:
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for m in re.finditer(r"-o\s+out/([^/\s]+\.(?:png|html|glb|json))", line):
                bad.append(f"{f.relative_to(ROOT)}:{i} {m.group(0)}")
    assert not bad, ("以下输出路径不符合 out/<场景>/ 约定：\n  " + "\n  ".join(bad))


def main():
    print("回归测试")
    check("校验全部模块", test_validate_all)
    check("方言字段写坏能查出", test_dialect_caught)
    check("GLB 三角化面积", test_glb_area)
    check("HTML 注入", test_injection)
    check("红线坐标判定", test_looks_geo)
    check("site.json 解析", test_site_resolves)
    check("kit 能读 tools 方言", test_normalize_mall)
    check("边界输入不崩", test_edge_inputs)
    check("产物可复现", test_reproducible)
    check("vendor 副本一致", test_vendor_copy)
    check("skill 与仓库同步", test_skill_sync)
    check("BOM 输入可读", test_bom_input)
    check("输出路径约定", test_output_convention)
    check("生成器可运行", test_generate)
    print()
    if FAILS:
        print(f"失败 {len(FAILS)} 项")
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
