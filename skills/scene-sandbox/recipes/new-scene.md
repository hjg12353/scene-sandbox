# 从零做一个新场景

## 1. 定尺寸

先问清楚：用地多大、主要功能、几层。比如"120×80m 的园区，一栋 3 层办公楼"。

## 2. 画场地

```python
from kit import Mod, rr

m = Mod()
m.poly(rr(0, 120, 0, 80, 5), 0.02, "#e8ecdf", "site")     # 场地
m.box(20, 60, 30, 54, 0, 6, "#e6e3da", "massing")          # 体量
m.path([(6, 6), (40, 6), (40, 26)], 3.0, "#e9dcc4", "site") # 道路
m.tree(100, 50, 2.6, 4.5)                                   # 树
```

写入 `out/my-site/scene.json` 时把 `"primitives": m.prims`、`"slab": false` 带上。

## 3. 加楼层区域

每层一个 `floors` 项，`key` 是楼层名，`z` 是标高（层高一般 3.5–4.5m）。
区域用矩形 `[x0,x1,y0,y1]`，颜色建议低饱和（评审时耐看）。

## 4. 校验 + 出图

```bash
python kit/validate.py out/my-site/scene.json
python kit/plan.py out/my-site/scene.json -o out/my-site/plan.png --dims
python kit/viewer.py out/my-site/scene.json -o out/my-site/viewer.html
```

## 注意

- 只有场地没有建筑时，`"floors": []` + `"slab": false`
- 建筑的"墙"建议用 0.4m 薄盒，不要用实心体块盖住平面
- 标签的 `z` 要比周围构件高 2–4m，否则会被挡住
