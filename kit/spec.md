# 场景格式（scene.json / site.json）

一套坐标，两样输出：蓝图 PNG 和离线查看器。长度单米，`x` 向右、`y` 向上（平面图里 y 朝北），`z` 是标高。

## 单场景

```json
{
  "id": "minimal",
  "name": "最小示例 · 社区中心",
  "W": 160, "D": 110,
  "slab": false,
  "meta": { "占地": "160×110m", "绿化率": "58%" },
  "floors": [ ... ],
  "primitives": [ ... ]
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 唯一标识（文件名建议同名） |
| `name` | 是 | 显示名 |
| `W` / `D` | 是 | 场地宽（x）/ 深（y），米 |
| `slab` | 否 | 是否自动补一块底板，默认 `true`；纯场地类场景设 `false` |
| `meta` | 否 | 指标表内容（键值对，直接显示在蓝图右侧） |
| `labels` | 否 | 场景级标签 `{t,x,y,z,s}`（不依赖楼层，红线之类没有楼层时用） |
| `dims` | 否 | 手动尺寸 `[{a:[x,y], b:[x,y], t:"120m"}]` |
| `floors` | 否 | 楼层 / 分区，见下 |
| `primitives` | 否 | 任意构件，见下 |

## floors（楼层 / 分区）

```json
{
  "key": "1F", "z": 0, "slab": true,
  "zones": [["草坪", [76, 144, 44, 96], "#a9cf8d"]],
  "units": [],
  "cores": [["入口", [34, 42, 40, 44], "#4b5a63"]],
  "labels": [{"t": "社区中心", "x": 38, "y": 59, "z": 8, "s": 1.0}]
}
```

| 字段 | 说明 |
|---|---|
| `key` | 楼层名，查看器里变成按钮（`1F` / `2F` / `B1` / `A区` 都行） |
| `z` | 楼板标高 |
| `slab` | 本层是否补底板（可覆盖场景级 `slab`） |
| `zones` | 区域色块：`[名称, [x0,x1,y0,y1], 颜色]` 或 `{name,x0,x1,y0,y1,c}` |
| `units` | 单元（店铺 / 车位 / 房间）：`{x0,x1,y0,y1,c}` |
| `cores` | 核心筒 / 入口 / 竖向交通：`[名称, 矩形, 颜色]` |
| `labels` | 文字标签：`{t, x, y, z, s}`（z 是标签高度，s 是缩放） |

## primitives（构件）

| 类型 | 字段 | 用途 |
|---|---|---|
| `box` | `x0,x1,y0,y1,z0,z1,c,layer[,op]` | 体量、铺装、屋面、家具 |
| `poly` | `outer,z,c,layer[,holes,th,op]` | 湖面、场地、标线、任意形状 |
| `cyl` | `x,y,r,z0,z1,c,layer[,seg,op]` | 树、灯柱、圆桌、柱子 |
| `ring` | `x,y,r0,r1,z0,z1,c,layer[,sx,sy,op]` | 跑道、环形看台、圆形广场 |

- `outer` / `holes`：`[[x,y], ...]`，外轮廓 + 洞
- `th`：给 `poly` 加厚度（默认 0，即平片）
- `op`：透明度 0–1
- `layer`：`site` / `massing` / `roof` / `detail` / `label`，查看器按它分组开关

## 总图（多场景）

```json
{
  "site": { "W": 740, "H": 520 },
  "buildings": [
    { "file": "a.json", "x": 40,  "y": 80 },
    { "file": "b.json", "x": 300, "y": 80 }
  ]
}
```

- `file` 相对 `site.json` 所在目录解析
- `x / y` 是场景在总图里的左下角偏移
- 也可以不写 `site`，按各场景范围自动算

## 校验

`python kit/validate.py scene.json` 会检查上面所有字段；错误信息带路径，
例如 `floors[0].zones[0].rect: 矩形退化`。

## 出图与查看

| 命令 | 作用 |
|---|---|
| `kit/plan.py scene.json` | 多楼层自动出分层平面图 |
| `kit/plan.py scene.json --floor 2F` | 只画 2F 的区域 |
| `kit/plan.py scene.json --zmax 3` | 做地面层平面（滤掉高处构件） |
| `kit/viewer.py scene.json` | 单文件离线查看器 |
| `kit/import_site.py 红线.geojson` | 用地边界 → scene.json |
| `kit/export_glb.py scene.json -o out/my-site/model.glb` | 导出 GLB（Blender/引擎） |
| `kit/selftest.py` | 全流程自检（可接 CI） |

## 约定

- 一个 `scene.json` 只描述一个场景；多个场景用 `site.json` 聚合
- 蓝图只画一层内容（各楼层区域会叠加，建议一层一个场景，或多层时只放 1F 区域）
- 查看器把 `layer` 当作开关分组，`fl` 可作为构件的楼层标记（`{"fl":"2F"}`）
