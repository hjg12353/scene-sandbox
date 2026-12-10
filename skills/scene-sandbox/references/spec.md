# scene.json 格式

单位：米。`x` 向右、`y` 向上（平面朝北）、`z` 是标高。

## 顶层

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 唯一标识 |
| `name` | 是 | 显示名 |
| `W` / `D` | 是 | 场地宽 / 深（米） |
| `slab` | 否 | 是否自动补底板，默认 `true`；纯场地设 `false` |
| `meta` | 否 | 指标键值对（蓝图右侧直接显示） |
| `labels` | 否 | 场景级标签 `{t,x,y,z,s}` |
| `dims` | 否 | 手动尺寸 `[{a:[x,y],b:[x,y],t:"120m"}]` |
| `floors` | 否 | 楼层/分区数组 |
| `primitives` | 否 | 构件数组 |

## floors

```json
{"key":"1F","z":0,"slab":true,
 "zones":[["大厅",[20,34,30,54],"#e8e2d5"]],
 "units":[{"x0":34,"x1":40,"y0":30,"y1":40,"c":"#d8b06a"}],
 "cores":[["电梯",[30,34,44,50],"#4b5a63"]],
 "labels":[{"t":"大堂","x":27,"y":42,"z":1,"s":0.8}]}
```

- `zones` 支持 `[名称, [x0,x1,y0,y1], 颜色]` 或 `{name,x0,x1,y0,y1,c}`
- `units` 是单元（店铺/车位/房间），只有矩形
- `cores` 是核心筒/竖向交通，画成高 4m 的体块
- `labels` 的 `z` 是标签高度（米），`s` 是缩放

## primitives

| 类型 | 字段 |
|---|---|
| `box` | `x0,x1,y0,y1,z0,z1,c,layer` |
| `poly` | `outer:[[x,y],...], z, c, layer`（可选 `holes`、`th`） |
| `cyl` | `x,y,r,z0,z1,c,layer`（可选 `seg`） |
| `ring` | `x,y,r0,r1,z0,z1,c,layer`（可选 `sx,sy`） |

图层建议：`site`（场地/水系/道路）、`massing`（体量）、`roof`（屋面）、`detail`（树/家具）、`label`。

## site.json（多场景）

```json
{"site":{"W":740,"H":520},
 "buildings":[{"file":"a.json","x":40,"y":80},{"file":"b.json","x":300,"y":80}]}
```

`file` 相对 site.json 所在目录；`x/y` 是左下角偏移。

## 校验会拦什么

尺寸非数字/非正、矩形退化、颜色不是 `#RRGGBB`、多边形少于 3 点、
楼层名重复、`site.json` 引用的文件不存在、未知图层（`--strict` 时算错）。
