# -*- coding: utf-8 -*-
"""体育中心 · 组装建筑模块（楼层 / 标签 / 构件）。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band
from .ground import build_ground
from .shell import build_base_volume, build_facade_detail, build_site
from .track import build_track_detail, build_pitch
from .courts import build_badminton, build_volleyball, build_tennis, build_tabletennis
from .structure import build_structure, build_roof_detail, build_plinth
from .interior import build_interior, build_entrances

def build_module(level="low"):
    m = Mod()
    build_ground(m)
    build_base_volume(m)
    build_plinth(m)
    if level == "low":
        build_track_detail(m)
        build_pitch(m)
        build_badminton(m)
        build_volleyball(m)
        build_tennis(m)
        build_tabletennis(m)
        build_structure(m)
        build_roof_detail(m)
        build_facade_detail(m)
        build_site(m)
        build_interior(m)
        build_entrances(m)

    # ---- 楼层
    f1 = dict(
        key="1F", z=0.0, h=H1, holes=[], autoSlab=True, autoFacade=False,
        zones=[
            ("北馆 · 羽毛球", (TX0, TX1, TY1, D), C_N),
            ("南馆 · 排球", (TX0, TX1, 0.0, TY0), C_S),
            ("东馆 · 网球", (TX1, W, TY0, TY1), C_E),
            ("西馆 · 乒乓球", (0.0, TX0, TY0, TY1), C_W),
            ("西南 · 票务/安检", C_SW, C_CORNER),
            ("东南 · 更衣/淋浴", C_SE, C_CORNER),
            ("西北 · 器材/急救", C_NW, C_CORNER),
            ("东北 · 媒体/办公", C_NE, C_CORNER),
            ("南入口大厅", (104.0, 136.0, 0.0, TY0), C_LOBBY),
            ("中央赛场 · 跑道/足球场", (TX0, TX1, TY0, TY1), "#e6e0d0"),
        ],
        units=[], cores=[], pax=[], goods=[],
        labels=[
            dict(t="体育中心", fl="1F", x=120, y=80, z=27.0, s=1.35),
            dict(t="105×68m 足球场", fl="1F", x=120, y=80, z=1.6, s=0.85),
            dict(t="标准 400m 八道跑道", fl="1F", x=120, y=120.0, z=1.4, s=0.75),
            dict(t="北馆 · 羽毛球 8 片", fl="1F", x=102, y=153.0, z=3.4, s=0.72),
            dict(t="南馆 · 排球 4 片", fl="1F", x=60, y=31.0, z=3.4, s=0.72),
            dict(t="东馆 · 网球 2 片", fl="1F", x=224, y=40.0, z=3.4, s=0.72),
            dict(t="西馆 · 乒乓球 16 台", fl="1F", x=15.5, y=120.0, z=3.4, s=0.72),
            dict(t="南主入口", fl="1F", x=120, y=-4.0, z=7.4, s=0.8),
            dict(t="东入口", fl="1F", x=247, y=80, z=7.2, s=0.7),
            dict(t="西入口", fl="1F", x=-7, y=80, z=7.2, s=0.7),
            dict(t="北运动员入口", fl="1F", x=120, y=166, z=7.2, s=0.7),
            dict(t="票务/安检", fl="1F", x=15.5, y=17.0, z=2.6, s=0.62),
            dict(t="更衣/淋浴", fl="1F", x=224, y=17.0, z=2.6, s=0.62),
            dict(t="北看台 1,000 座", fl="1F", x=120, y=128.5, z=5.2, s=0.62),
            dict(t="南看台 1,000 座", fl="1F", x=120, y=31.5, z=5.2, s=0.62),
        ],
    )
    f2 = dict(
        key="2F", z=H1, h=H2, holes=[], autoSlab=False, autoFacade=False,
        slabRects=[list(C_SW), list(C_SE), list(C_NW), list(C_NE),
                   [MEZZ_X0, MEZZ_X1, MEZZ_Y0, MEZZ_Y1]],
        zones=[
            ("西南 · 票务办公", C_SW, C_CORNER),
            ("东南 · 健身", C_SE, C_CORNER),
            ("西北 · 医疗/康复", C_NW, C_CORNER),
            ("东北 · 媒体/转播", C_NE, C_CORNER),
            ("2F 夹层 · 健身/咖啡/办公", (MEZZ_X0, MEZZ_X1, MEZZ_Y0, MEZZ_Y1), "#f2eee0"),
        ],
        units=[], cores=[], pax=[], goods=[],
        labels=[
            dict(t="2F 配套 6,000㎡", fl="2F", x=15.8, y=61.0, z=9.0, s=0.72),
            dict(t="健身", fl="2F", x=224, y=17.0, z=9.2, s=0.7),
            dict(t="票务办公", fl="2F", x=15.5, y=17.0, z=9.2, s=0.7),
            dict(t="医疗/康复", fl="2F", x=15.5, y=143.0, z=9.2, s=0.7),
            dict(t="媒体/转播", fl="2F", x=224, y=143.0, z=9.2, s=0.7),
        ],
    )

    module = dict(
        id="sports_center", name="体育中心",
        W=W, D=D, x=0.0, y=0.0, roofZ=0.0, roofHole=[],
        floors=[f1, f2],
        primitives=m.prims,
        env=[], corridors=[], ducts=[], escalators=[], columns=[], roofItems=[],
        meta=dict(
            level=level,
            site="300×220m",
            footprint="240×160m = 38,400㎡",
            gfa="44,400㎡（1F 38,400 + 2F 6,000）",
            far="0.67",
            track="400m / 8 道 / 内径 36.5m / 直道 84.39m / 道宽 1.22m",
            pitch="105×68m",
            seats="南北各 1,000 座（伸缩）",
            structure="中央 177m 钢桁架 + 四馆 30m 跨",
            parking="300 辆（南/东）",
        ),
    )
    return module


DATA_BASE = build_module("base")
DATA = build_module("low")
