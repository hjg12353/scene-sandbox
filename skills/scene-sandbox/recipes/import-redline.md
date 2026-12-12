# 红线导入

## 1. 确认数据

GeoJSON（`Polygon` / `MultiPolygon`）或坐标数组 `[[x,y],...]`。
经纬度会自动识别并转局部米；如果是投影坐标（米），加 `--unit m`。

## 2. 导入

```bash
python kit/import_site.py 用地.geojson -o out/my-site/scene.json --name "某地块"
```

输出会带：用地填充、红线描边、面积/周长指标、名称标签。

## 3. 在红线上布置

编辑 `out/my-site/scene.json`，往 `primitives` 里加建筑体量、道路；需要楼层就加 `floors`。
坐标原点在用地左下方（含 `--margin` 留白，默认 6m）。

## 4. 出图

```bash
python kit/validate.py out/my-site/scene.json
python kit/plan.py out/my-site/scene.json -o out/my-site/plan.png --dims --grid 20
```

## 注意

- 红线是 `poly`，多层 `poly` 也支持（Multipolygon）
- 要加退线/建筑控制线，就再叠一个 `poly` + `layer: "site"`
- 面积是平面投影，不扣绿地/道路
