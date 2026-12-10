# -*- coding: utf-8 -*-
"""commercial_complex_20000 2D 可视化沙盘：17×17 柱网平面图，功能色块 + 防火分区红线。"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from pathlib import Path

import yaml

from validator import Sandbox, FLOORS, SLAB

BASE = Path(__file__).resolve().parent
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DengXian", "Arial Unicode MS"]
matplotlib.rcParams["axes.unicode_minus"] = False

TYPE_COLORS = {
    "parking": "#d9d9d9",
    "loading": "#c49a6c",
    "cold_storage": "#a8d4e6",
    "mechanical": "#b0b0b0",
    "supermarket_sales": "#9fd39f",
    "retail_small": "#f4c27a",
    "atrium_circulation": "#f7e07a",
    "back_of_house": "#c9a6e0",
    "dining": "#f2a1a1",
    "retail_service": "#f7c6a3",
    "cinema": "#8e6bbf",
    "entertainment_esports": "#e58fd0",
    "fitness": "#7fc8c0",
    "reading_lounge": "#9ec7ea",
    "children_entertainment": "#f7b7d2",
    "circulation": "#f2f2f2",
    "circulation_back": "#f2f2f2",
}
TYPE_CN = {
    "parking": "停车库", "loading": "卸货平台", "cold_storage": "冷库",
    "mechanical": "设备用房", "supermarket_sales": "超市卖场", "retail_small": "临街小铺",
    "atrium_circulation": "中庭/通道", "back_of_house": "后勤区", "dining": "餐饮",
    "retail_service": "零售服务", "cinema": "影院", "entertainment_esports": "电竞馆",
    "fitness": "健身", "reading_lounge": "阅读/儿童", "children_entertainment": "儿童娱乐",
    "circulation": "交通/剩余",
}
ZONE_CN = {
    "b1_parking_A": "停车A", "b1_parking_B": "停车B", "b1_loading_dock": "卸货平台",
    "b1_cold_storage": "冷库", "b1_equipment": "设备用房",
    "f1_supermarket": "超市卖场", "f1_tenant_shops": "临街小铺",
    "f1_atrium": "中庭/通道",
    "f2_dining_north": "餐饮北区", "f2_retail_service": "零售服务",
    "f3_cinema": "影院", "f3_esports": "电竞馆", "f3_fitness": "健身",
    "f3_reading_kids": "阅读+儿童",
}
FLOOR_TITLES = {
    "floor_B1": "B1 层（-4.500m）",
    "floor_1F": "1F 层（±0.000m）",
    "floor_2F": "2F 层（+4.500m）",
    "floor_3F": "3F 层（+9.000m）",
}
RED = "#d62728"
CORE_GRAY = "#9aa0a6"
SUB_EDGE = "#555555"
SUB_SHORT = {
    "sm_aisle_ns_s": "主通道(南北)", "sm_aisle_ns_n": "主通道(南北)",
    "sm_aisle_ew": "主通道(东西)",
}
SUB_FILLS = {
    "sm_entry_front": "#eceff1", "sm_cashier": "#ffca6b",
    "sm_aisle_ns_s": "#d9dee3", "sm_aisle_ew": "#d9dee3", "sm_aisle_ns_n": "#d9dee3",
    "sm_shelves_sw": "#b7dfa0", "sm_shelves_se": "#b7dfa0",
    "sm_shelves_nw": "#b7dfa0", "sm_shelves_ne": "#b7dfa0",
    "sm_fresh_cold": "#9fd8f2", "sm_backroom": "#cabde6",
    "dn_kitchen": "#f0a5a5", "dn_dining": "#f8c78e",
}


def draw_details(ax, spec, fk):
    """子分区（细实线+色块，标面积）与核心筒小房间（灰盒）。"""
    zid_focus = {"f1_supermarket", "f2_dining_north"}
    for z in spec[fk]["zones"]:
        if z["id"] not in zid_focus:
            continue
        for s in z.get("sub_zones") or []:
            xs, ys = s["grid_span"]["x"], s["grid_span"]["y"]
            ax.add_patch(Rectangle((xs[0], ys[0]), xs[1] - xs[0], ys[1] - ys[0],
                                   facecolor=SUB_FILLS.get(s["id"], "#dcdcdc"),
                                   edgecolor=SUB_EDGE, lw=0.7, zorder=3, alpha=0.82))
            area = (xs[1] - xs[0]) * (ys[1] - ys[0]) * SLAB
            rot = 90 if s["id"] in ("sm_aisle_ns_s", "sm_aisle_ns_n") else 0
            fs = 7.0 if area >= 700 else (5.6 if area >= 250 else 5.0)
            sname = SUB_SHORT.get(s["id"], s["name"])
            txt = (f"{sname} {area:,.0f}m²" if rot or s["id"].startswith("sm_aisle")
                   else f"{sname}\n{area:,.0f}m²")
            ax.text((xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2, txt,
                    ha="center", va="center", fontsize=fs, rotation=rot,
                    color="#222222", zorder=6,
                    bbox=dict(facecolor="white", alpha=0.66, edgecolor="none", pad=0.7))

    for r in spec.get("core_rooms") or []:
        if r["floor"] != fk[6:]:
            continue
        xs, ys = r["grid_span"]["x"], r["grid_span"]["y"]
        ax.add_patch(Rectangle((xs[0], ys[0]), xs[1] - xs[0], ys[1] - ys[0],
                               facecolor=CORE_GRAY, edgecolor="#3c4043", lw=0.8,
                               zorder=5, alpha=0.95))
        area = (xs[1] - xs[0]) * (ys[1] - ys[0]) * SLAB
        cx, cy = (xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2
        if area >= 12:
            txt = r["name"] + ("\n3.2m宽" if r.get("width_mm") else f"\n{area:,.0f}m²")
            ax.text(cx, cy, txt, ha="center", va="center", fontsize=5.6,
                    color="#111111", zorder=7)
        else:
            ax.annotate(r["name"], xy=(cx, cy),
                        xytext=(cx - 0.2, cy - 0.95), fontsize=5.2, color="#111111",
                        ha="center", va="top", zorder=7,
                        arrowprops=dict(arrowstyle="-", lw=0.5, color="#3c4043"))


def draw_floor(ax, spec, sandbox, fk, grid_n):
    ax.set_xlim(0, grid_n)
    ax.set_ylim(0, grid_n)
    ax.set_aspect("equal")
    for k in range(grid_n + 1):
        ax.axhline(k, color="#e3e3e3", lw=0.4, zorder=0)
        ax.axvline(k, color="#e3e3e3", lw=0.4, zorder=0)

    used_types = []
    for z in spec[fk]["zones"]:
        if "grid_span" not in z:
            continue
        xs, ys = z["grid_span"]["x"], z["grid_span"]["y"]
        color = TYPE_COLORS.get(z["type"], "#eeeeee")
        if z["type"] not in used_types:
            used_types.append(z["type"])
        ax.add_patch(Rectangle((xs[0], ys[0]), xs[1] - xs[0], ys[1] - ys[0],
                               facecolor=color, edgecolor="#8c8c8c", lw=0.7,
                               zorder=2, alpha=0.95))
        area = (xs[1] - xs[0]) * (ys[1] - ys[0]) * SLAB
        name = ZONE_CN.get(z["id"], z["id"])
        extra = f"（{len(z['halls'])}厅）" if z.get("halls") else ""
        label_txt = f"{name}{extra}\n{area:,.0f} m²"
        if z.get("sub_zones"):
            ax.annotate(label_txt, xy=((xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2),
                        xytext=(xs[1] + 0.45, (ys[0] + ys[1]) / 2 + 0.3),
                        fontsize=8.5, ha="left", va="center", zorder=6,
                        bbox=dict(facecolor="white", alpha=0.85, edgecolor="#999999",
                                  lw=0.5, pad=1.2),
                        arrowprops=dict(arrowstyle="-", lw=0.6, color="#666666"))
        else:
            ax.text((xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2, label_txt,
                    ha="center", va="center", fontsize=8.5, zorder=6,
                    bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1.2))

        # 电竞厅室隔墙（示意虚线）
        for hall in z.get("halls") or []:
            hs = hall["grid_span"]
            for yv in (hs["y"][0], hs["y"][1]):
                if hs["y"][0] < yv < ys[1] or hs["y"][1] < yv < ys[1]:
                    ax.plot([xs[0], xs[1]], [yv, yv], color="#555555", lw=0.7,
                            ls=(0, (3, 2)), zorder=3)

    # 卖场子分区 + 核心筒小房间（阶段6）
    draw_details(ax, spec, fk)

    # 防火分区红线（切分子区 + 未切分区轮廓）
    for r in sandbox.compartment_rects:
        if r["floor"] != fk:
            continue
        s = r["span"]
        xs, ys = s["x"], s["y"]
        ax.add_patch(Rectangle((xs[0], ys[0]), xs[1] - xs[0], ys[1] - ys[0],
                               facecolor="none", edgecolor=RED, lw=2.2, zorder=4))
        if r["parent"]:  # 切分子区标注分区号与面积（窄分区折行，避免越界）
            w = xs[1] - xs[0]
            area = w * (ys[1] - ys[0]) * SLAB
            if w < 2.6:
                ax.text(xs[0] + 0.2, ys[1] - 0.22, f"{r['id']}\n{area:,.0f}m²",
                        ha="left", va="top", fontsize=5.2, color=RED, zorder=7,
                        linespacing=1.1)
            else:
                ax.text(xs[0] + 0.28, ys[1] - 0.28, f"{r['id']} · {area:,.0f}m²",
                        ha="left", va="top", fontsize=6.2, color=RED, zorder=7)

    ax.set_xticks(range(0, grid_n + 1, 2))
    ax.set_yticks(range(0, grid_n + 1, 2))
    ax.tick_params(labelsize=7)
    ax.set_title(FLOOR_TITLES[fk], fontsize=11.5, pad=6, loc="left")
    return used_types


def main():
    spec = yaml.safe_load((BASE / "project.yaml").read_text(encoding="utf-8"))
    sandbox = Sandbox(spec)
    grid_n = spec["project"]["grid"]["nx"]

    fig, axes = plt.subplots(2, 2, figsize=(15, 15.6))
    present = set()
    for ax, fk in zip(axes.flat, FLOORS):
        present.update(draw_floor(ax, spec, sandbox, fk, grid_n))

    handles = [Patch(facecolor=TYPE_COLORS[t], edgecolor="#8c8c8c", label=TYPE_CN.get(t, t))
               for t in TYPE_CN if t in present or t not in ("circulation", "circulation_back")]
    handles.append(Line2D([0], [0], color=RED, lw=2.2, label="防火分区界线（沿8.4m柱网）"))
    handles.append(Line2D([0], [0], color="#555555", lw=0.9, ls=(0, (3, 2)), label="电竞厅室隔墙（示意）"))
    handles.append(Patch(facecolor=SUB_FILLS["sm_shelves_sw"], edgecolor=SUB_EDGE, lw=0.7,
                         label="功能子分区（超市/餐饮，细实线+色块）"))
    handles.append(Patch(facecolor=CORE_GRAY, edgecolor="#3c4043", label="核心筒小房间（卫/井/梯）"))
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=8.2,
               frameon=False, bbox_to_anchor=(0.5, 0.004))

    fig.suptitle("commercial_complex_20000 · 2D 沙盘：功能分区 + 内部子分区（超市/餐饮，细实线+色块）与防火分区（柱网 8.4m×8.4m，17×17 跨）",
                 fontsize=13.5, y=0.993)
    fig.subplots_adjust(left=0.03, right=0.985, top=0.945, bottom=0.105,
                        wspace=0.10, hspace=0.10)

    out = BASE / "plan_2d.png"
    fig.savefig(out, dpi=170)
    print(f"2D 沙盘已输出：{out}")


if __name__ == "__main__":
    main()
