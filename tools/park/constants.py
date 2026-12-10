# -*- coding: utf-8 -*-
"""公园 + 活力广场 · 尺寸 / 标高 / 颜色常量。"""
import random

W, D = 660.0, 260.0
# 世界坐标 → 局部：local = world - (40, 240)
OXW, OYW = 40.0, 240.0

# 分区（局部）
PARK = (0, 340, 30, 260)
PLAZA = (360, 660, 30, 260)
LINK = (340, 360, 30, 260)

# 平铺标高（都在区域色块顶 0.07 之上）
Z_PAVE = 0.09
Z_PATH = 0.10
Z_RUN = 0.11
Z_WATER = 0.12
Z_SURF = 0.13
Z_LINE = 0.15

C_LAWN = "#a9cf8d"
C_LAWN2 = "#b7d99c"
C_LAWN3 = "#9cc781"
C_WOOD = "#78a463"
C_WOOD2 = "#5f8a4e"
C_WOOD3 = "#8cb872"
C_WATER = "#8cc5de"
C_WATER2 = "#a6d4e7"
C_PATH = "#e9dcc4"
C_RUN = "#c2643f"
C_PAVE = "#e8e2d5"
C_PAVE2 = "#ded7c7"
C_STONE = "#c8c2b3"
C_SAND = "#eedcb6"
C_PLAY = "#f0c49a"
C_ROOF = "#a9623c"
C_ROOF2 = "#c07a4e"
C_STAGE = "#d6c9b0"
C_SKATE = "#c6c0b2"
C_WOODEN = "#b98a58"

RNG = random.Random(20261210)
