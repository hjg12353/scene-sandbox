# 场景套件（kit）

把一份**场景描述**（`scene.json`）变成两样东西：

1. **方案蓝图**（PNG）：平面 + 指标 + 图例 + 比例尺
2. **离线查看器**（单文件 HTML）：双击就开，可旋转、按图层/楼层查看、按 F 漫游

不绑定内容：商城、体育馆、公园、学校、医院、展馆、厂区……只是换掉 `scene.json` 里的坐标和构件。

## 两种用法

**仓库里：**

```bash
python kit/doctor.py
python kit/plan.py examples/minimal/scene.json -o out/minimal/plan.png
```

**pip 安装后：**

```bash
pip install .
scene-doctor
scene-plan examples/minimal/scene.json -o out/minimal/plan.png
```

## 三步上手

```bash
# 1) 生成一个最小示例
python examples/minimal/make_scene.py

# 2) 先校验（写错了会指出具体字段）
python kit/validate.py examples/minimal/scene.json

# 3) 出蓝图（--floor 选层，--zmax 做“地面层平面”）
python kit/plan.py examples/minimal/scene.json -o out/minimal/plan.png

# 4) 出查看器（单文件，离线）
python kit/viewer.py examples/minimal/scene.json -o out/minimal/viewer.html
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

## 红线导入

已有用地边界（GeoJSON 或坐标表）时，先把红线变成场景：

```bash
python kit/import_site.py 红线.geojson -o out/my-site/scene.json --name "某地块"
python kit/import_site.py 坐标.json   -o out/my-site/scene.json   # [[x,y],...] 或 [[lon,lat],...]
```

- 支持 `FeatureCollection / Feature / Polygon / MultiPolygon`，也支持纯坐标数组
- 经纬度自动转局部米（等距近似）；`--unit m` 可强制按米
- 输出带用地面积、周长、红线描边和标签的 `scene.json`，之后在上面加建筑即可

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

## 校验

```bash
python kit/validate.py scene.json          # 有错返回码 1，可直接进 CI
python kit/validate.py scene.json --strict # 未知 layer 也算错误
```

会检查：尺寸是否为数字且为正、矩形是否退化、颜色是否为 `#RRGGBB`、多边形是否 ≥3 点、
楼层名是否重复、`site.json` 引用的文件是否存在。报错带路径，例如
`primitives[12].x1: 缺少或不是数字`。

## 出图选项

```bash
python kit/plan.py scene.json                      # 多楼层时自动出“分层平面图”，每层一格
python kit/plan.py scene.json --sheet              # 强制分层平面图
python kit/plan.py scene.json --floor 2F           # 只画 2F 的区域/单元/标签
python kit/plan.py scene.json --floor all          # 各层叠加
python kit/plan.py scene.json --zmax 3             # 跳过 3m 以上的构件（屋面、树冠）
python kit/plan.py scene.json --dims               # 总尺寸（宽/深）
python kit/plan.py scene.json --grid 20            # 20m 网格
python kit/plan.py scene.json --size 3000x2000     # 画布尺寸
```

分层平面图：每层一格，标题带该层名称和面积（区域 + 单元 + 核心筒），每格有自己的比例尺；
超过 4 层会自动排成多行，最后一行的不足格会居中。

自定义尺寸：在 scene.json 里写 `"dims": [{"a":[0,0],"b":[120,0],"t":"120m"}]`。

## 自检

```bash
python kit/selftest.py     # 套件流程：生成 → 校验 → 蓝图 → 查看器 → 分层图 → GLB → 红线
python tests/run.py        # 仓库回归测试（含方言字段、GLB 面积、注入）
```

校验 → 蓝图 → 查看器 → 红线导入 全流程跑一遍，失败返回码非 0（可接 CI）。

## 导出 GLB

```bash
python kit/export_glb.py scene.json -o out/my-site/model.glb
```

- 零额外依赖：只用 numpy + 标准库，直接写 glTF 2.0 二进制
- 几何按"图层 + 颜色"合并成 primitive，材质自动建（sRGB → 线性）
- 坐标自动从 Z-up 转 glTF 的 Y-up，Blender / Unreal / Unity / three.js 可直接打开
- 包含：楼层区域、单元、核心筒、所有 primitives；不包含标签文字
- 顶点/三角面数会打印出来，便于控制面数

实测：最小示例 1,171 三角面 / 66 KB；2,341 构件的压力场景 50,882 三角面 / 2.6 MB。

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

## 性能

查看器内置实例化合批（盒子 / 圆柱按材质分组）：

| 场景 | 构件数 | draw call |
|---|---|---|
| 最小示例 | 37 | 23 |
| 压力测试（30×24 街区 + 300 棵树） | 2,341 | **6** |

带 `op`（透明）或 `fl`（楼层标记）的构件不走合批，仍单独绘制。

## 已知边界

- 查看器目前是低模、数据驱动；真实 BIM 需另加 glTF/IFC 加载
- 单文件 HTML 约 650–880 KB（three.js 内联），场景越大 JSON 越大
- 蓝图是示意性平面，不做尺寸标注链和施工图级详图
