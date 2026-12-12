# 建筑模块 JSON 格式（多建筑总图）

多建筑总图查看器：`dist/site_preview.html`
默认建筑：`buildings/mall_20000.json`（商城）、`buildings/sports_center.json`（体育中心）、`buildings/park_plaza.json`（公园 + 活力广场）
旧示例：`buildings/stadium_demo.json`（仅作格式示例，不进默认总图）
总图布局：`site.json`（740×520m，商城 (40,80)、体育中心 (300,80)、公园/广场 (40,240)）
生成脚本：`tools/gen_site.py`（总图）/ `tools/gen_sports_center.py`（体育中心）/ `tools/gen_park_plaza.py`（公园 + 广场）/ `tools/gen_mall_v3.py`（商城）

> 结论：**查看器不用重写**。新建筑（体育馆、办公楼、学校、停车场等）只要按这份格式提供 JSON，就能导入同一个场景。查看器负责坐标、楼层、标签、柱、场地和相机；建筑本身由模块描述。

---

## 1. 一个建筑模块的顶层字段

```json
{
  "id": "sports_center",
  "name": "体育中心",
  "W": 240.0,
  "D": 160.0,
  "x": 300.0,
  "y": 80.0,
  "roofZ": 0.0,
  "roofHole": [],
  "floors": [],
  "primitives": [],
  "env": [],
  "corridors": [],
  "ducts": [],
  "escalators": [],
  "columns": [],
  "roofItems": [],
  "meta": {}
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 唯一标识，导入重复时会自动加时间戳 |
| `name` | 是 | 建筑显示名 |
| `W` / `D` | 是 | 建筑占地宽（x 方向）/ 深（y 方向），米 |
| `x` / `y` | 否 | 在总图上的偏移，米；默认 0 |
| `roofZ` | 否 | 屋面标高；有值才生成整块屋顶板。中间开洞/异形屋面用 `primitives` 的 `poly`/`ring`，不要设 `roofZ` |
| `roofHole` | 否 | 屋顶板开洞 `[[x0,x1,y0,y1], ...]` |
| `floors` | 是 | 楼层数组，至少一层 |
| `primitives` | 否 | 任意低模体块：box / poly / cyl / ring，适合跑道、看台、罩棚、桁架、场地色块 |
| `env` | 否 | 家具/设备低模（固定 box） |
| `corridors` | 否 | 通道地面带 |
| `ducts` | 否 | 排烟/管井 |
| `escalators` | 否 | 扶梯斜面 |
| `columns` | 否 | 结构柱点位 |
| `roofItems` | 否 | 屋顶设备/绿化/光伏 |
| `meta` | 否 | 说明性指标（面积/座位/结构），查看器不渲染 |

坐标约定：建筑局部坐标 `x∈[0,W]`、`y∈[0,D]`、`z` 为标高；查看器把整栋建筑平移到总图 `(x,y)`。

---

## 2. floors 楼层

```json
{
  "key": "1F",
  "z": 0.0,
  "h": 6.0,
  "holes": [],
  "autoSlab": true,
  "autoFacade": false,
  "slabRects": [[0,240,0,160]],
  "facades": [{"x0":0,"x1":240,"y0":-0.25,"y1":0.25,"z0":0,"z1":6,"glass":true}],
  "zones": [["足球场", [40,140,36,104], "#8fbf6f"]],
  "units": [],
  "cores": [["主入口", [80,100,0,6], "#4b5a63"]],
  "labels": [{"t":"足球场","fl":"1F","x":90,"y":70,"z":1.2,"s":0.8}],
  "pax": [],
  "goods": []
}
```

| 字段 | 说明 |
|---|---|
| `key` | 楼层名，如 `B1`/`1F`/`2F`/`3F` |
| `z` | 楼板顶标高；楼层体量从 `z` 到 `z+h` |
| `h` | 层高，米 |
| `holes` | 楼板洞 `[[x0,x1,y0,y1], ...]`，中庭/坡道用 |
| `autoSlab` | 默认 `true`=按 W×D 生成整块楼板；`false` 时按 `slabRects` 生成（异形/局部楼层，如体育中心 2F） |
| `slabRects` | `autoSlab:false` 时的楼板矩形列表 `[[x0,x1,y0,y1], ...]` |
| `autoFacade` | 默认 `true`=按 W×D 生成四面外墙；`false` 时外墙由 `primitives` 的 `facade` 层提供（体育中心） |
| `facades` | 可选，显式外墙板 `{x0,x1,y0,y1,z0,z1,glass,c}` |
| `zones` | 区域色块；两种写法都支持：`[name,[x0,x1,y0,y1],color]` 或 `{name,x0,x1,y0,y1,c}` |
| `units` | 店铺/车位单元：`{x0,x1,y0,y1,c}`；非 B1 会自动生成 2.1m 店墙 + 招牌带 |
| `cores` | 核心筒/楼梯/电梯/卫生间；`[name,[x0,x1,y0,y1],color]` 或对象 |
| `labels` | 文字标签：`{t,fl,x,y,z,s}` |
| `pax` | 客流折线：`[[x,y],[x,y], ...]` |
| `goods` | 货流折线：`[[x,y],[x,y], ...]` |

### zones 示例（商城 1F）

```json
"zones": [
  {"name":"超市 5,000","x0":0,"x1":84,"y0":84,"y1":142.8,"c":"#d9a441"},
  {"name":"零售 4,000","x0":0,"x1":84,"y0":42,"y1":84,"c":"#e8c07a"}
]
```

### units 示例（2F 餐饮小铺）

```json
"units": [
  {"x0":0,"x1":8.4,"y0":84,"y1":92.4,"c":"#d8b06a"},
  {"x0":8.4,"x1":16.8,"y0":84,"y1":92.4,"c":"#e2a07a"}
]
```

---

## 3. primitives 任意体块（体育馆/异形建筑）

查看器支持三种低模体块：

### box

```json
{"t":"box","x0":40,"x1":140,"y0":36,"y1":104,"z0":0.1,"z1":0.35,"c":"#7fb069"}
```

### cyl（圆柱，用于灯柱/柱子/旗杆）

```json
{"t":"cyl","x":8,"y":8,"r":1.2,"z0":0,"z1":18,"c":"#b9bdc1"}
```

### ring（圆环，用于看台/罩棚/圆形广场）

```json
{"t":"ring","x":90,"y":70,"r0":48,"r1":60,"sx":1.18,"sy":1.0,"z0":0.1,"z1":0.32,"c":"#c96b4a"}
```

| 字段 | 说明 |
|---|---|
| `r0` / `r1` | 内半径 / 外半径 |
| `sx` / `sy` | x/y 方向缩放，做椭圆 |
| `z0` | 放置标高（环平躺在 z0） |
| `op` | 透明度，罩棚可用 0.4–0.5 |

### poly（多边形，体育中心跑道/内场/标线核心）

```json
{"t":"poly","outer":[[40,80],[120,60],[200,80],[120,100]],
 "holes":[[[100,78],[140,78],[140,82],[100,82]]],
 "z":0.09,"th":0.05,"c":"#c2643f","op":0.5,"layer":"track","fl":"1F"}
