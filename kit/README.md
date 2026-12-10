# 场景套件（kit）

把一份**场景描述**（`scene.json`）变成两样东西：

1. **方案蓝图**（PNG）：平面 + 指标 + 图例 + 比例尺
2. **离线查看器**（单文件 HTML）：双击就开，可旋转、按图层/楼层查看、按 F 漫游

不绑定内容：商城、体育馆、公园、学校、医院、展馆、厂区……只是换掉 `scene.json` 里的坐标和构件。

## 三步上手

```bash
# 1) 生成一个最小示例
python examples/minimal/make_scene.py

# 2) 出蓝图
python kit/plan.py examples/minimal/scene.json -o out/minimal_plan.png

# 3) 出查看器（单文件，离线）
python kit/viewer.py examples/minimal/scene.json -o out/minimal.html
```

不想写 Python 也可以直接写 `scene.json`（格式见 [spec.md](spec.md)）。

## 目录

```
kit/
├── kit.py        # 几何 + 构件收集器（Mod）
├── plate.py      # 蓝图版面（坐标变换 / 图例 / 指标 / 剖面）
├── scene_io.py   # 读 scene.json / site.json，统一成 {site, scenes}
├── plan.py       # scene.json → 蓝图 PNG
├── viewer.py     # scene.json → 单文件 HTML
├── scene/        # 查看器模板：template.html + app.js + fly.js
└── spec.md       # 场景格式说明
```

## 用 Mod 拼场景

```python
from kit import Mod, blob, rr, ribbon

m = Mod()
m.poly(rr(0, 160, 0, 110, 6), 0.02, "#e8ecdf", "site")      # 场地
m.box(18, 58, 44, 74, 0, 6, "#e9e6de", "massing")            # 体量
m.poly(blob(110, 70, 38, 26), 0.05, "#a9cf8d", "site")       # 草地
m.cyl(103, 89, 3.4, 2.9, 3.3, "#a9623c", "detail", seg=6)    # 亭顶
m.path([(38, 44), (38, 20), (78, 20)], 3.0, "#e9dcc4", "site")  # 道路
```

| 方法 | 说明 |
|---|---|
| `box(x0,x1,y0,y1,z0,z1,c,layer)` | 长方体（体量、铺装、屋面） |
| `poly(pts, z, c, layer, holes=…)` | 任意多边形（湖面、场地、标线） |
| `cyl(x,y,r,z0,z1,c,layer,seg=…)` | 圆柱（树、灯柱、桌） |
| `ring(x,y,r0,r1,z0,z1,c,layer)` | 圆环（跑道、环形看台） |
| `path(points,width,c,layer,z=…)` | 带状路径（道路、跑道） |

几何工具：`q / rect_pts / rr / circ / blob / ring_pts / arc_band / ribbon`。

## 图层

`layer` 决定查看器里的开关分组，建议统一用：

| layer | 用途 |
|---|---|
| `site` | 场地、铺装、水系、道路 |
| `massing` | 建筑体量 |
| `roof` | 屋面、雨棚 |
| `detail` | 树、家具、亭子、设备 |
| `label` | 需要单独控制的标注层 |

## 和 `tools/` 的关系

- `kit/` 是**通用层**：不含任何具体项目内容
- `tools/` 是**案例层**：商城 / 体育中心 / 公园广场的具体实现
- 案例可以不用 kit（历史代码），新场景建议直接用 kit

## 已知边界

- 查看器目前是低模、数据驱动；真实 BIM 需另加 glTF/IFC 加载
- 单文件 HTML 约 650 KB（three.js 内联），场景越大 JSON 越大
- 大场景（几千构件）建议参考 `tools/siteplan/app.js` 里的实例化合批
