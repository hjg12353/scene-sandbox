# 发布步骤

> 以下是"拿到 GitHub 账号 / 网络之后"要做的四步，全部可复制执行。把 `<you>/<repo>` 换成实际地址。

## 0. 发布前检查

```powershell
python tests/run.py                       # 12 项全绿
python skills/scene-sandbox/sync_kit.py --check
git status --short                         # 干净
git remote -v                              # 确认没有旧 remote（历史已重写）
```

## 1. 建仓库并推送

```powershell
git remote add origin https://github.com/<you>/<repo>.git
git branch -M main
git push -u origin main
git push origin v0.4.1
```

## 2. GitHub Pages（让"双击就能看"成立）

Settings → Pages → Source: **Deploy from a branch** → Branch: `main` / **/(root)** → Save。

仓库根目录已有 `index.html`（三件套入口）与 `.nojekyll`，配好后：

- `https://<you>.github.io/<repo>/` → 入口页
- `https://<you>.github.io/<repo>/dist/site_preview.html` → 直接看总图

## 3. Release（附带 skill 包）

```powershell
python tools/build_skill.py         # 产出 out/scene-sandbox-skill-v0.4.1.zip
```

GitHub → Releases → Draft a new release → 选 `v0.4.1` → 标题 `0.4.1` →
正文贴 `CHANGELOG.md` 的 0.4.1 段 → attach `scene-sandbox-skill-v0.4.1.zip` → Publish。

## 4. PyPI（任选一种）

**A. 本地 twine（简单）**

```powershell
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
python -m twine upload --repository testpypi dist/*   # 先发测试库
pip install -i https://test.pypi.org/simple/ scene-kit
python -m twine upload dist/*                          # 再发正式
```

**B. Trusted Publishing（推荐，不存 token）**

PyPI → Your projects → Publishing → 添加 GitHub Actions：
- Owner / Repo / Workflow: `release.yml` / Environment: `pypi`

然后在仓库加 `.github/workflows/release.yml`：

```yaml
name: release
on:
  push:
    tags: ["v*"]
jobs:
  pypi:
    runs-on: ubuntu-latest
    permissions:
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.9" }
      - run: pip install build
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1
```

## 发布后

- 仓库 About 填定位那句话；Topics 加 `threejs architecture urban-planning 3d-visualization offline glb`
- README 顶部加 badge：CI / PyPI / License
- 每发一版：`CHANGELOG` → 改版本号（`VERSION`/`pyproject`/`kit/__init__`）→ `git tag` → Release
