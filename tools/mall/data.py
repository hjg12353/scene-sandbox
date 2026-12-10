# -*- coding: utf-8 -*-
"""商城 · 面积/楼层数据与低模数据组装。"""
import math
import random

from make_plan_v3 import FLOORS

W = 142.8
FZ = {"B1": -4.5, "1F": 0.0, "2F": 4.5, "3F": 9.0}
H = 4.5
SLAB_T = 0.2


def rect_center(r):
    x0, x1, y0, y1 = r
    return (x0 + x1) / 2, (y0 + y1) / 2


def grid_units(rect, cell, color, out):
    x0, x1, y0, y1 = rect
    nx = max(1, int(round((x1 - x0) / cell)))
    ny = max(1, int(round((y1 - y0) / cell)))
    cw, ch = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            out.append(dict(x0=round(x0 + i * cw, 2), x1=round(x0 + (i + 1) * cw, 2),
                            y0=round(y0 + j * ch, 2), y1=round(y0 + (j + 1) * ch, 2),
                            c=color))


def build_data():
    floors = []
    for f in FLOORS:
        key = f["key"]
        z = FZ[key]
        holes = []
        if key == "1F":
            holes = [[30, 40, 124, 142.8]]
        elif key in ("2F", "3F"):
            holes = [[84, 142.8, 42, 84]]

        zones = []
        for name, r, col in f["zones"]:
            zones.append(dict(name=name, x0=r[0], x1=r[1], y0=r[2], y1=r[3], c=col))

        units = []
        # 平面里已明确的店铺（餐饮大/中店、影院厅、电竞厅等）
        for r in f.get("units", []):
            units.append(dict(x0=r[0], x1=r[1], y0=r[2], y1=r[3],
                              c=f.get("unitColor", "#d8b06a")))
        # 零售/餐饮小铺网格：按 8.4m 柱网切，形成 40–80㎡ 店铺
        if key == "1F":
            grid_units((0, 84, 42, 84), 8.4, "#d8b06a", units)
            grid_units((84, 100.8, 0, 42), 8.4, "#d8b06a", units)
            grid_units((0, 42, 0, 42), 8.4, "#e2a07a", units)
        elif key == "2F":
            grid_units((0, 84, 0, 63), 8.4, "#e0b96a", units)
            grid_units((84, 142.8, 0, 42), 8.4, "#c5a3d9", units)
            # 2F 餐饮 800 ㎡ 做 4.2m 小铺/档口（奶茶/面包/档口）
            grid_units((0, 42, 63, 84), 4.2, "#e2a07a", units)
        elif key == "3F":
            grid_units((50.4, 84, 0, 42), 8.4, "#e0b96a", units)
            grid_units((84, 142.8, 0, 42), 8.4, "#e0b96a", units)
            # 电竞 10×200㎡ 厅：西南角 50.4×42m，5×2 排列
            for i in range(5):
                for j in range(2):
                    x0 = round(i * 10.08, 2)
                    y0 = round(j * 21.0, 2)
                    units.append(dict(x0=x0, x1=round(x0 + 10.08, 2),
                                      y0=y0, y1=round(y0 + 21.0, 2),
                                      c="#5b7a91"))
        elif key == "B1":
            # 400 车位（2.4×5m），两片停车区
            for rect in [(0, 100.8, 0, 84), (0, 67.2, 84, 117.6)]:
                x0, x1, y0, y1 = rect
                cols = int((x1 - x0) // 5.2)
                rows = int((y1 - y0) // 3.0)
                for i in range(cols):
                    for j in range(rows):
                        if len(units) >= 400:
                            break
                        cx = x0 + 2.2 + i * 5.2
                        cy = y0 + 1.2 + j * 3.0
                        units.append(dict(x0=round(cx, 2), x1=round(cx + 2.4, 2),
                                          y0=round(cy, 2), y1=round(cy + 5.0, 2),
                                          c="#9fb0bd"))

        cores = []
        for name, r, col in f["cores"]:
            cores.append(dict(name=name, x0=r[0], x1=r[1], y0=r[2], y1=r[3], c=col))

        labels = []
        for name, r, col in f["zones"]:
            cx, cy = rect_center(r)
            labels.append(dict(t=name, fl=key, x=round(cx, 2), y=round(cy, 2),
                               z=round(z + 3.1, 2), s=0.9))
        if key == "1F":
            labels += [
                dict(t="南主入口", fl="1F", x=71, y=-4.0, z=6.4, s=0.8),
                dict(t="东入口", fl="1F", x=138, y=61, z=6.4, s=0.7),
                dict(t="西入口", fl="1F", x=4, y=61, z=6.4, s=0.7),
                dict(t="北货口", fl="1F", x=35, y=139, z=6.4, s=0.7),
                dict(t="超市入口", fl="1F", x=42, y=60, z=5.2, s=0.7),
                dict(t="生鲜/冷链", fl="1F", x=42, y=136, z=4.9, s=0.7),
                dict(t="收银台", fl="1F", x=42, y=87, z=4.9, s=0.7),
            ]
        if key == "2F":
            labels.append(dict(t="后厨/排烟", fl="2F", x=63, y=130, z=9.4, s=0.7))
        if key == "B1":
            labels += [
                dict(t="A区", fl="B1", x=28, y=96, z=-1.0, s=0.8),
                dict(t="B区", fl="B1", x=72, y=96, z=-1.0, s=0.8),
                dict(t="C区", fl="B1", x=34, y=128, z=-1.0, s=0.8),
            ]

        floors.append(dict(key=key, z=z, h=H, holes=holes, zones=zones,
                           units=units, cores=cores, pax=f.get("pax", []),
                           goods=f.get("goods", []), labels=labels))

    # 3F 低模内装：阅读书架/电竞桌/影厅座椅/健身器械/餐饮柜台/中庭花池
    env = []
    for yy in [86, 94, 102, 110, 118, 126, 134]:
        env.append(dict(fl="3F", x0=140.2, x1=142.6, y0=yy, y1=yy + 4.6,
                        z0=9.12, z1=11.2, c="#8a6a4a"))
    for xx in [90, 98, 106, 114]:
        env.append(dict(fl="3F", x0=xx, x1=xx + 2.4, y0=92, y1=94.4,
                        z0=9.12, z1=9.8, c="#c9b38a"))
    env.append(dict(fl="3F", x0=88, x1=96, y0=86, y1=94, z0=9.12, z1=9.2,
                    c="#d9c7a8"))
    for i in range(5):
        for j in range(2):
            x0, y0 = i * 10.08, j * 21.0
            for k in range(3):
                env.append(dict(fl="3F", x0=round(x0 + 1.2 + k * 2.8, 2),
                                x1=round(x0 + 2.0 + k * 2.8, 2),
                                y0=round(y0 + 3.0, 2), y1=round(y0 + 5.0, 2),
                                z0=9.12, z1=9.9, c="#3c4a55"))
    for r in FLOORS[2]["units"]:
        x0, x1, y0, y1 = r[0], r[1], r[2], r[3]
        for row in range(4):
            env.append(dict(fl="3F", x0=round(x0 + 1.5, 2), x1=round(x1 - 1.5, 2),
                            y0=round(y0 + 2 + row * 2.2, 2), y1=round(y0 + 2.8 + row * 2.2, 2),
                            z0=9.12, z1=9.55, c="#4a3f63"))
    for i in range(6):
        env.append(dict(fl="3F", x0=round(4 + i * 6.0, 2), x1=round(6.5 + i * 6.0, 2),
                        y0=46, y1=52, z0=9.12, z1=10.0, c="#5f6b73"))
    for i in range(6):
        env.append(dict(fl="3F", x0=round(54 + i * 8.0, 2), x1=round(58 + i * 8.0, 2),
                        y0=4, y1=10, z0=9.12, z1=10.6, c="#b98a52"))
    for i in range(4):
        env.append(dict(fl="3F", x0=round(88 + i * 8.0, 2), x1=round(92 + i * 8.0, 2),
                        y0=46, y1=50, z0=9.12, z1=10.2, c="#6f9a6a"))

    # 1F 超市货架/冷柜/收银/餐饮桌/中庭服务台
    for i in range(6):
        env.append(dict(fl="1F", x0=8 + i * 12, x1=10 + i * 12, y0=96, y1=136,
                        z0=0.12, z1=1.65, c="#c9a227"))
    for i in range(6):
        env.append(dict(fl="1F", x0=10 + i * 11, x1=18 + i * 11, y0=138, y1=141.6,
                        z0=0.12, z1=2.2, c="#7fb7c9"))
    for i in range(6):
        env.append(dict(fl="1F", x0=10 + i * 10, x1=16 + i * 10, y0=86, y1=88.5,
                        z0=0.12, z1=1.0, c="#8a6a4a"))
    for i in range(4):
        env.append(dict(fl="1F", x0=12 + i * 7, x1=18 + i * 7, y0=104, y1=116,
                        z0=0.12, z1=0.9, c="#b7c9a8"))
    for i in range(6):
        env.append(dict(fl="1F", x0=6 + (i % 2) * 12, x1=11 + (i % 2) * 12,
                        y0=6 + (i // 2) * 10, y1=8 + (i // 2) * 10,
                        z0=0.12, z1=0.8, c="#b98a52"))
    for i in range(4):
        env.append(dict(fl="1F", x0=88 + i * 10, x1=92 + i * 10, y0=48, y1=52,
                        z0=0.12, z1=1.0, c="#6f9a6a"))
    env.append(dict(fl="1F", x0=68, x1=74, y0=4, y1=7, z0=0.12, z1=1.1, c="#c9b38a"))
    # 收银排队栏杆 + 入口地垫
    for i in range(6):
        env.append(dict(fl="1F", x0=10 + i * 10, x1=16 + i * 10, y0=90, y1=91,
                        z0=0.12, z1=0.9, c="#b98a52"))
    for r in [(64, 78, 0.5, 4), (139, 142.8, 54, 68), (0, 3.8, 54, 68)]:
        env.append(dict(fl="1F", x0=r[0], x1=r[1], y0=r[2], y1=r[3],
                        z0=0.02, z1=0.08, c="#d9d2c4"))

    # 2F 餐饮桌/后厨/零售展台/娱乐/中庭
    for r in FLOORS[1]["units"]:
        x0, x1, y0, y1 = r[0], r[1], r[2], r[3]
        for tx in (x0 + 2, x0 + 6):
            for ty in (y0 + 2, y0 + 6):
                env.append(dict(fl="2F", x0=round(tx, 2), x1=round(tx + 1.4, 2),
                                y0=round(ty, 2), y1=round(ty + 1.4, 2),
                                z0=4.62, z1=5.35, c="#b98a52"))
    for i in range(4):
        env.append(dict(fl="2F", x0=44 + i * 9, x1=50 + i * 9, y0=120, y1=126,
                        z0=4.62, z1=5.7, c="#8a9a9a"))
    for i in range(8):
        env.append(dict(fl="2F", x0=4 + i * 9, x1=8 + i * 9, y0=4, y1=10,
                        z0=4.62, z1=5.3, c="#c9a227"))
    for i in range(4):
        env.append(dict(fl="2F", x0=92 + i * 6, x1=96 + i * 6, y0=8, y1=14,
                        z0=4.62, z1=5.6, c="#6b5b95"))
    for i in range(4):
        env.append(dict(fl="2F", x0=4 + i * 8, x1=8 + i * 8, y0=66, y1=70,
                        z0=4.62, z1=5.6, c="#6f9a6a"))
    # 后厨烟罩
    for i in range(4):
        env.append(dict(fl="2F", x0=44 + i * 9, x1=50 + i * 9, y0=124, y1=128,
                        z0=6.0, z1=6.8, c="#8a9a9a"))

    # B1 卸货托盘/仓储货架/设备
    for i in range(5):
        env.append(dict(fl="B1", x0=4 + i * 8, x1=8 + i * 8, y0=120, y1=126,
                        z0=-4.38, z1=-3.2, c="#c9a227"))
    for i in range(4):
        env.append(dict(fl="B1", x0=62 + i * 5, x1=65 + i * 5, y0=120, y1=132,
                        z0=-4.38, z1=-2.6, c="#8a9a86"))
    for i in range(3):
        env.append(dict(fl="B1", x0=108 + i * 10, x1=114 + i * 10, y0=90, y1=100,
                        z0=-4.38, z1=-2.8, c="#8c8c8c"))

    escalators = [
        dict(x0=96, x1=98.4, ybot=72, ytop=62, zbot=0.1, ztop=4.6),
        dict(x0=104, x1=106.4, ybot=72, ytop=62, zbot=4.6, ztop=9.1),
    ]
    # 各层主通道地面带（让通道比色块更明确）
    corridors = [
        dict(fl="1F", x0=0, x1=84, y0=50.4, y1=58.8, z=0.03, c="#efe6d2"),
        dict(fl="1F", x0=58.8, x1=84, y0=0, y1=42, z=0.03, c="#efe6d2"),
        dict(fl="2F", x0=0, x1=84, y0=63, y1=75.6, z=4.53, c="#efe6d2"),
        dict(fl="2F", x0=58.8, x1=84, y0=75.6, y1=84, z=4.53, c="#efe6d2"),
        dict(fl="3F", x0=33.6, x1=92.4, y0=75.6, y1=84, z=9.03, c="#efe6d2"),
    ]
    # 2F 后厨排烟竖井：穿 3F 到 3F 屋面
    ducts = [dict(x0=44 + i * 8, x1=45.2 + i * 8, y0=139.2, y1=140.4,
                  z0=4.5, z1=13.6) for i in range(4)]

    # 结构柱：只做周边 + 16.8m 稀疏主柱，楼层隔离默认隐藏
    col_pts = []
    for v in [0, 16.8, 33.6, 50.4, 67.2, 84.0, 100.8, 117.6, 134.4, 142.8]:
        for u in [0, 16.8, 33.6, 50.4, 67.2, 84.0, 100.8, 117.6, 134.4, 142.8]:
            if v in (0, 142.8) or u in (0, 142.8) or (v % 33.6 == 0 and u % 33.6 == 0):
                if (round(v, 2), round(u, 2)) not in [(round(a, 2), round(b, 2)) for a, b in col_pts]:
                    col_pts.append((v, u))
    columns = [dict(x=a, y=b) for a, b in col_pts]

    # 3F 屋顶设施：绿化/光伏/空调
    rnd = random.Random(12)
    roof_items = []
    for zx0, zx1, zy0, zy1 in [(8, 135, 8, 135), (8, 130, 100, 135), (90, 135, 10, 40)]:
        for _ in range(9):
            w = rnd.uniform(3.0, 7.0)
            h = rnd.uniform(3.0, 7.0)
            x0 = rnd.uniform(zx0, zx1 - w)
            y0 = rnd.uniform(zy0, zy1 - h)
            typ = rnd.choice(["garden", "pv", "ac"])
            col, hh = {"garden": ("#7fb069", 0.8), "pv": ("#3f6fb5", 0.25),
                       "ac": ("#b9bdc1", 0.9)}[typ]
            roof_items.append(dict(x0=round(x0, 2), x1=round(x0 + w, 2),
                                   y0=round(y0, 2), y1=round(y0 + h, 2),
                                   z0=13.5, z1=round(13.5 + hh, 2), c=col, t=typ))

    return dict(
        W=W, floors=floors, columns=columns, roofItems=roof_items,
        env=env, escalators=escalators, corridors=corridors, ducts=ducts,
        site=dict(
            entry=[66, 76], ramp=[30, 40, 124, 142.8], W=W,
            entrances=[
                dict(id="south", name="南主入口", side="S", x0=66, x1=76, y=0, goods=False),
                dict(id="east", name="东入口", side="E", y0=56, y1=66, x=W, goods=False),
                dict(id="west", name="西入口", side="W", y0=56, y1=66, x=0, goods=False),
                dict(id="north", name="北货口", side="N", x0=30, x1=40, y=W, goods=True),
            ]),
        version="阶段12.1 · 20,000㎡占地 · 三入口 + 中庭扶梯 + 3F 内装")


DATA = build_data()