```

| 字段 | 说明 |
|---|---|
| `outer` | 外轮廓 `[[x,y], ...]`，逆时针，≥3 点 |
| `holes` | 洞（内轮廓）数组，每个也是 `[[x,y], ...]`；形状自动三角化 |
| `z` | 平放标高；`th` 有值时从 `z` 向上拉伸 |
| `th` | 可选，厚度（米）；不填就是零厚度面片 |
| `c` | 颜色 |
| `op` | 可选，透明度 0–1 |

`poly` 是通用形状通道：体育中心的 **400m 跑道环（外轮廓 + 内场洞）**、9 条分道线、内场草坪、投掷圈、扇形落地区、中央圆圈全部用它生成。生成器里用 `rr(x0,x1,y0,y1,r)` 生成圆角矩形（跑道两直道 + 两半圆），`circ()` 生成圆，`arc_band()` 生成弧环。

### layer / fl（图层与楼层标记）

每个 `primitive` 可带两个可选字段，查看器用它做显示控制和楼层过滤：

| 字段 | 说明 |
|---|---|
| `layer` | 图层：`site`/`field`/`track`/`mark`/`court`/`seat`/`equip`/`structure`/`light`/`roof`/`facade`。单栋查看器 `sports_preview.html` 的图层开关按它分组 |
| `fl` | 所属楼层：`1F`/`2F`/`roof`。总图查看器切楼层时，`fl` 不等于当前楼层的构件隐藏；不填=任何楼层都显示（如钢结构/灯柱/场地） |

体育馆示例（`stadium_demo.json`）用的是 box + ring + cyl 的简化写法；体育中心（`sports_center.json`）用的是 box + poly + cyl，更贴近真实跑道形状。

---

## 4. 同场显示怎么加一栋新建筑

### 方式 A：直接导入（最快，不改代码）

1. 复制 `buildings/stadium_demo.json` 作为模板；
2. 改 `id`、`name`、`W/D`、`x/y`，以及 `floors`/`primitives`；
3. 打开 `site_preview.html`；
4. 左侧“导入建筑 JSON”选这个文件；
5. 建筑会按 `x/y` 放到总图里，自动出现在“建筑”列表。

### 方式 B：固定进总图（适合正式场景）

1. 把 JSON 放进 `buildings/`；
2. 在 `site.json` 的 `buildings` 里登记 `id/name/file/x/y/W/D`；
3. 修改 `gen_site.py` 里的 `SITE_DATA`，把新模块加入；
4. 重新运行 `python gen_site.py`，生成新的 `site_preview.html`。

### 方式 C：写一个小生成器

商城和体育中心都是这种方式：`gen_mall_v3.py` / `gen_sports_center.py` 各自输出 `DATA`，`gen_site.py` 把它们当模块。新建筑写一个 `gen_xxx.py` 输出同样的 JSON 即可，查看器不用改。

---

## 5. 什么时候需要改查看器

| 需求 | 是否需要改查看器 |
|---|---|
| 再加一栋方盒子/体育馆/停车楼/学校 | 不需要，提供 JSON 即可 |
| 建筑有异形屋面/跑道/看台/罩棚 | 不需要，用 `primitives` 的 box/poly/cyl/ring |
| 异形/局部楼层（2F 夹层、局部平台） | 不需要，用 `autoSlab:false` + `slabRects` |
| 需要电梯/扶梯/管井/店墙/招牌带 | 不需要，已有 `escalators/ducts/units` |
| 需要精细 BIM / 真实材质 / 动画 | 需要，当前是低模数据格式；可另加 glTF/GLB 加载器 |
| 需要结构计算/消防模拟 | 不适用，这是可视化沙盘 |

当前格式是**低模、数据驱动**的，优点是可编辑、可批量生成、单文件离线；不适合直接承载 Revit/IFC 级模型。如果以后要导入真实 BIM，建议在查看器里加一个 `GLTFLoader`，把 `.glb` 作为另一类建筑模块，和现在的 JSON 模块并列。

---

## 6. 商城模块示例

`buildings/mall_20000.json` 顶层：

```json
{
  "id": "mall_20000",
  "name": "商业综合体",
  "W": 142.8,
  "D": 142.8,
  "x": 30.0,
  "y": 80.0,
  "roofZ": 13.5,
  "roofHole": [[84,142.8,42,84]],
  "floors": [ ... B1 / 1F / 2F / 3F ... ],
  "env": [ ... 超市货架/餐桌/书架/电竞桌 ... ],
  "corridors": [ ... ],
  "ducts": [ ... ],
  "escalators": [ ... ],
  "columns": [ ... ],
  "roofItems": [ ... ]
}
```

---

## 7. 体育中心模块示例

`buildings/sports_center.json`（323 KB，1,502 个低模构件，由 `gen_sports_center.py` 生成）：

```json
{
  "id": "sports_center",
  "name": "体育中心",
  "W": 240.0,
  "D": 160.0,
  "x": 300.0,
  "y": 80.0,
  "roofZ": 0.0,
  "floors": [ ... 1F / 2F ... ],
  "primitives": [ ... poly 跑道 / box 看台 / poly 标线 / cyl 灯柱 / box 桁架 ... ],
  "meta": {"footprint":"240×160m = 38,400㎡", "gfa":"44,400㎡", "far":"0.67"}
}
```

### 关键坐标（建筑局部，米）

| 项目 | 数值 |
|---|---|
| 中央赛场中心 | (120, 80) |
| 跑道外廓 | x 31.545–208.455 / y 33.74–126.26（176.91×92.52） |
| 内场 | x 41.305–198.695 / y 43.5–116.5（157.39×73，圆角 36.5） |
| 足球场 | x 67.5–172.5 / y 46–114（105×68） |
| 北馆（羽毛球） | y 126.26–160，球场面在 y 138.6–154.3，2 排 ×4 列 |
| 南馆（排球） | y 0–33.74，4 片，x 30–78 / 150–198 |
| 东馆（网球） | x 208.455–240，球场 x 218.7–229.7 / y 45–68.8、91–114.8 |
| 西馆（乒乓球） | x 0–31.545，16 台 4×4 |
| 2F 配套 | 四角 + 西侧夹层（0–31.545 / 33.74–89.0），约 6,000㎡ |
| 屋面 | 四馆 12m，中央 24m（出挑 5m） |

### 生成与查看

```powershell
python gen_sports_center.py     # → buildings/sports_center.json + sports_preview.html
python gen_site.py              # → site_preview.html + site.json（含体育中心）
```

单栋查看器 `sports_preview.html` 支持 URL 参数：

| 参数 | 说明 |
|---|---|
| `?floor=1F` / `2F` / `roof` / `all` | 楼层/屋面视图 |
| `?cam=plan` / `near` / `detail` / `south` | 相机预设 |
| `?layers=-roof,-structure` | 关闭指定图层（屋面/外墙/场地/标线/球馆/座椅/内装/钢结构/灯柱/场地台阶） |
| `?ui=0` | 隐藏左侧面板（做对比图用） |

商城、体育中心、公园/广场在同一个 `site_preview.html` 里，分别位于 `(40,80)`、`(300,80)`、`(40,240)`；总图 740×520m。

公园/广场模块 `park_plaza`：W=660、D=260，`primitives` 全部带 `layer`（ground/lawn/water/plaza/pav/play/tree/light/extra），单栋查看器 `park_preview.html` 的图层开关按它分组；总图里用 `?shadow=1`（开阴影；默认关） 可在弱显卡下关闭阴影。

