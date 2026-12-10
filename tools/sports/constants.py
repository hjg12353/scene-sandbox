# -*- coding: utf-8 -*-
"""体育中心 · 尺寸 / 标高 / 颜色常量。"""

# ---------------------------------------------------------------- 基本尺寸
W, D = 240.0, 160.0
CX, CY = 120.0, 80.0

INNER_R = 36.5                 # 跑道内径
STRAIGHT = 84.39               # 直道
LANE_W = 1.22                  # 道宽
LANES = 8
TRACK_W = LANE_W * LANES       # 9.76 跑道宽
OUTER_R = INNER_R + TRACK_W    # 46.26 外径
SX0, SX1 = CX - STRAIGHT / 2, CX + STRAIGHT / 2          # 77.805 / 162.195
TX0, TX1 = SX0 - OUTER_R, SX1 + OUTER_R                  # 31.545 / 208.455
TY0, TY1 = CY - OUTER_R, CY + OUTER_R                    # 33.74 / 126.26
IX0, IX1 = SX0 - INNER_R, SX1 + INNER_R                  # 41.305 / 198.695
IY0, IY1 = CY - INNER_R, CY + INNER_R                    # 43.5 / 116.5
FX0, FX1 = CX - 52.5, CX + 52.5                          # 足球场 105
FY0, FY1 = CY - 34.0, CY + 34.0                          # 足球场 68

# 四馆 / 四角
N_HALL = (TX0, TX1, TY1, D)
S_HALL = (TX0, TX1, 0.0, TY0)
E_HALL = (TX1, W, TY0, TY1)
W_HALL = (0.0, TX0, TY0, TY1)
C_SW = (0.0, TX0, 0.0, TY0)
C_SE = (TX1, W, 0.0, TY0)
C_NW = (0.0, TX0, TY1, D)
C_NE = (TX1, W, TY1, D)

MEZZ_X0, MEZZ_X1 = 0.0, TX0
MEZZ_Y0 = TY0                 # 2F 西侧夹层：31.545 × 55.26 ≈ 1,743㎡
MEZZ_Y1 = TY0 + 55.26         # 89.0
H1, H2 = 6.0, 5.5             # 1F / 2F 层高
Z_HALL_ROOF = 12.0
Z_ARENA_ROOF = 24.0

# 场地平铺标高：层间至少 40–70mm。透视深度缓冲在几百米外只有 ~20–80mm 精度，
# 层间距太小时会闪面（z-fighting），所以这里按厘米级抬升，视觉上完全看不出来。
Z_GRASS = 0.12
Z_COURT = 0.18       # 球场面层底
Z_TRACK = 0.20
Z_LANE = 0.27        # 分道线
Z_CLINE = 0.30       # 球场白线
Z_PITCH = 0.30       # 足球场底
Z_STRIPE = 0.34      # 割草条纹
Z_LINE = 0.40        # 足球场/田赛标线

# ---------------------------------------------------------------- 颜色
C_TRACK = "#c2643f"
C_LINE = "#ffffff"
C_GRASS = "#8cb872"
C_PITCH = "#5f9448"
C_PITCH2 = "#6ba152"
C_N = "#d6e4f0"
C_S = "#f2d9cc"
C_E = "#d9e8d2"
C_W = "#f0e2c2"
C_CORNER = "#e3d3b4"
C_LOBBY = "#eadfc8"
C_SEAT = "#c0504d"
C_TIER = "#b6bdc4"
C_ROOF = "#c6cdd3"
C_ROOF2 = "#e2e7ea"
C_CLAD = "#f0ece2"
C_STEEL = "#9aa6b1"
C_WOOD = "#b98a52"
C_GYM = "#6f9a6a"

F1_LABELS = []
F2_LABELS = []
