# CHANGELOG

## 0.4.6 — 2026-12-12

- 补全 0.4.5 漏改的文档：`references/commands.md`（5 处）、`kit/README.md`（7 处）、`kit/spec.md`
- `scene-import` 的「下一步」提示改为 `out/<id>/plan.png`
- 新增回归测试第 14 项：文档里的 `-o` 路径必须是 `out/<场景>/`，防止这类漂移再发生
- 0.4.5 的 skill 包里 commands.md 仍是旧约定，请用 0.4.6 的包

## 0.4.5 — 2026-12-12

- 输出约定改为「一个场景一个目录」：`out/<场景id>/{scene.json, plan.png, viewer.html, model.glb}`
  —— 之前 SKILL.md 写死 `out/site.json`，第二个场景会覆盖第一个
- SKILL.md、4 张 recipes、README 快速开始同步更新

## 0.4.4 — 2026-12-12

- 修复 `scene-import` 不认 UTF-8 BOM 的输入（Windows 记事本 / PowerShell / QGIS 导出的 GeoJSON 常见）
- 新增 BOM 输入回归测试（第 13 项）
- README：补两处 PyPI 上会 404 的相对链接；注明 `tools/` 只在源码仓库可用

## 0.4.3 — 2026-12-12

- 修正 PyPI 元数据里 `Project-URL` 的占位符（Homepage / Documentation / Issues / Changelog 指向真实仓库）

## 0.4.2 — 2026-12-12

- README 首屏重写（在线看、安装三条命令、使用场景），PyPI 用绝对链接
- 新增 `.github/workflows/publish.yml`：Release 发布时经 Trusted Publishing 自动上传 PyPI

## 0.4.1 — 2026-12-12

- 去掉 `kit/__init__.py` 对 `sys.path` 的全局注入，改用相对导入（直接运行脚本时回退）
- CI 增加"重新生成后与提交物逐字节一致"断言
- 验证 DSH 的 skill 目录加载：`.dsh/skills/scene-sandbox` 即被识别，无需 bundle
- `pyproject.toml` 补 `license-files`

## 0.4.0 — 2026-12-12

- 打包：`pip install .` 安装为 `scene-kit`，提供 `scene-doctor / scene-validate / scene-plan / scene-viewer / scene-glb / scene-import` 六个命令
- `kit/paths.py`：仓库布局与安装布局都能找到 vendor / scene / examples
- 包内自带最小示例与 three.js，安装后无需克隆仓库
- 新增 `kit/doctor.py` 环境自检

## 0.3.0 — 2026-12-12

- 新增 `kit/normalize.py`：tools 方言（env/roofItems/columns/…）归一成 primitives，kit 可直接出商城的蓝图/查看器/GLB
- 蓝图带洞多边形改为图层合成，修掉「用底色擦洞吃掉下层」的 N1
- mall 查看器材质缓存 + 停车场标线合批：4,159 → 380（全部）/ 121（1F）
- validate 增加 tools 方言字段校验（改坏 env/roofItems/columns 会报错）
- CLI 边界兜底（顶层数组、`--size 0x0`、深嵌套）与退出码修复
- 新增 `tests/run.py`（10 项）与 `.github/workflows/ci.yml`
- README 改为三入口（看效果 / 做场景 / 让 AI 做 / 进引擎）

## 0.2.0 — 2026-12-11

- GLB 三角化从耳切改为水平梯形分解：多边形面积 100% 覆盖，洞正确扣除
- 修复 `buildings/site.json` 路径双前缀；`scene_io` 增加根目录约束
- 修复单文件 HTML 注入与占位符二次替换
- 修复红线局部米坐标被误判为经纬度
- 多场景标签偏移、指标面板分支、图例覆盖 primitives
- 单栋查看器合批：体育 4,159→196、公园 1,060→138
- 补 LICENSE (MIT)、`.gitattributes`、skill 自包含打包

## 0.1.0 — 2026-12-10

- 初始版本：商城 / 体育中心 / 公园广场三维沙盘、蓝图、多建筑总图
- `kit/`：scene.json → 蓝图 / 查看器 / GLB
- `skills/scene-sandbox/`：Agent skill
