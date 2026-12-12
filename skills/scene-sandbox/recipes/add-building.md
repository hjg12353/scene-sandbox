# 在已有场景上加一栋楼

## 1. 选位置

在原 scene.json 里找一块空地，确定 `x0..x1`、`y0..y1`。别压到已有构件上
（可以先用 `validate` 跑一遍，再看蓝图）。

## 2. 加体量

```python
{"t": "box", "x0": 70, "x1": 110, "y0": 30, "y1": 54,
 "z0": 0, "z1": 12, "c": "#e6e3da", "layer": "massing"}
```

**不要**用实心大盒——平面图上会盖住楼层区域。用四面 0.4m 薄墙：

```python
WALL = "#e6e3da"
for (x0,x1,y0,y1) in [(70,110.4,30,30.4),(70,110.4,53.6,54),(70,70.4,30,54),(110,110.4,30,54)]:
    prims.append({"t":"box","x0":x0,"x1":x1,"y0":y0,"y1":y1,"z0":0,"z1":12,"c":WALL,"layer":"massing"})
```

## 3. 加楼层

```json
{"key": "1F", "z": 0, "zones": [["大厅", [70, 90, 30, 54], "#e8e2d5"]], "labels": [...]}
```

## 4. 验证

```bash
python kit/validate.py out/my-site/scene.json
python kit/plan.py out/my-site/scene.json -o out/my-site/plan.png
```

分层平面图里新楼层应出现在对应格子，面积数字要合理。
