# -*- coding: utf-8 -*-
"""总图布局：三个模块 + 旧体育馆示例 + 场地尺寸。"""
from mall.data import DATA as MALL
from sports.module import DATA as SPORT
from park.module import DATA as PARK

MALL = dict(MALL)
MALL.update(dict(id="mall_20000", name="商业综合体", x=40.0, y=80.0,
                 D=MALL.get("D", 142.8), roofZ=13.5, roofHole=[84, 142.8, 42, 84]))

SPORT = dict(SPORT)
SPORT.update(dict(x=300.0, y=80.0))

PARK = dict(PARK)
PARK.update(dict(x=40.0, y=240.0))

STADIUM = dict(
    id="stadium_demo", name="体育馆", W=180.0, D=140.0, x=230.0, y=80.0, roofZ=0.0,
    floors=[dict(
        key="1F", z=0.0, h=6.0, holes=[], units=[], pax=[], goods=[],
        zones=[
            ("足球场", (40, 140, 36, 104), "#8fbf6f"),
            ("400m 跑道", (30, 150, 26, 114), "#c96b4a"),
            ("北看台", (0, 180, 0, 26), "#b9c4d0"),
            ("南看台", (0, 180, 114, 140), "#b9c4d0"),
            ("西看台", (0, 26, 26, 114), "#b9c4d0"),
            ("东看台", (154, 180, 26, 114), "#b9c4d0"),
            ("环廊/观众厅", (0, 180, 0, 140), "#f0eadc"),
            ("后勤/设备", (0, 26, 0, 26), "#a8b5a2"),
            ("媒体/转播", (154, 180, 0, 26), "#a8b5a2"),
        ],
        cores=[
            ("主入口", (80, 100, 0, 6), "#4b5a63"),
            ("器材库", (0, 14, 60, 80), "#a8b5a2"),
            ("媒体间", (166, 180, 60, 80), "#a8b5a2"),
        ],
        labels=[
            dict(t="体育馆", fl="1F", x=90, y=70, z=16.0, s=1.1),
            dict(t="足球场", fl="1F", x=90, y=70, z=1.2, s=0.8),
            dict(t="400m 跑道", fl="1F", x=90, y=22, z=1.2, s=0.75),
            dict(t="南看台", fl="1F", x=90, y=132, z=7.0, s=0.75),
            dict(t="主入口", fl="1F", x=90, y=-5, z=7.0, s=0.8),
        ],
    )],
    primitives=[
        dict(t="box", x0=40, x1=140, y0=36, y1=104, z0=0.1, z1=0.35, c="#7fb069"),
        dict(t="box", x0=89.4, x1=90.6, y0=36, y1=104, z0=0.36, z1=0.39, c="#f2f2ee"),
        dict(t="ring", x=90, y=70, r0=14, r1=14.8, sx=1.2, sy=1.0, z0=0.36, z1=0.39, c="#f2f2ee"),
        dict(t="box", x0=40, x1=140, y0=35.4, y1=36.0, z0=0.36, z1=0.39, c="#f2f2ee"),
        dict(t="box", x0=40, x1=140, y0=104, y1=104.6, z0=0.36, z1=0.39, c="#f2f2ee"),
        dict(t="box", x0=39.4, x1=40.0, y0=36, y1=104, z0=0.36, z1=0.39, c="#f2f2ee"),
        dict(t="box", x0=140, x1=140.6, y0=36, y1=104, z0=0.36, z1=0.39, c="#f2f2ee"),
        dict(t="box", x0=38.8, x1=39.9, y0=64, y1=76, z0=0.36, z1=2.6, c="#f2f2ee"),
        dict(t="box", x0=140.1, x1=141.2, y0=64, y1=76, z0=0.36, z1=2.6, c="#f2f2ee"),
        dict(t="ring", x=90, y=70, r0=48, r1=60, sx=1.18, sy=1.0, z0=0.1, z1=0.32, c="#c96b4a"),
        dict(t="box", x0=0, x1=180, y0=0, y1=26, z0=0.32, z1=6.2, c="#b9c4d0"),
        dict(t="box", x0=0, x1=180, y0=114, y1=140, z0=0.32, z1=6.2, c="#b9c4d0"),
        dict(t="box", x0=0, x1=26, y0=26, y1=114, z0=0.32, z1=6.2, c="#b9c4d0"),
        dict(t="box", x0=154, x1=180, y0=26, y1=114, z0=0.32, z1=6.2, c="#b9c4d0"),
        dict(t="ring", x=90, y=70, r0=36, r1=92, sx=1.1, sy=1.0, z0=11.4, z1=12.0, c="#f2eee6", op=0.42),
        dict(t="cyl", x=8, y=8, r=1.2, z0=0, z1=18, c="#b9bdc1"),
        dict(t="cyl", x=172, y=8, r=1.2, z0=0, z1=18, c="#b9bdc1"),
        dict(t="cyl", x=8, y=132, r=1.2, z0=0, z1=18, c="#b9bdc1"),
        dict(t="cyl", x=172, y=132, r=1.2, z0=0, z1=18, c="#b9bdc1"),
        dict(t="box", x0=84, x1=96, y0=134, y1=140, z0=11.0, z1=12.2, c="#4b5a63"),
    ],
    columns=[], roofItems=[], env=[], corridors=[], ducts=[], escalators=[],
)

SITE_DATA = dict(site=dict(W=740.0, H=520.0), buildings=[MALL, SPORT, PARK])
