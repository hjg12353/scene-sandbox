# 命令速查

所有命令在项目根目录执行，`kit/` 是套件目录。

## import_site.py — 红线导入

```bash
python kit/import_site.py 用地.geojson -o out/my-site/scene.json --name "项目名"
python kit/import_site.py 坐标.json   -o out/my-site/scene.json
```

| 参数 | 说明 |
|---|---|
| `--name` | 场景名 |
| `--margin` | 四周留白，默认 6m |
| `--unit auto|geo|m` | 坐标系，默认自动判断 |
| `--fill` / `--edge` | 用地填充色 / 红线色 |
| `--no-outline` | 不画红线描边 |

支持 `FeatureCollection / Feature / Polygon / MultiPolygon` 和纯坐标数组。

## validate.py — 校验

```bash
python kit/validate.py scene.json
python kit/validate.py scene.json --strict
```

有错返回码 1，报错带路径（如 `primitives[12].x1`）。

## plan.py — 蓝图

```bash
python kit/plan.py scene.json -o out/my-site/plan.png
```

| 参数 | 说明 |
|---|---|
| `--floor 2F` | 只画某层 |
| `--floor all` | 各层叠加（不推荐，多用分层图） |
| `--sheet` | 强制分层平面图（多楼层默认就出） |
| `--zmax 3` | 跳过 3m 以上的构件（地面层平面） |
| `--dims` | 画总尺寸 |
| `--grid 20` | 20m 网格 |
| `--size 2400x1600` | 画布尺寸 |

## viewer.py — 离线查看器

```bash
python kit/viewer.py scene.json -o out/my-site/viewer.html
```

单文件 HTML（three.js 内联），双击可开。支持 scene.json / site.json。

## export_glb.py — GLB

```bash
python kit/export_glb.py scene.json -o out/my-site/model.glb
```

纯 numpy 实现，零额外依赖。会打印顶点/三角面/材质数。

## selftest.py — 自检

```bash
python kit/selftest.py
```

生成 → 校验 → 蓝图 → 查看器 → 分层图 → GLB → 红线，全流程跑一遍。
