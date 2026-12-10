# -*- coding: utf-8 -*-
"""体育中心 · 钢结构与屋面设备。"""
import math

from .constants import *
from .geom import Mod, q, rr, circ, arc_band

def build_structure(m):
    """钢结构：中央 177m 主桁架 + 次桁架 + 檐口梁 + 周边柱。"""
    y_bands = [58.0, 102.0]
    for yb in y_bands:
        m.box(TX0 - 2.0, TX1 + 2.0, yb - 0.45, yb + 0.45, 21.6, 22.2, C_STEEL, "structure", "2F")
        m.box(TX0 - 2.0, TX1 + 2.0, yb - 0.35, yb + 0.35, 23.0, 23.5, C_STEEL, "structure", "2F")
        n = 14
        for i in range(n + 1):
            x = TX0 - 2.0 + (TX1 + 2.0 - TX0 + 2.0) * i / n
            m.box(x - 0.16, x + 0.16, yb - 0.16, yb + 0.16, 22.2, 23.0, C_STEEL, "structure", "2F")
    # 次桁架（沿 y）
    for x in [44.0, 68.0, 92.0, 116.0, 140.0, 164.0, 188.0]:
        m.box(x - 0.18, x + 0.18, TY0 - 1.0, TY1 + 1.0, 22.9, 23.4, C_STEEL, "structure", "2F")
    # 檐口圈梁
    for (x0, x1, y0, y1) in [(TX0 - 0.4, TX1 + 0.4, TY0 - 0.4, TY0 + 0.4),
                             (TX0 - 0.4, TX1 + 0.4, TY1 - 0.4, TY1 + 0.4),
                             (TX0 - 0.4, TX0 + 0.4, TY0, TY1),
                             (TX1 - 0.4, TX1 + 0.4, TY0, TY1)]:
        m.box(x0, x1, y0, y1, 22.2, 23.2, C_STEEL, "structure", "2F")
    # 四角巨柱
    for (x, y) in [(TX0, TY0), (TX1, TY0), (TX0, TY1), (TX1, TY1)]:
        m.box(x - 0.8, x + 0.8, y - 0.8, y + 0.8, 0.0, 23.2, "#a9b3bb", "structure", "2F")
    # 四馆周边柱
    xs = [0.0, 24.0, 48.0, 72.0, 96.0, 120.0, 144.0, 168.0, 192.0, 216.0, 240.0]
    for x in xs:
        for y in (0.6, D - 0.6):
            m.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.0, Z_HALL_ROOF, "#aeb7bf", "structure", "1F")
    for y in [0.0, 24.0, 48.0, 72.0, 96.0, 120.0, 144.0, 160.0]:
        for x in (0.6, W - 0.6):
            if TY0 < y < TY1 or y in (0.0, 160.0):
                m.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.0, Z_HALL_ROOF, "#aeb7bf", "structure", "1F")
    # 玻璃高窗竖梃
    for i in range(16):
        x = TX0 + (TX1 - TX0) * i / 15.0
        m.box(x - 0.12, x + 0.12, TY1 - 0.35, TY1 + 0.1, Z_HALL_ROOF, 21.5, "#8f9aa3", "structure", "2F")
        m.box(x - 0.12, x + 0.12, TY0 - 0.1, TY0 + 0.35, Z_HALL_ROOF, 21.5, "#8f9aa3", "structure", "2F")
    for j in range(6):
        y = TY0 + (TY1 - TY0) * j / 5.0
        m.box(TX0 - 0.1, TX0 + 0.35, y - 0.12, y + 0.12, Z_HALL_ROOF, 21.5, "#8f9aa3", "structure", "2F")
        m.box(TX1 - 0.35, TX1 + 0.1, y - 0.12, y + 0.12, Z_HALL_ROOF, 21.5, "#8f9aa3", "structure", "2F")


def build_roof_detail(m):
    """屋面设备：光伏、空调机组、检修马道、排水天沟。"""
    # 光伏（南/北馆屋面）
    for i in range(10):
        x = 12.0 + i * 22.0
        for j in range(2):
            m.box(x, x + 9.0, TY1 + 12.0 + j * 8.0, TY1 + 16.0 + j * 8.0,
                  Z_HALL_ROOF + 0.1, Z_HALL_ROOF + 0.3, "#3f6fb5", "roof", "roof")
            m.box(x, x + 9.0, 12.0 + j * 8.0, 16.0 + j * 8.0,
                  Z_HALL_ROOF + 0.1, Z_HALL_ROOF + 0.3, "#3f6fb5", "roof", "roof")
    # 空调机组
    for (x, y) in [(30, 150), (70, 150), (110, 150), (150, 150), (190, 150),
                   (40, 12), (100, 12), (160, 12), (200, 12)]:
        m.box(x, x + 5.0, y, y + 3.0, Z_HALL_ROOF, Z_HALL_ROOF + 1.0, "#b9bdc1", "roof", "roof")
    # 检修马道
    m.box(8.0, 232.0, 156.0, 157.4, Z_HALL_ROOF, Z_HALL_ROOF + 0.12, "#9aa5ad", "roof", "roof")
    m.box(8.0, 232.0, 2.6, 4.0, Z_HALL_ROOF, Z_HALL_ROOF + 0.12, "#9aa5ad", "roof", "roof")
    # 中央屋面天沟 + 檐口压顶
    for (x0, x1, y0, y1) in [(TX0 - 5.4, TX0 - 4.6, TY0 - 6.4, TY1 + 6.4),
                             (TX1 + 4.6, TX1 + 5.4, TY0 - 6.4, TY1 + 6.4)]:
        m.box(x0, x1, y0, y1, Z_ARENA_ROOF, Z_ARENA_ROOF + 0.22, "#8f9aa3", "roof", "roof")


def build_plinth(m):
    """场地基座：散水、入口大台阶、广场铺装。"""
    m.box(-2.4, W + 2.4, -2.4, D + 2.4, -0.34, 0.02, "#cfc6b4", "site")
    # 南入口台阶
    for i in range(3):
        m.box(100.0, 140.0, -4.0 - i * 1.4, -0.2 - i * 1.4, -0.30 + i * 0.07, 0.02, "#d8d0bf", "site")
    # 东/西/北入口台阶
    m.box(W + 0.2, W + 4.0, 68.0, 92.0, -0.28, 0.02, "#d8d0bf", "site")
    m.box(-4.0, -0.2, 68.0, 92.0, -0.28, 0.02, "#d8d0bf", "site")
    m.box(100.0, 140.0, D + 0.2, D + 4.0, -0.28, 0.02, "#d8d0bf", "site")
