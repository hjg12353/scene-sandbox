# -*- coding: utf-8 -*-
"""体育中心 · 四角功能房 / 入口 / 家具。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band

def build_interior(m):
    """1F 四角功能房 + 入口大厅 + 2F 配套家具。"""
    # ---- 1F 四角内隔墙（留门洞）
    rooms = [
        ("SW", C_SW, "票务/安检", 3, 3),
        ("SE", C_SE, "更衣/淋浴", 3, 3),
        ("NW", C_NW, "器材/急救", 3, 3),
        ("NE", C_NE, "媒体/办公", 3, 3),
    ]
    for tag, (x0, x1, y0, y1), name, nx, ny in rooms:
        if tag == "SW":
            m.box(TX0 - 0.18, TX0 + 0.18, y0 + 4.0, TY0, 0.0, 4.0, "#e6e0d2", "facade", "1F")
            m.box(x0 + 4.0, TX0, TY0 - 0.18, TY0 + 0.18, 0.0, 4.0, "#e6e0d2", "facade", "1F")
        elif tag == "SE":
            m.box(TX1 - 0.18, TX1 + 0.18, y0 + 4.0, TY0, 0.0, 4.0, "#e6e0d2", "facade", "1F")
            m.box(TX1, x1 - 4.0, TY0 - 0.18, TY0 + 0.18, 0.0, 4.0, "#e6e0d2", "facade", "1F")
        elif tag == "NW":
            m.box(TX0 - 0.18, TX0 + 0.18, TY1, y1 - 4.0, 0.0, 4.0, "#e6e0d2", "facade", "1F")
            m.box(x0 + 4.0, TX0, TY1 - 0.18, TY1 + 0.18, 0.0, 4.0, "#e6e0d2", "facade", "1F")
        else:
            m.box(TX1 - 0.18, TX1 + 0.18, TY1, y1 - 4.0, 0.0, 4.0, "#e6e0d2", "facade", "1F")
            m.box(TX1, x1 - 4.0, TY1 - 0.18, TY1 + 0.18, 0.0, 4.0, "#e6e0d2", "facade", "1F")

    # ---- 入口大厅：售票台/安检门/导视
    m.box(108.0, 132.0, 6.0, 9.0, 0.02, 1.05, C_WOOD, "equip", "1F")
    m.box(108.0, 132.0, 8.85, 9.0, 1.05, 1.7, "#cbb08b", "equip", "1F")
    for xx in (110.0, 118.0, 126.0):
        m.box(xx, xx + 6.0, 12.0, 12.4, 0.02, 2.2, "#c9cfd5", "equip", "1F")
    for xx in (12.0, 20.0):
        m.box(xx, xx + 10.0, 8.0, 11.0, 0.02, 1.05, C_WOOD, "equip", "1F")
    # 更衣室柜子
    for i in range(5):
        m.box(TX1 + 4.0, TX1 + 6.0, 6.0 + i * 4.8, 6.0 + i * 4.8 + 4.0, 0.02, 2.0, "#8fa0ad", "equip", "1F")
    # 器材架
    for i in range(4):
        m.box(4.0 + i * 6.0, 4.0 + i * 6.0 + 4.0, D - 7.0, D - 4.0, 0.02, 2.2, "#8f9a8a", "equip", "1F")
    # 媒体工作台
    for i in range(4):
        m.box(TX1 + 4.0, TX1 + 8.0, TY1 + 8.0 + i * 5.0, TY1 + 10.0 + i * 5.0, 0.02, 0.78, C_WOOD, "equip", "1F")

    # ---- 四馆休息长凳 / 饮水 / 器材
    for i in range(8):
        x = 32.0 + i * 24.0
        m.box(x, x + 8.0, TY1 + 0.8, TY1 + 2.2, 0.02, 0.45, C_WOOD, "equip", "1F")
    for i in range(6):
        x = 30.0 + i * 32.0
        m.box(x, x + 6.0, 1.0, 2.4, 0.02, 0.45, C_WOOD, "equip", "1F")

    # ---- 看台栏杆
    m.box(30.0, 210.0, TY1 + 4.68 - 0.08, TY1 + 4.68 + 0.08, 2.52, 3.5, "#b9c0c6", "seat", "1F")
    m.box(30.0, 210.0, TY0 - 3.9 - 0.08, TY0 - 3.9 + 0.08, 2.1, 3.0, "#b9c0c6", "seat", "1F")

    # ---- 2F 配套（四角 + 西侧夹层，约 6,000㎡）：健身 / 办公 / 医疗 / 媒体 / 咖啡
    # 东南角健身
    for i in range(4):
        for j in range(2):
            m.box(TX1 + 4.0 + i * 6.0, TX1 + 7.0 + i * 6.0, 6.0 + j * 8.0,
                  6.0 + j * 8.0 + 2.0, H1, H1 + 1.3, C_GYM, "equip", "2F")
    # 西南角办公
    for i in range(3):
        for j in range(2):
            m.box(4.0 + i * 8.0, 10.0 + i * 8.0, 6.0 + j * 9.0, 7.6 + j * 9.0, H1, H1 + 0.76,
                  C_WOOD, "equip", "2F")
    # 西北角医疗/康复
    for i in range(4):
        m.box(4.0 + i * 6.0, 6.4 + i * 6.0, TY1 + 4.0, TY1 + 6.2, H1, H1 + 0.6, "#dfe7ea", "equip", "2F")
    # 东北角媒体
    for i in range(4):
        m.box(TX1 + 4.0, TX1 + 9.0, TY1 + 4.0 + i * 5.5, TY1 + 5.6 + i * 5.5, H1, H1 + 0.78,
              C_WOOD, "equip", "2F")
    m.box(TX1 + 0.6, TX1 + 0.9, TY1 + 4.0, TY1 + 24.0, H1 + 1.6, H1 + 3.4, "#2d3742", "equip", "2F")
    # 西侧 2F 夹层：健身器械 + 咖啡 + 休息
    for i in range(6):
        for j in range(2):
            m.box(4.0 + i * 4.0, 6.6 + i * 4.0, 38.0 + j * 6.0, 40.2 + j * 6.0,
                  H1, H1 + 1.2, C_GYM, "equip", "2F")
    for i in range(5):
        cy = 56.0 + i * 6.0
        m.cyl(9.0, cy, 0.55, H1, H1 + 0.75, C_WOOD, "equip", "2F")
        for (dx, dy) in [(-0.9, 0.0), (0.9, 0.0), (0.0, -0.9), (0.0, 0.9)]:
            m.box(9.0 + dx - 0.22, 9.0 + dx + 0.22, cy + dy - 0.22, cy + dy + 0.22,
                  H1, H1 + 0.45, "#8f9aa3", "equip", "2F")
    for i in range(4):
        m.box(20.0, 30.0, 58.0 + i * 7.0, 60.0 + i * 7.0, H1, H1 + 0.78, C_WOOD, "equip", "2F")
    # 2F 玻璃栏板（面向中央赛场，西侧夹层东缘）
    m.box(MEZZ_X1 - 0.06, MEZZ_X1 + 0.06, MEZZ_Y0, MEZZ_Y1, H1, H1 + 1.1,
          "#bfe0ef", "facade", "2F", op=0.32)
    # 2F 夹层结构柱
    for i in range(6):
        m.box(MEZZ_X1 - 0.9, MEZZ_X1 - 0.2, MEZZ_Y0 + 6.0 + i * 9.0,
              MEZZ_Y0 + 6.6 + i * 9.0, 0.0, H1, "#a9b3bb", "structure", "2F")


def build_entrances(m):
    """入口门框、门厅、雨棚支撑与地面铺装。"""
    for (x0, x1, y) in [(104.5, 135.5, 0.0), (4.5, 25.5, 0.0), (104.5, 135.5, D)]:
        m.box(x0 - 0.25, x0 + 0.25, y - 0.3, y + 0.3, 0.0, 6.0, "#4a4f55", "facade", "1F")
        m.box(x1 - 0.25, x1 + 0.25, y - 0.3, y + 0.3, 0.0, 6.0, "#4a4f55", "facade", "1F")
        m.box(x0, x1, y - 0.06, y + 0.06, 2.6, 3.1, "#c9d2d9", "facade", "1F")
    for y0, y1 in [(69.5, 90.5)]:
        m.box(W - 0.3, W + 0.3, y0 - 0.25, y0 + 0.25, 0.0, 6.0, "#4a4f55", "facade", "1F")
        m.box(W - 0.3, W + 0.3, y1 - 0.25, y1 + 0.25, 0.0, 6.0, "#4a4f55", "facade", "1F")
        m.box(-0.3, 0.3, y0 - 0.25, y0 + 0.25, 0.0, 6.0, "#4a4f55", "facade", "1F")
        m.box(-0.3, 0.3, y1 - 0.25, y1 + 0.25, 0.0, 6.0, "#4a4f55", "facade", "1F")
