# -*- coding: utf-8 -*-
"""公园 + 活力广场 · 组装建筑模块。"""
import math

from .constants import *
from .geom import Mod, q, blob, circ, ring_pts, ribbon
from .ground import build_ground, build_promenade
from .park import build_park
from .plaza import build_plaza
from .pavilions import build_pavilions

def build_labels(floors):
    labels = [
        ("公园", 170, 200, 9.0, 1.2),
        ("活力广场", 490, 120, 9.0, 1.2),
        ("林泉听风", 56, 66, 5.4, 0.72),
        ("曲桥荷影", 94, 110, 4.2, 0.66),
        ("阳光草坡", 228, 112, 6.4, 0.72),
        ("童趣沙洲", 196, 200, 3.6, 0.66),
        ("棋亭对弈", 286, 200, 3.6, 0.66),
        ("林下健身", 84, 200, 3.2, 0.66),
        ("花境漫步", 320, 140, 3.2, 0.6),
        ("星火广场", 490, 136, 3.6, 0.72),
        ("旱喷戏水", 418, 80, 4.2, 0.62),
        ("街头滑场", 632, 130, 3.4, 0.66),
        ("云廊市集", 374, 116, 4.3, 0.6),
        ("星光舞台", 500, 224, 5.4, 0.66),
    ]
    for (t, x, y, z, s) in labels:
        floors.append(dict(t=t, fl="1F", x=x, y=y, z=z, s=s))


def build(level="low"):
    low = (level == "low")
    m = Mod()
    build_ground(m)
    build_promenade(m)
    build_park(m, low)
    build_plaza(m, low)
    if low:
        build_pavilions(m)

    labels = []
    build_labels(labels)
    floors = [dict(key="1F", z=0.0, h=6.0, holes=[], autoSlab=True, autoFacade=False,
                   zones=[], units=[], cores=[], labels=labels, pax=[], goods=[])]
    return dict(
        id="park_plaza", name="公园 + 活力广场",
        W=W, D=D, x=40.0, y=240.0, roofZ=0.0, roofHole=[],
        floors=floors, primitives=m.prims,
        env=[], corridors=[], ducts=[], escalators=[], columns=[], roofItems=[],
        meta=dict(level=level, area="14.7ha", green="66.5%",
                  loop="2.4m × 1,050m", pavilions="9 亭 + 5 廊架",
                  capacity="广场约 15,000 人"),
    )


DATA_BASE = build("base")
DATA = build("low")
