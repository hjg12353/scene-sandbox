# scene-sandbox · 一份 JSON，出一套能交付的方案沙盘

一份 JSON → 一张蓝图 + 一个双击就能打开的三维沙盘 + 一个 GLB。
不装服务、不联网、五年后还能打开。

**在线看效果：** https://hjg12353.github.io/scene-sandbox/
**下载 / 历史版本：** https://github.com/hjg12353/scene-sandbox/releases

![三栋总图](https://raw.githubusercontent.com/hjg12353/scene-sandbox/main/shots/site_all.png)

```bash
pip install scene-kit
scene-plan   scene.json -o plan.png      # 蓝图
scene-viewer scene.json -o viewer.html   # 可双击的 3D
scene-glb    scene.json -o model.glb     # 进 Blender / 引擎
```

## 什么时候用得上

评审前 30 分钟要拿出一版能看的方案；甲方不想装软件；要把模型发给别人，
对方双击就能打开；方案要进 Blender 出一张效果图。这些场景用 BIM 太重，用截图太假。

## 它不做什么

不做 BIM、不做在线协作、不替代专业建模。它的目标只有一个：
**让还没有三维模型的方案，先在浏览器里立起来。**

## 你是哪类用户

| 我想… | 从这里开始 |
|---|---|
| 直接看效果 | https://hjg12353.github.io/scene-sandbox/（或本地打开 `index.html`） |
| 做自己的场景（学校/医院/展馆/园区） | [kit/README.md](https://github.com/hjg12353/scene-sandbox/blob/main/kit/README.md)：写 `scene.json` → `plan` + `viewer` |
| 让 AI 帮我做 | [skills/scene-sandbox](https://github.com/hjg12353/scene-sandbox/tree/main/skills/scene-sandbox)：自包含 skill |
| 进 Blender / 游戏引擎 | `scene-glb scene.json -o model.glb` |

## 安装（给 Agent 用）

skill 的入口是 `SKILL.md`，`kit/` 必须在它能访问到的目录里。
任何**支持 skills 目录**（`<tool>/skills/<name>/SKILL.md`）的 Agent 都能直接用：

| 工具 | 放这里 |
|---|---|
| Trae（国内版） | `.trae/skills/` 或 `~/.trae-cn/skills/` |
| Trae（国际版） | `.trae/skills/` 或 `~/.trae/skills/` |
| Claude Code | `.claude/skills/` 或 `~/.claude/skills/` |
| Cursor | `.cursor/skills/` 或 `~/.cursor/skills/` |
| DSH | `.dsh/skills/` 或 `~/.dsh/skills/` |
| 其他 | 按该工具文档的 skills / 技能包目录 |

路径截至 2026-12，各工具可能变，以官方文档为准。DSH 已实测：目录放好即被识别，无需打包。

**不支持 skills 目录的工具**（网页版 AI、知识库类）：把 `SKILL.md` 正文贴进它的
"规则 / 自定义指令 / 知识库"，并确保 `kit/` 能被它读到——多数网页版做不到，
那就只能用它看现成的 `dist/*.html`，**不能生成**（生成需要本地 Python + Pillow + numpy）。

也可以直接下载 Release 里的 `scene-sandbox-skill-v*.zip`（只含 skill，解压即用）：

```powershell
git clone <repo>            # 或下载 zip
python tools/build_skill.py # 本地打一个 skill 包到 out/
```

然后对 Agent 说：「先跑 `python kit/doctor.py`，再按 `SKILL.md` 做一个 <你的场景>」。
当前版本 **0.4.5**，变更见 [`CHANGELOG.md`](https://github.com/hjg12353/scene-sandbox/blob/main/CHANGELOG.md)。

## 项目概况

> 完整现状、质量数据、已知限制、分发路径见 [`docs/项目报告.md`](https://github.com/hjg12353/scene-sandbox/blob/main/docs/项目报告.md)。


一个**纯离线、单文件、数据驱动**的城市综合体三维沙盘：商业综合体 + 体育中心 + 公园/活力广场，以及一张把三栋放在一起的多建筑总图。

- 全部中文、低模、可读优先
- 每个 `.html` 都是**单文件**（three.js 已内联），双击即可打开，不需要服务器、不需要联网
- 建筑是 **JSON 模块**（`buildings/*.json`），新建筑按格式写 JSON 即可接入总图，查看器不用改
- 生成器是 Python（Anaconda 3.9 + Pillow），蓝图/平面也是脚本画的

## 目录结构

```
.
├── tools/                # 生成器：入口脚本 + 模块包
│   ├── paths.py              # 统一路径（ROOT / DIST / PLANS / BUILD）
│   ├── viewer_common.py      # 查看器公共脚本：漫游摄像机 + 性能 HUD
│   ├── gen_mall_v3.py        # 入口：商城 3D
│   ├── mall/                 #   数据 data.py + 查看器 preview.py/app.js/template.html
│   ├── gen_sports_center.py  # 入口：体育中心 3D
│   ├── sports/               #   常量 / 几何 / 场地 / 四馆 / 结构 / 内装 / 模块 / 查看器
│   ├── gen_park_plaza.py     # 入口：公园 + 广场 3D
│   ├── park/                 #   常量 / 几何 / 地面 / 公园 / 广场 / 亭子 / 模块 / 查看器
│   ├── gen_site.py           # 入口：多建筑总图
│   ├── siteplan/             #   布局 layout.py + 查看器 preview.py/app.js/template.html
│   ├── make_plan_v3.py       # 商城四层平面
│   ├── make_sport_plan.py    # 体育中心蓝图
│   └── make_park_plan.py     # 公园 + 广场蓝图
├── kit/                  # 通用套件：scene.json → 蓝图 + 离线查看器
│   ├── kit.py                # 几何 + 构件收集器（Mod）
│   ├── plate.py              # 蓝图版面
│   ├── plan.py / viewer.py   # 出蓝图 / 出 HTML
│   ├── scene/                # 查看器模板（template.html / app.js / fly.js）
│   └── spec.md               # 场景格式说明
├── skills/               # Agent skill：把 kit 流程固化成可复用指令
│   └── scene-sandbox/        #   SKILL.md + references/ + recipes/ + 自带 kit
├── examples/minimal/     # 套件最小示例（社区中心）
├── examples/multifloor/  # 多层示例（3 层小办公楼，演示分层平面图）
├── out/                  # 套件生成物（gitignore）
├── buildings/            # 建筑模块 JSON（数据）
│   ├── mall_20000.json
│   ├── sports_center.json / sports_center_base.json
│   ├── park_plaza.json / park_plaza_base.json
│   ├── stadium_demo.json     # 旧体育馆示例（格式参考）
│   └── site.json             # 总图布局清单
├── dist/                 # 生成的 HTML（可直接打开的成品）
├── plans/                # 方案蓝图 PNG（平面/剖面/指标）
├── shots/                # 验收截图
├── docs/                 # 文档
│   ├── building_schema.md    # 建筑模块 JSON 格式
│   └── design_review_stage12.md
├── kit/vendor/           # three.js r128（打包与内联用；skill 里有独立副本）
├── tests/                # 回归测试（12 项）
├── index.html            # 入口页（GitHub Pages 用）
├── PUBLISHING.md         # 发布步骤（Pages / Release / PyPI）
├── NOTICE / CONTRIBUTING / SECURITY / CODE_OF_CONDUCT
└── dist/index.html       # 成品入口页（配 GitHub Pages 后可直接点开）
```

每个建筑的查看器资源（`app.js`、`template.html`）和 Python 放在同一个包目录里，
改查看器直接编辑 `.js` / `.html`，可以用 `node --check` 单独检查语法。

## 快速开始

```powershell
# 只需要 Python 3.9+ 和 Pillow
cd <repo>

python tools/make_plan_v3.py       # 商城平面
python tools/gen_mall_v3.py        # 商城 3D
python tools/make_sport_plan.py    # 体育中心蓝图
python tools/gen_sports_center.py  # 体育中心 3D
python tools/make_park_plan.py     # 公园/广场蓝图
python tools/gen_park_plaza.py     # 公园/广场 3D
python tools/gen_site.py           # 三栋总图（读上面三个模块）
```

> 以下命令**只在源码仓库里**能跑（`git clone` 后）；用 `pip install scene-kit` 装的不含 `tools/`，请直接用上面的 `scene-plan` / `scene-viewer` / `scene-glb`。
>
> 顺序很重要：三个建筑生成器要在 `gen_site.py` 之前跑，否则总图里的模块不会更新。

生成后直接双击打开：

| 文件 | 内容 |
|---|---|
| `dist/site_preview.html` | 多建筑总图（商城 + 体育中心 + 公园/广场） |
| `dist/building_preview.html` | 商城单栋（1F/2F/3F/B1） |
| `dist/sports_preview.html` | 体育中心单栋 |
| `dist/park_preview.html` | 公园 + 活力广场 |
| `dist/*_base_preview.html` | 体育中心 / 公园的基础模型版本 |

### 只用套件（新场景）

```powershell
python examples/minimal/make_scene.py            # 生成 scene.json
python kit/validate.py examples/minimal/scene.json   # 校验
python kit/plan.py   examples/minimal/scene.json -o out/minimal/plan.png
python kit/viewer.py examples/minimal/scene.json -o out/minimal/viewer.html
python kit/export_glb.py examples/minimal/scene.json -o out/minimal/model.glb   # 进 Blender/引擎
```

有用地红线时可以直接导入：

```powershell
python kit/import_site.py 红线.geojson -o out/my-site/scene.json --name "某地块"
python kit/plan.py out/my-site/scene.json -o out/my-site/plan.png --dims --grid 20
```

格式见 [`kit/spec.md`](https://github.com/hjg12353/scene-sandbox/blob/main/kit/spec.md)，用法见 [`kit/README.md`](https://github.com/hjg12353/scene-sandbox/blob/main/kit/README.md)，自检 `python kit/selftest.py`。

## 给 Agent 用（skill）

`skills/scene-sandbox/` 是一个自包含的 skill（内含 kit、three.js、示例），
拷到任何能跑 Python 的 Agent 环境即可，按 `SKILL.md` 执行"红线 → 校验 → 蓝图 → 查看器 → GLB"。

```powershell
python skills/scene-sandbox/sync_kit.py --check   # 检查 skill 里的 kit 是否与仓库一致
```

## 查看器操作

| 操作 | 说明 |
|---|---|
| 左键拖拽 / 滚轮 / 右键 | 环绕：旋转 / 缩放 / 平移 |
| **F** 或右下角按钮 | 漫游：`WASD` 移动、`Q/E` 升降、`Shift` 加速、左键拖动转头、滚轮调速 |
| 右下角 HUD | 模式、速度、坐标、FPS、draw call |
| 面板 | 建筑 / 楼层 / 图层开关，阴影开关 |
| `导入建筑 JSON` | 把 `buildings/*.json` 拖进总图 |

## 数据格式

见 [`docs/building_schema.md`](https://github.com/hjg12353/scene-sandbox/blob/main/docs/building_schema.md)：`primitive` 支持 `box` / `poly` / `cyl` / `ring`，楼层支持 `autoSlab`、`slabRects`、`facades`，构件可带 `layer`（图层）与 `fl`（楼层）。

## 测试

```powershell
python kit/selftest.py     # 套件 7 步自检
python tests/run.py        # 回归测试（校验/方言/GLB 面积/注入/坐标/生成）
```

CI 配置在 `.github/workflows/ci.yml`。

## 规模

| 部分 | 规模 |
|---|---|
| 总图 | 740×520m，三栋建筑 |
| 商城 | 占地 20,000㎡，地上 3 层 + B1，733 店铺/车位 |
| 体育中心 | 240×160m，400m 八道跑道 + 105×68 足球场，四馆 |
| 公园 + 广场 | 660×260m（14.7ha），9 亭 + 5 廊架 + 滑板场 + 舞台 |
| 性能 | 总图约 750 draw call（实例化合批后），软件渲染 ~10s 首屏 |

## 说明

- 目前是**低模、数据驱动**的可视化沙盘，不承载 BIM/IFC 精度；真实模型可另加 glTF 加载。
- 所有尺寸为方案控制尺寸，施工图阶段需复核。
- 没有运行时依赖：打开 HTML 不联网、不起服务。

## 再分发

代码以 MIT 授权，可自由使用、修改、分发，**包括商业用途**，仅需保留 `LICENSE` 与 `NOTICE.md`。

如果你用它做了公开的产品、课程或文章，欢迎在 README 里留一个链接回本仓库——不强制，但很感谢。

## License

代码：[MIT](https://github.com/hjg12353/scene-sandbox/blob/main/LICENSE)。第三方组件（three.js r128，MIT）声明见 [NOTICE.md](https://github.com/hjg12353/scene-sandbox/blob/main/NOTICE.md)。案例内容（蓝图、截图、方案数据）建议单独标注 CC BY-NC 4.0。
