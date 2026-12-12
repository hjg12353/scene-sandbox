---
name: scene-sandbox
description: 用一份场景描述（scene.json）产出可评审的三维沙盘：方案蓝图 PNG、离线查看器 HTML、GLB 模型。当用户要做用地规划/建筑群布局/园区或场馆的体量与平面预览、导入红线（GeoJSON/坐标）、出分层平面图、排查场景性能，或需要把方案交给别人看时使用。
---

# 场景沙盘（scene-sandbox）

把"想法/用地/布局"变成三样别人能看的东西：**蓝图 PNG**、**离线查看器 HTML**、**GLB**。
不绑定内容——学校、医院、展馆、厂区、公园、商业体，都只是换 `scene.json` 里的坐标和构件。

## 先确认环境

```bash
python kit/doctor.py     # 一次检查：Python / Pillow / numpy / three.js / 示例
```

缺什么它会直接给安装命令（一般是 `pip install pillow numpy`）。
整个流程**离线**，不需要联网、不需要起服务器。

## 五步流程

**输出约定：每个场景一个目录 `out/<场景id>/`，固定四个文件**（把 `my-site` 换成你的场景名）：

```
out/my-site/
├── scene.json      # 场景数据
├── plan.png        # 蓝图
├── viewer.html     # 离线查看器
└── model.glb       # GLB
```

```bash
# 1) 有红线就先导入；没有就直接写 scene.json
python kit/import_site.py 用地.geojson -o out/my-site/scene.json --name "项目名"

# 2) 校验（写错了会指出具体字段，别跳过）
python kit/validate.py out/my-site/scene.json

# 3) 蓝图：单层 / 分层平面图（多楼层自动）
python kit/plan.py out/my-site/scene.json -o out/my-site/plan.png --dims --grid 20

# 4) 离线查看器（单文件，双击可开）
python kit/viewer.py out/my-site/scene.json -o out/my-site/viewer.html

# 5) GLB（Blender / Unreal / Unity / three.js）
python kit/export_glb.py out/my-site/scene.json -o out/my-site/model.glb
```

**不要**把所有场景都写成 `out/site.json`、`out/plan.png`——第二个场景会覆盖第一个。
一个场景一个目录，目录名就是场景名。

kit 的位置：本 skill 的 `kit/` 目录（自包含，不依赖原仓库）。
如果用户的项目里已经有 `kit/`，直接用项目里的，别复制。

## 工作流

1. **先问清楚**：用地多大、要几层、主要功能分区、有没有红线/坐标。
2. **优先红线**：有 GeoJSON/坐标就用 `import_site.py`，别手抄边界。
3. **先出蓝图**：蓝图是给人在评审时看的，先确认布局再堆细节。
4. **再出查看器**：确认体量、楼层、图层。
5. **最后 GLB**：要进引擎/Blender 时才导。
6. **每步都要验证**：`validate` → 打开看 → 截图。

## 上下文纪律（很重要）

- 一次只读**一个** reference 或 recipe，不要全读
- **不要读**生成的 `out/**/*.html`（单文件 600KB+），验证靠运行命令 + 看截图
- 改代码前先 `grep` 定位，不整文件读
- `out/` 是生成物，不要提交

## 常见任务

| 任务 | 看这个 |
|---|---|
| 从零做一个新场景 | `recipes/new-scene.md` |
| 有红线/坐标要导入 | `recipes/import-redline.md` |
| 在已有场景上加一栋楼 | `recipes/add-building.md` |
| 调布局（移动/改尺寸/换颜色） | `recipes/layout-edit.md` |
| 场景太大、卡 | `recipes/tune.md` |
| 报错/图不对 | `recipes/troubleshoot.md` |

## 数据格式

`scene.json` 的完整字段见 `references/spec.md`；常用最小结构：

```json
{
  "id": "demo", "name": "示例", "W": 160, "D": 110, "slab": false,
  "meta": {"用地": "1.76ha"},
  "floors": [{"key": "1F", "z": 0,
    "zones": [["草坪", [20, 100, 10, 60], "#a9cf8d"]],
    "labels": [{"t": "草坪", "x": 60, "y": 35, "z": 2}]}],
  "primitives": [
    {"t": "box", "x0": 20, "x1": 60, "y0": 10, "y1": 40, "z0": 0, "z1": 6, "c": "#e6e3da", "layer": "massing"}
  ]
}
```

## 验收清单

- [ ] `validate` 通过（0 错误）
- [ ] 蓝图有标题、比例尺、指北针、指标
- [ ] 查看器能打开、图层/楼层开关正常；`draw call` 应明显小于构件数（≈ 颜色数 × 楼层数）
- [ ] 多楼层时出的是分层平面图，不是叠在一起
- [ ] GLB 能导入（顶点/面数已打印）

## 边界

- 低模、数据驱动；不做 BIM/施工图，不做结构计算
- 目前只有纯色材质，没有贴图/UV
- 平地，没有地形高程
- 蓝图是方案示意，不是施工图
