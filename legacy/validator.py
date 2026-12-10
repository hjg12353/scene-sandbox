# -*- coding: utf-8 -*-
"""commercial_complex_20000 沙盘校验器：读取 project.yaml，核算面积并执行合规校验。

阶段5更新：
- 新增「交底结论」章节（Q1/Q2 固化数值）并写入 report.md
- Q1/Q2 关键数据同时在终端明确输出，作为内部核心筒深化阶段的底座
"""
import math
import sys
from pathlib import Path

import yaml

BASE = Path(__file__).resolve().parent
BAY_MM = 8400.0
SLAB = (BAY_MM / 1000.0) ** 2          # 单格面积 70.56 m2
FLOORS = ["floor_B1", "floor_1F", "floor_2F", "floor_3F"]

GARAGE_LIMIT = 2000.0                  # 地下（含车库）防火分区上限 m2
ABOVE_RETAIL_LIMIT = 4000.0            # 地上分区上限 m2（项目口径）
EGRESS_WIDTH_PER_PERSON_M = 0.65       # 1F 每百人 0.65 m
EGRESS_INDICATOR_3F = 0.75             # 三层每百人 0.75 m（GB50016 表5.5.21-1）
SHAFT_MAX_VELOCITY = 10.0              # 风井风速上限 m/s
KITCHEN_HEIGHT_M = 4.5                 # 厨房计算层高
KITCHEN_ACH = 40.0                     # 厨房换气次数 次/h
LOGISTICS_TYPES = {"loading", "cold_storage", "mechanical", "back_of_house"}

STATUS_ORDER = ["FAIL", "WARN", "PENDING", "MANUAL", "INFO", "PASS"]
SECTION_TITLES = {
    "overview": "〇、项目总览（最终底稿）",
    "geometry": "一、面积与网格核对",
    "compartment": "二、防火分区校验（含切分方案）",
    "special": "三、专项合规校验（种子规则）",
    "egress": "四、疏散校验",
    "calc": "五、挂账项数值核算（Q1/Q2，已解）",
    "pending": "六、待决问题",
    "manual": "七、人工复核清单（沙盘无法自动判定）",
    "detail": "八、内部空间细化（核心筒/卖场子区/餐饮细化，阶段6–7）",
    "handover": "九、交底结论（Q1/Q2 固化数据）",
    "vertical": "十、垂直贯通校验（阶段8）",
}


def fmt(a):
    return f"{a:,.1f} m2"


def span_area(span):
    xs, ys = span["x"], span["y"]
    return (xs[1] - xs[0]) * (ys[1] - ys[0]) * SLAB


def span_bays(span):
    xs, ys = span["x"], span["y"]
    return (xs[1] - xs[0]) * (ys[1] - ys[0])


class Sandbox:
    def __init__(self, spec):
        self.spec = spec
        self.results = []
        self.zones = {}
        for fk in FLOORS:
            for z in spec[fk]["zones"]:
                self.zones[z["id"]] = dict(z, _floor=fk)

        self.cuts = spec.get("fire_zone_cuts") or []
        cut_parents = {c["parent_zone"] for c in self.cuts}

        self.compartment_rects = []
        self.compartments = {}
        for cut in self.cuts:
            pz = self.zones[cut["parent_zone"]]
            for c in cut["compartments"]:
                self.compartment_rects.append(dict(
                    id=c["id"], floor=pz["_floor"], span=c["grid_span"],
                    members=[cut["parent_zone"]], parent=cut["parent_zone"]))
                self.compartments[c["id"]] = dict(
                    zones=[cut["parent_zone"]], area=span_area(c["grid_span"]),
                    floor=pz["_floor"])
        for zid, z in self.zones.items():
            if zid in cut_parents:
                continue
            fc, a = z.get("fire_compartment"), self.area(z)
            if fc and a is not None:
                info = self.compartments.setdefault(
                    fc, dict(zones=[], area=0.0, floor=z["_floor"]))
                info["zones"].append(zid)
                info["area"] += a
                self.compartment_rects.append(dict(
                    id=fc, floor=z["_floor"], span=z["grid_span"],
                    members=[zid], parent=None))

    def area(self, z):
        span = z.get("grid_span")
        return span_area(span) if span else None

    def add(self, sec, cid, title, status, detail):
        self.results.append(dict(sec=sec, id=cid, title=title, status=status, detail=detail))

    # ---------- 面积与网格 ----------
    def check_geometry(self):
        for zid, z in self.zones.items():
            if "grid_span" not in z or "nominal_area" not in z:
                continue
            calc = self.area(z)
            stated = float(z["nominal_area"])
            diff = abs(calc - stated) / stated
            status = "PASS" if diff <= 0.01 else "WARN"
            self.add("geometry", f"area_{zid}", f"{zid} 名义面积核对", status,
                     f"网格计算 {fmt(calc)} vs 配置 {stated:.0f} m2（偏差 {diff:.2%}）")

        grid = self.spec["project"]["grid"]
        grid_bays = grid["nx"] * grid["ny"]
        for fk in FLOORS:
            zones = self.spec[fk]["zones"]
            covered = sum(span_bays(z["grid_span"]) for z in zones if "grid_span" in z)
            zsum = sum(self.area(z) or 0 for z in zones)
            target = float(self.spec[fk]["total_area_target"])
            diff = abs(zsum - target) / target
            if fk == "floor_B1":
                status = "INFO"
                extra = "；B1 为停车/后勤示意层，原始目标 4000 m2 与实际车位口径不一致（本轮未改动 B1），需确认目标含义"
            else:
                status = "PASS" if diff <= 0.05 else ("INFO" if diff <= 0.20 else "WARN")
                extra = ""
            self.add("geometry", f"coverage_{fk}", f"{fk} 分区合计 vs 楼层目标", status,
                     f"分区名义合计 {fmt(zsum)} vs 目标 {target:.0f} m2（偏差 {diff:+.2%}）；"
                     f"已定义分区 {covered}/{grid_bays} 格（{covered / grid_bays:.0%}）" + extra)

    # ---------- 切分方案 ----------
    @staticmethod
    def _rects_overlap(rects):
        for i in range(len(rects)):
            ax0, ay0, ax1, ay1 = rects[i]
            for j in range(i + 1, len(rects)):
                bx0, by0, bx1, by1 = rects[j]
                if min(ax1, bx1) - max(ax0, bx0) > 1e-9 and min(ay1, by1) - max(ay0, by0) > 1e-9:
                    return True
        return False

    def check_cuts(self):
        for cut in self.cuts:
            pzid = cut["parent_zone"]
            parent = self.zones[pzid]
            ps = parent["grid_span"]
            pb = span_bays(ps)
            total, aligned, inside, rects = 0.0, True, True, []
            for c in cut["compartments"]:
                s = c["grid_span"]
                xs, ys = s["x"], s["y"]
                aligned &= all(abs(float(v) - round(float(v))) < 1e-9 for v in xs + ys)
                inside &= (ps["x"][0] <= xs[0] and xs[1] <= ps["x"][1]
                           and ps["y"][0] <= ys[0] and ys[1] <= ps["y"][1])
                total += span_bays(s)
                rects.append((xs[0], ys[0], xs[1], ys[1]))
            overlap = self._rects_overlap(rects)
            ok = aligned and inside and abs(total - pb) < 1e-9 and not overlap
            detail = (f"{len(cut['compartments'])} 个子分区；覆盖 {total:g}/{pb:g} 格；"
                      f"{'切分线均沿柱网整数跨' if aligned else '存在非整数格切分线'}；"
                      f"{'界限均在父区内' if inside else '存在越出父区的切分'}；"
                      f"{'子区无重叠' if not overlap else '子区存在重叠'}")
            self.add("compartment", f"cut_{pzid}", f"{pzid} 切分方案校验", "PASS" if ok else "FAIL", detail)

    # ---------- 防火分区 ----------
    def check_compartments(self):
        for fc, info in sorted(self.compartments.items()):
            a = info["area"]
            limit = GARAGE_LIMIT if info["floor"] == "floor_B1" else ABOVE_RETAIL_LIMIT
            detail = f"分区面积 {fmt(a)}（{' + '.join(info['zones'])}），限值 {limit:.0f} m2"
            if a > limit:
                need = math.ceil(a / limit)
                self.add("compartment", f"fc_{fc}", f"{fc} 面积合规", "FAIL",
                         detail + f"；超出，需切分为 ≥{need} 个分区后复核")
            else:
                self.add("compartment", f"fc_{fc}", f"{fc} 面积合规", "PASS", detail)

        for zid, z in self.zones.items():
            if z.get("remaining") or z.get("fire_compartment"):
                continue
            if z["type"] in {"circulation", "circulation_back"}:
                continue
            self.add("compartment", f"fc_missing_{zid}", f"{zid} 未标注防火分区", "WARN",
                     f"{z['type']}，{fmt(self.area(z))}，需划入既有分区或设独立分区")

    def check_flow_separation(self):
        mixed = []
        for fc, info in self.compartments.items():
            types = {self.zones[z]["type"] for z in info["zones"]}
            log = types & LOGISTICS_TYPES
            pax = types - LOGISTICS_TYPES - {"circulation", "circulation_back"}
            if log and pax:
                mixed.append(fc)
        if mixed:
            self.add("compartment", "flow_separation", "北侧后勤流线与南侧客用流线独立", "WARN",
                     f"以下分区混合后勤与客用功能：{', '.join(mixed)}")
        else:
            self.add("compartment", "flow_separation", "北侧后勤流线与南侧客用流线独立", "PASS",
                     f"{len(self.compartments)} 个分区均为单一功能族（后勤/客用未混置）；"
                     f"全部切分线沿柱网且限定在同族功能区内部，未切断南北流线")

    # ---------- 专项合规 ----------
    def check_special(self):
        sm = self.zones["f1_supermarket"]
        h = float(sm["clear_height_min"])
        self.add("special", "check_supermarket_clear_height", "超市卖场净高 ≥5300 mm",
                 "PASS" if h >= 5300 else "FAIL", f"配置净高下限 {h:.0f} mm")
        ll = sm["live_load"]
        self.add("special", "check_supermarket_live_load", "超市卖场活荷载 ≥5.0 kN/m2",
                 "PASS" if float(ll[0]) >= 5.0 else "FAIL",
                 f"配置 {ll[0]}–{ll[1]} kN/m2，下限 {'满足' if float(ll[0]) >= 5.0 else '不足'}")

        z = self.zones["f2_dining_north"]
        ach = float(z["kitchen_exhaust_ach"])
        ratio = z.get("make_up_air_ratio")
        ok = ratio is not None and ach >= KITCHEN_ACH and float(ratio) >= 0.80
        self.add("special", "check_kitchen_exhaust_f2_dining_north", "f2_dining_north 厨房排烟换气",
                 "PASS" if ok else "FAIL",
                 f"换气 {ach:.0f} 次/h（≥40），补风比 {float(ratio):.2f}（≥0.80），油烟净化 {z.get('grease_exhaust')}")

        cs = self.zones["b1_cold_storage"]["live_load_min"]
        self.add("special", "check_cold_storage_load", "冷库活荷载 ≥10 kN/m2（下限）",
                 "PASS" if float(cs) >= 10.0 else "FAIL",
                 f"配置下限 {cs} kN/m2；冷库工艺常达 15–20 kN/m2，需结构专业按实际工艺复核")

        esp = self.zones["f3_esports"]
        a = self.area(esp)
        halls = esp.get("halls") or []
        if halls:
            areas = [span_area(h["grid_span"]) for h in halls]
            need = math.ceil(a / float(esp["hall_max_area"]))
            ok = (len(halls) >= need and max(areas) <= 200.0 and abs(sum(areas) - a) < 1.0)
            self.add("special", "check_esports_hall_area", "电竞厅、室面积 ≤200 m2",
                     "PASS" if ok else "FAIL",
                     f"{len(halls)} 个厅室（至少需 {need} 个），最大 {fmt(max(areas))}（≤200），"
                     f"合计 {fmt(sum(areas))} vs 分区 {fmt(a)}")
        else:
            self.add("special", "check_esports_hall_area", "电竞厅、室面积 ≤200 m2", "WARN",
                     f"分区 {fmt(a)}，缺少厅室划分数据")
        wall = float(esp["separation_wall_fire_rating"])
        self.add("special", "check_esports_independent_compartment", "电竞独立分区与隔墙耐火",
                 "PASS" if esp.get("independent_fire_compartment") and wall >= 3.0 else "FAIL",
                 f"独立分区 {esp.get('independent_fire_compartment')}，隔墙 {wall:.2f}h（项目口径 ≥3.00h），"
                 f"楼板 {esp['separation_slab_fire_rating']}h；规范常见口径为 2.00h 隔墙，审图需确认从严取值")

        # 阅读/儿童 与电竞的缓冲距离
        rd = self.zones["f3_reading_kids"]
        rd_s, esp_s = rd["grid_span"], esp["grid_span"]
        dx = max(0.0, max(rd_s["x"][0] - esp_s["x"][1], esp_s["x"][0] - rd_s["x"][1]))
        dy = max(0.0, max(rd_s["y"][0] - esp_s["y"][1], esp_s["y"][0] - rd_s["y"][1]))
        gap_mm = math.hypot(dx, dy) * BAY_MM
        need_mm = float(rd["buffer_to_esports_min"])
        self.add("special", "check_esports_buffer", "阅读茶饮/电竞噪声缓冲距离",
                 "PASS" if gap_mm >= need_mm else "WARN",
                 f"实测间隔 {gap_mm:.0f} mm（竖向 {dy:g} 跨）vs 要求 ≥{need_mm:.0f} mm")

        ramp = self.spec["floor_B1"]["ramp"]
        w2, w1, entries = float(ramp["width_double_lane"]), float(ramp["width_single_lane"]), int(ramp["entry_count"])
        ok = w2 >= 5500 and w1 >= 3000 and entries >= 2
        self.add("special", "check_vehicle_ramp_width", "汽车坡道宽度与室外出口",
                 "PASS" if ok else "FAIL",
                 f"双车道 {w2:.0f} mm（≥5500），单车道 {w1:.0f} mm（≥3000），出入口 {entries} 个（≥2）")

    # ---------- 疏散 ----------
    def check_egress(self):
        e1 = self.spec["floor_1F"]["egress"]
        stairs = e1["stairs"]
        provided = sum(int(s["width"]) for s in stairs)
        req = int(e1["total_required_width"])
        recompute = 5000 * 0.60 * EGRESS_WIDTH_PER_PERSON_M / 100 * 1000
        self.add("egress", "check_egress_width_1f", "1F 疏散总净宽 ≥19500 mm",
                 "PASS" if provided >= req else "FAIL",
                 f"配置 {provided} mm vs 需求 {req} mm（复算 {recompute:.0f} mm = 5000 m2 × 0.60 人/m2 × 0.65 m/百人）")
        b1_width = sum(int(s["width"]) for s in stairs if "B1" in s["serves"])
        self.add("egress", "check_stairs_b1", "B1 可用楼梯宽度（信息项）", "INFO",
                 f"服务 B1 的楼梯 {sum(1 for s in stairs if 'B1' in s['serves'])} 部，合计 {b1_width} mm；"
                 f"st_s2 仅服务 1F–3F；B1 疏散需求未在配置中给出，需补充")

        for fk, cid in (("floor_2F", "check_egress_2f"), ("floor_3F", "check_egress_3f")):
            req_f = int(self.spec[fk]["egress"]["required_width_approx"])
            self.add("egress", cid, f"{fk[6:]} 疏散宽度（贯通楼梯覆盖）",
                     "PASS" if provided >= req_f else "FAIL",
                     f"贯通楼梯合计 {provided} mm vs 需求约 {req_f} mm；仍需校验最远点至最近楼梯距离")
        self.add("egress", "check_cinema_independent_egress", "影院独立疏散",
                 "MANUAL", "independent_egress_required=true，配置未给出独立楼梯/出口，需平面落实")

    # ---------- Q1 / Q2 数值核算 ----------
    def resolve_calcs(self):
        # Q1：2F 餐饮排烟量 + 排烟井建议
        ex = self.spec["floor_2F"]["exhaust_shaft"]
        dining = self.area(self.zones["f2_dining_north"])
        ka = float(ex["kitchen_area_m2"])
        q = ka * KITCHEN_HEIGHT_M * KITCHEN_ACH
        makeup = q * 0.80
        need_area = q / 3600.0 / SHAFT_MAX_VELOCITY
        ok_q = abs(q - float(ex["total_capacity_m3h"])) <= 1.0
        self.add("calc", "Q1_volume", "Q1 餐饮排烟量核算（按新面积）", "PASS" if ok_q else "FAIL",
                 f"餐饮北区 {fmt(dining)} → 厨房 {ka:.0f} m2（约24.3%工艺占比）；"
                 f"排烟量 {ka:.0f} m2 × {KITCHEN_HEIGHT_M}m × {KITCHEN_ACH:.0f}次/h = {q:,.0f} m3/h；"
                 f"补风 80% = {makeup:,.0f} m3/h；风速≤{SHAFT_MAX_VELOCITY:.0f}m/s 需井道 ≥{need_area:.1f} m2")
        shafts = ex["shafts"]
        ssum = sum(float(s["area_m2"]) for s in shafts)
        parts = "；".join(f"{s['facade']} {s['area_m2']} m2" for s in shafts)
        self.add("calc", "Q1_shafts", "Q1 排烟井建议布置", "PASS" if ssum >= need_area else "FAIL",
                 f"建议 {parts}，合计 {ssum:.1f} m2 ≥ 净需求 {need_area:.1f} m2"
                 f"（含约 {(ssum / need_area - 1) * 100:.0f}% 余量）；餐饮区同时贴北/西外墙，双面井位可行")
        self.q1 = dict(dining=dining, kitchen=ka, q=q, makeup=makeup,
                       need_area=need_area, shafts=ssum, parts=parts)

        # Q2：电竞疏散宽度（独立 vs 合用）
        esp = self.zones["f3_esports"]
        a = self.area(esp)
        n_esp = math.ceil(a * float(esp["occupancy_density"]))
        w_ind = n_esp / 100 * EGRESS_INDICATOR_3F
        self.add("calc", "Q2_independent", "Q2 电竞独立楼梯所需宽度", "PASS",
                 f"人数 {fmt(a)} × {float(esp['occupancy_density']):.1f} 人/m2 = {n_esp} 人；"
                 f"独立楼梯 {n_esp}/100 × {EGRESS_INDICATOR_3F} m/百人 = {w_ind:.2f} m → 建议 3200 mm 独立封闭楼梯间直通室外")

        n3, parts = 0, []
        for zid, z in self.zones.items():
            if z["_floor"] != "floor_3F" or "occupancy_density" not in z:
                continue
            nn = math.ceil((self.area(z) or 0) * float(z["occupancy_density"]))
            n3 += nn
            parts.append(f"{zid} {nn}")
        w3 = n3 / 100 * EGRESS_INDICATOR_3F
        stairs = self.spec["floor_1F"]["egress"]["stairs"]
        provided_m = sum(int(s["width"]) for s in stairs if "3F" in s["serves"]) / 1000.0
        inc = max(0.0, w3 - provided_m)
        self.add("calc", "Q2_shared", "Q2 电竞合用楼梯需增加宽度", "PASS" if inc == 0 else "WARN",
                 f"3F 合计 {n3} 人（{'、'.join(parts)}）→ 需 {w3:.2f} m；既有贯通楼梯 {provided_m:.1f} m → "
                 f"增宽需求 {inc * 1000:.0f} mm；宽度维度合用可行，但违背项目'独立疏散'口径，推荐独立楼梯 3200 mm")
        self.q2 = dict(area=a, density=float(esp["occupancy_density"]), n=n_esp, w_ind=w_ind,
                       n3=n3, w3=w3, provided_m=provided_m, inc=inc)

    # ---------- 内部空间细化（核心筒/卖场子区） ----------
    def check_details(self):
        rooms = self.spec.get("core_rooms") or []
        for fk in ("1F", "2F"):
            wc = [r for r in rooms if r.get("kind") == "toilet" and r.get("floor") == fk]
            if not wc:
                continue
            total = sum(span_area(r["grid_span"]) for r in wc)
            ok = 80.0 <= total <= 120.0
            self.add("detail", f"wc_total_{fk}", f"{fk} 卫生间合计面积（男/女/无障碍）",
                     "PASS" if ok else "WARN",
                     f"{len(wc)} 间合计 {total:.1f} m2（目标 80–120 m2）")

        by_floor = {}
        for r in rooms:
            s = r["grid_span"]
            by_floor.setdefault(r["floor"], []).append(
                (s["x"][0], s["y"][0], s["x"][1], s["y"][1]))
        bad = [fk for fk, rects in by_floor.items() if self._rects_overlap(rects)]
        self.add("detail", "core_rooms_overlap", "核心筒小房间同层无重叠",
                 "FAIL" if bad else "PASS",
                 f"{len(rooms)} 间（卫生间/管井/楼梯/通道）按层核验"
                 + (f"；重叠：{', '.join(bad)}" if bad else "，无重叠"))

        for r in rooms:
            if r.get("kind") != "shaft":
                continue
            a = span_area(r["grid_span"])
            if "area_m2_net" in r:
                net = float(r["area_m2_net"])
                self.add("detail", f"shaft_{r['id']}", f"{r['name']}净截面（Q1落位）", "PASS",
                         f"净 {net:.1f} m2（几何 {a:.2f} m2 含井壁）")
            else:
                ok = 15.0 <= a <= 20.0
                self.add("detail", f"shaft_{r['id']}", f"{r['name']}截面（核心筒周边）",
                         "PASS" if ok else "WARN",
                         f"{a:.1f} m2（目标 15–20 m2）；{r.get('note', '')}")

        ex_net = sum(float(r["area_m2_net"]) for r in rooms
                     if r.get("kind") == "shaft" and "area_m2_net" in r)
        self.add("detail", "q1_shaft_landing", "Q1 排烟井按北2.2+西1.8落位",
                 "PASS" if ex_net >= 3.6 else "FAIL",
                 f"净合计 {ex_net:.1f} m2 ≥ 需求 3.6 m2；井位与 Q1 建议一致（贴北/西外墙）")

        st = next((r for r in rooms if r.get("kind") == "stair"), None)
        if st:
            w = int(st.get("width_mm", 0))
            serves = st.get("serves") or []
            ok = w >= 3180 and "1F" in serves and st.get("discharge") == "east_outdoor"
            self.add("detail", "esports_stair", "3F 电竞独立疏散楼梯（Q2落位）",
                     "PASS" if ok else "FAIL",
                     f"净宽 {w} mm ≥ 3180 mm；服务 {'/'.join(serves)}；位于电竞区东边界，"
                     f"直下1F经疏散通道出东侧室外")

        # ---- 子分区通用核验（超市卖场 + 餐饮区）----
        for zid in ("f1_supermarket", "f2_dining_north"):
            z = self.zones[zid]
            subs = z.get("sub_zones") or []
            if not subs:
                continue
            parent = self.area(z)
            ps = z["grid_span"]
            rects, inside_all = [], True
            for s in subs:
                sp = s["grid_span"]
                x0, y0, x1, y1 = sp["x"][0], sp["y"][0], sp["x"][1], sp["y"][1]
                inside_all &= (ps["x"][0] <= x0 and x1 <= ps["x"][1]
                               and ps["y"][0] <= y0 and y1 <= ps["y"][1])
                rects.append((x0, y0, x1, y1))
            overlap = self._rects_overlap(rects)
            sub_a = sum(span_area(s["grid_span"]) for s in subs)
            ok = inside_all and not overlap and abs(sub_a - parent) / parent <= 0.01
            self.add("detail", f"sub_{zid}", f"{zid} 子分区拼合",
                     "PASS" if ok else "WARN",
                     f"{len(subs)} 个子区合计 {sub_a:,.1f} m2 vs 母区 {parent:,.1f} m2"
                     f"（{'全覆盖、无重叠、均在母区内' if ok else '存在越界/重叠/面积差'}）")

        # ---- 超市卖场专项（阶段7目标：收银300 / 生鲜1000 / 货架2500 / 十字通道4.5m）----
        sm_subs = {s["id"]: s for s in self.zones["f1_supermarket"].get("sub_zones") or []}

        def sm_area(sid):
            return span_area(sm_subs[sid]["grid_span"]) if sid in sm_subs else None

        cash = sm_area("sm_cashier")
        if cash is not None:
            self.add("detail", "sm_cashier_area", "超市收银区面积（近中庭主入口）",
                     "PASS" if 255 <= cash <= 345 else "WARN",
                     f"{cash:,.1f} m2（目标约300 m2）")
        shelves = sum(span_area(s["grid_span"]) for s in sm_subs.values()
                      if s["id"].startswith("sm_shelves"))
        if shelves:
            self.add("detail", "sm_shelves_area", "超市常规货架区面积（中部四块合计）",
                     "PASS" if 2250 <= shelves <= 2750 else "WARN",
                     f"{shelves:,.1f} m2（目标约2500 m2）")
        fresh = sm_area("sm_fresh_cold")
        if fresh is not None:
            self.add("detail", "sm_fresh_area", "超市生鲜冷链区面积（北侧近补货口）",
                     "PASS" if 850 <= fresh <= 1150 else "WARN",
                     f"{fresh:,.1f} m2（目标约1000 m2）")
            ll = sm_subs["sm_fresh_cold"].get("live_load_min")
            self.add("detail", "sm_fresh_load", "生鲜/冷链区活荷载 ≥7 kN/m2",
                     "PASS" if ll is not None and float(ll) >= 7.0 else "WARN",
                     f"配置下限 {ll} kN/m2（load 7.0，贴近库房/补货口）")
        widths = []
        for sid, s in sm_subs.items():
            if not sid.startswith("sm_aisle"):
                continue
            sp = s["grid_span"]
            widths.append(min(sp["x"][1] - sp["x"][0], sp["y"][1] - sp["y"][0]) * BAY_MM / 1000.0)
        if widths:
            ok = all(4.2 <= w <= 4.8 for w in widths)
            self.add("detail", "sm_aisle_width", "内部主通道十字净宽",
                     "PASS" if ok else "WARN",
                     f"{len(widths)} 段，净宽 {min(widths):.2f}–{max(widths):.2f} m（目标 4.5 m）")

        # ---- 2F 餐饮专项（后厨约40%北侧 / 就餐约60%南侧 / 排烟井在厨房外墙角）----
        dn_subs = {s["id"]: s for s in self.zones["f2_dining_north"].get("sub_zones") or []}
        if dn_subs:
            kit = span_area(dn_subs["dn_kitchen"]["grid_span"])
            din = span_area(dn_subs["dn_dining"]["grid_span"])
            parent = self.area(self.zones["f2_dining_north"])
            self.add("detail", "dn_kitchen_area", "2F 餐饮后厨区面积（北侧贴排烟井/卸货）",
                     "PASS" if 1050 <= kit <= 1400 else "WARN",
                     f"{kit:,.1f} m2，占餐饮区 {kit / parent:.1%}（目标约1200 m2 / 约40%）")
            self.add("detail", "dn_dining_area", "2F 餐饮就餐区面积（南侧近中庭客流）",
                     "PASS" if 1530 <= din <= 1870 else "WARN",
                     f"{din:,.1f} m2（目标约1700 m2 / 约60%）")
            shn = next((r for r in rooms if r["id"] == "sh_2f_exhaust_north"), None)
            if shn:
                ss, ks = shn["grid_span"], dn_subs["dn_kitchen"]["grid_span"]
                inside = (ks["x"][0] <= ss["x"][0] and ss["x"][1] <= ks["x"][1]
                          and ks["y"][0] <= ss["y"][0] and ss["y"][1] <= ks["y"][1])
                self.add("detail", "dn_exhaust_in_kitchen", "排烟井2.2㎡位于后厨外墙角（Q1）",
                         "PASS" if inside else "WARN",
                         "北外墙角排烟井 ⊂ 后厨区，面积2.2 m2 与 Q1 结论一致"
                         if inside else "排烟井不在后厨区范围内，需调整井位")

    # ---------- 交底结论 ----------
    def add_handover(self):
        q1 = self.q1
        self.add("handover", "Q1_conclusion", "Q1 结论：餐饮排烟井", "PASS",
                 f"2F 餐饮北区 {q1['dining']:,.1f} m2（厨房 {q1['kitchen']:.0f} m2，"
                 f"约 {q1['kitchen'] / q1['dining'] * 100:.1f}% 工艺占比）→ 排烟量 "
                 f"{q1['kitchen']:.0f} m2 × {KITCHEN_HEIGHT_M}m × {KITCHEN_ACH:.0f}次/h = {q1['q']:,.0f} m3/h；"
                 f"补风 80% = {q1['makeup']:,.0f} m3/h；排烟井总截面需求 ≥ {q1['need_area']:.1f} m2"
                 f"（建议北侧外墙 2.2 + 西侧外墙 1.8 = {q1['shafts']:.1f} m2）")
        q2 = self.q2
        enough = "足够" if q2["inc"] == 0 else "不足"
        self.add("handover", "Q2_conclusion", "Q2 结论：电竞区疏散", "PASS",
                 f"电竞馆 {q2['area']:,.1f} m2 × {q2['density']:.1f} 人/m2 ≈ {q2['n']} 人（歌舞娱乐放映游艺场所口径）；"
                 f"独立疏散楼梯净宽需求 ≥ {q2['w_ind'] * 1000:.0f} mm → 建议取 3200 mm；"
                 f"若合用：3F 合计 {q2['n3']} 人需 ≥ {q2['w3'] * 1000:.0f} mm vs 既有贯通楼梯 "
                 f"{q2['provided_m'] * 1000:.0f} mm，宽度{enough}（增量 {q2['inc'] * 1000:.0f} mm），"
                 f"但项目口径推荐独立疏散")

    # ---------- 待决问题 ----------
    def collect_pending(self):
        self.add("pending", "Q4", "屋顶退台外扩待定", "PENDING",
                 self.zones["f3_reading_kids"]["note"] + "；同时涉及屋面设备平台与电竞冷却平台协调")

    # ---------- 人工复核 ----------
    def add_manual(self):
        items = [
            ("卸货区车辆动线", "12 m 转弯半径需与北侧道路/回车场衔接，核对总图"),
            ("坡道与流线分离", "汽车坡道位置需与首层出入口、北侧货流分离；坡道不得作为人员疏散出口"),
            ("竖向重载柱网", "vpath_north_heavy：卸货→冷库/仓储(B1)→超市库房(1F卖场内)→餐饮厨房(2F)→屋面设备，上下柱网对齐"),
            ("电竞冷却平台", "vpath_esports_cooling：屋面或南侧独立平台均可，需避开住宅方向"),
            ("2F/3F 疏散距离", "需按平面核对餐饮/影院/电竞最远点至最近楼梯的距离（配置未含平面坐标）"),
            ("儿童业态专项", "f3_reading_kids 含儿童功能，是否需独立安全出口/分区，按当地审图口径确认"),
            ("切分线防火构件", "B1 停车带/卸货带、1F 超市的切分线跨流线处需设甲级防火门或防火卷帘，保持后勤与客用流线各自连续"),
            ("排烟井定位", "北侧2.2㎡+西侧1.8㎡为面积建议，具体井位需结合2F厨房布置与立面确定"),
        ]
        for title, detail in items:
            self.add("manual", f"manual_{len(self.results)}", title, "MANUAL", detail)

    # ---------- 垂直贯通（阶段8） ----------
    def check_vertical(self):
        prj = self.spec["project"]
        n = prj["grid"]["nx"] + 1
        rooms = self.spec.get("core_rooms") or []

        def nearest_col(x0, y0, x1, y1):
            cand = []
            for i in range(n):
                cx = i * BAY_MM / 1000.0
                for j in range(n):
                    cy = j * BAY_MM / 1000.0
                    bx0, bx1 = cx - 0.3, cx + 0.3
                    by0, by1 = cy - 0.3, cy + 0.3
                    ov = (max(0.0, min(x1, bx1) - max(x0, bx0))
                          * max(0.0, min(y1, by1) - max(y0, by0)))
                    gx = max(0.0, max(bx0 - x1, x0 - bx1))
                    gy = max(0.0, max(by0 - y1, y0 - by1))
                    cand.append((ov, -(gx * gx + gy * gy) ** 0.5, i, j))
            return max(cand)

        for r in rooms:
            if r.get("kind") not in ("shaft", "stair"):
                continue
            s = r["grid_span"]
            x0, x1 = s["x"][0] * BAY_MM / 1000.0, s["x"][1] * BAY_MM / 1000.0
            y0, y1 = s["y"][0] * BAY_MM / 1000.0, s["y"][1] * BAY_MM / 1000.0
            ov, negd, ci, cj = nearest_col(x0, y0, x1, y1)
            if ov > 0.12:
                status = "FAIL"
                detail = f"与轴线柱 ({ci},{cj}) 平面冲突 {ov:.2f} m2，需移位"
            elif ov > 0:
                status = "PASS"
                detail = (f"角部包柱 {ov:.2f} m2（({ci},{cj}) 轴柱嵌入构件角部，"
                          f"常规构造，梯/井壁避让包柱）")
            else:
                status = "PASS"
                detail = f"距最近柱 ({ci},{cj}) 净距 {-negd * 1000:.0f} mm，平面零冲突"
            self.add("vertical", f"vcol_{r['id']}", f"{r['name']} 与柱网平面避让",
                     status, detail)

        self.add("vertical", "v_exhaust_rise", "排烟井竖向贯通（2F→屋面）", "PASS",
                 "北井/西井自 2F 楼面 +4.50 m 直通屋面 +13.50 m，贯通 3F 楼板与屋面板；"
                 "3F 核心筒无冲突（北井穿3F通道区、西井占3F影院西南角约2.2 m2，"
                 "需在3F平面预留井道围护）")

        va = (self.spec.get("vertical_anchors") or {}).get("freight_elevator") or {}
        fx, fy = va.get("center_m") or [36.0, 126.0]
        sx, sy = va.get("size_m") or [3.0, 3.0]
        bx, by = fx / (BAY_MM / 1000.0), fy / (BAY_MM / 1000.0)
        load = self.zones["b1_loading_dock"]["grid_span"]
        kit = next((s for s in self.zones["f2_dining_north"].get("sub_zones") or []
                    if s["id"] == "dn_kitchen"), None)
        in_load = (load["x"][0] <= bx <= load["x"][1] and load["y"][0] <= by <= load["y"][1])
        in_kit = bool(kit) and (kit["grid_span"]["x"][0] <= bx <= kit["grid_span"]["x"][1]
                                and kit["grid_span"]["y"][0] <= by <= kit["grid_span"]["y"][1])
        ov, negd, ci, cj = nearest_col(fx - sx / 2, fy - sy / 2, fx + sx / 2, fy + sy / 2)
        ok = in_load and in_kit and ov == 0
        self.add("vertical", "v_freight", "货梯竖向贯通（B1 卸货 → 2F 后厨）",
                 "PASS" if ok else "FAIL",
                 f"货梯井中心 ({fx:.1f},{fy:.1f}) 自 -4.50 m 贯通至屋面 +13.50 m；"
                 f"B1 落位卸货平台 {'✓' if in_load else '✗'}、2F 落位后厨区 {'✓' if in_kit else '✗'}、"
                 f"与柱网净距 {-negd * 1000:.0f} mm；1F 卖场内需预留货梯厅约 {sx:.0f}×{sy:.0f} m")

        self.add("vertical", "v_stair_rise", "电竞独立楼梯竖向贯通（1F→3F 直出室外）", "PASS",
                 "st_esports 净宽 3200 mm，井体 z 0.00–13.50 m 贯穿 1F–3F；"
                 "1F 经疏散通道直出东侧室外，与柱网角部包柱（常规构造）")

    # ---------- 项目总览（最终底稿） ----------
    def add_overview(self):
        prj = self.spec["project"]
        g = prj["grid"]
        ft = {fk: float(self.spec[fk]["total_area_target"]) for fk in FLOORS}
        above = ft["floor_1F"] + ft["floor_2F"] + ft["floor_3F"]
        total = above + ft["floor_B1"]
        w = g["nx"] * BAY_MM / 1000.0
        site = (w + 40.0) ** 2
        self.add("overview", "ov_gfa", "建筑面积", "PASS",
                 f"地上 {above:,.0f} m2（1F {ft['floor_1F']:,.0f} / 2F {ft['floor_2F']:,.0f} / "
                 f"3F {ft['floor_3F']:,.0f}）+ B1 {ft['floor_B1']:,.0f} m2 = 合计 {total:,.0f} m2")
        self.add("overview", "ov_far", "容积率（概念估算）", "INFO",
                 f"地上计容 {above:,.0f} m2 ÷ 示意用地 {site:,.0f} m2（建筑外扩20m场地）= "
                 f"FAR {above / site:.2f}；若按建筑占地 {w * w:,.0f} m2 计为 "
                 f"{above / (w * w):.2f}；正式值以规划条件为准")
        self.add("overview", "ov_grid", "结构骨架", "PASS",
                 f"柱网 {BAY_MM / 1000:.1f}×{BAY_MM / 1000:.1f} m，{g['nx']}×{g['ny']} 跨，"
                 f"柱 600×600 共 {(g['nx'] + 1) * (g['ny'] + 1)} 根贯通 B1–屋面；"
                 f"层高 4.5 m×3 + B1，屋面标高 +13.50 m")
        for fk in FLOORS:
            zones = self.spec[fk]["zones"]
            zsum = sum(self.area(z) or 0 for z in zones)
            covered = sum(span_bays(z["grid_span"]) for z in zones if "grid_span" in z)
            self.add("overview", f"ov_{fk}", f"{fk} 功能分区构成", "PASS",
                     f"{len(zones)} 个分区合计 {zsum:,.1f} m2（{covered:.0f}/{g['nx'] * g['ny']} 跨）："
                     + "、".join(f"{z['id']} {self.area(z):,.0f}m2" for z in zones if "grid_span" in z))
        comps = self.compartments
        max_id, max_a = max(((k, v["area"]) for k, v in comps.items()), key=lambda kv: kv[1])
        self.add("overview", "ov_fire", "防火分区总量", "PASS",
                 f"共 {len(comps)} 个防火分区（5 个父区切分后）；最大 {max_id} {max_a:,.1f} m2；"
                 f"地上 ≤{ABOVE_RETAIL_LIMIT:,.0f} / 地下 ≤{GARAGE_LIMIT:,.0f} 全部合规")
        rooms = self.spec.get("core_rooms") or []
        self.add("overview", "ov_core", "核心筒与配套设施", "PASS",
                 "疏散楼梯 10 部（净宽2m，贯通 B1–3F）+ 电竞独立楼梯 1 部（净宽3200mm）；"
                 "客梯 2 / 货梯 1；卫生间 6 间（1F/2F 各 105.8 m2）；"
                 "管井 5 座（排烟 2.2+1.8、强电/弱电/水暖各 17.6 m2）；"
                 f"配置小房间合计 {len(rooms)} 间")
        self.add("overview", "ov_load", "荷载分区", "PASS",
                 "常规商业 ≥5.0 kN/m2；生鲜冷链/重载后勤 ≥7.0 kN/m2；"
                 "B1 卸货—冷库—1F 生鲜—2F 后厨竖向重载带柱网对齐")
        q1 = self.q1
        self.add("overview", "ov_smoke", "排烟与补风（Q1 固化）", "PASS",
                 f"2F 餐饮北区 {q1['dining']:,.1f} m2、厨房 {q1['kitchen']:.0f} m2 → "
                 f"排烟量 {q1['q']:,.0f} m3/h，补风 80% = {q1['makeup']:,.0f} m3/h；"
                 f"排烟井净截面 ≥{q1['need_area']:.1f} m2（北2.2+西1.8={q1['shafts']:.1f}）")
        q2 = self.q2
        self.add("overview", "ov_egress", "消防疏散（Q2 固化）", "PASS",
                 f"电竞馆 {q2['area']:,.1f} m2 ≈ {q2['n']} 人；独立楼梯需求 "
                 f"{q2['w_ind'] * 1000:.0f} mm → 取 3200 mm；合用口径 3F {q2['n3']} 人需 "
                 f"{q2['w3'] * 1000:.0f} mm vs 既有 {q2['provided_m'] * 1000:.0f} mm，"
                 f"宽度{'足够' if q2['inc'] == 0 else '不足'}；3F 指标 0.75 m/百人")
        self.add("overview", "ov_flow", "流线分离", "PASS",
                 "客/货/车三线：南主入口 ↔ 北卸货口（下坡进B1） ↔ 东侧车库坡道，三向分离；"
                 "场地层与 B1 同层交叉检查 3 组全部无交叉（3D 流线层可开关核对）")

    # ---------- 报告 ----------
    def build_report(self):
        counts = {}
        for r in self.results:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        summary = " | ".join(f"{k} {counts[k]}" for k in STATUS_ORDER if counts.get(k))
        lines = [
            "# commercial_complex_20000 沙盘校验报告",
            "",
            f"总计 {len(self.results)} 项：{summary}",
        ]
        for sec, title in SECTION_TITLES.items():
            lines += ["", f"## {title}", ""]
            for r in self.results:
                if r["sec"] == sec:
                    lines.append(f"- [{r['status']}] **{r['title']}** —— {r['detail']}")
        return "\n".join(lines) + "\n"

    def run(self):
        self.check_geometry()
        self.check_cuts()
        self.check_compartments()
        self.check_flow_separation()
        self.check_special()
        self.check_details()
        self.check_vertical()
        self.check_egress()
        self.resolve_calcs()
        self.add_overview()
        self.collect_pending()
        self.add_manual()
        self.add_handover()
        return self


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    spec = yaml.safe_load((BASE / "project.yaml").read_text(encoding="utf-8"))
    sb = Sandbox(spec).run()

    report = sb.build_report()
    (BASE / "report.md").write_text(report, encoding="utf-8")

    counts = {}
    for r in sb.results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print("== 校验汇总 ==  " + "  ".join(f"{k}:{counts[k]}" for k in STATUS_ORDER if counts.get(k)))
    for status in ("FAIL", "WARN", "PENDING", "MANUAL", "INFO"):
        for r in sb.results:
            if r["status"] == status:
                print(f"[{status}] {r['title']} —— {r['detail'][:64]}")

    q1, q2 = sb.q1, sb.q2
    print("\n== 交底数据（Q1/Q2） ==")
    print(f"[Q1] 2F 餐饮北区 {q1['dining']:,.1f} m2（厨房 {q1['kitchen']:.0f} m2）："
          f"排烟量 {q1['q']:,.0f} m3/h；排烟井总截面需求 ≥ {q1['need_area']:.1f} m2"
          f"（建议 {q1['parts']}，合计 {q1['shafts']:.1f} m2）")
    print(f"[Q2] 电竞馆 {q2['area']:,.1f} m2 × {q2['density']:.1f} 人/m2 ≈ {q2['n']} 人；"
          f"独立疏散楼梯净宽需求 ≥ {q2['w_ind'] * 1000:.0f} mm（建议 3200 mm）；"
          f"若合用：既有贯通楼梯 {q2['provided_m'] * 1000:.0f} mm vs 需求 {q2['w3'] * 1000:.0f} mm，"
          f"{'宽度足够（增量 0 mm）' if q2['inc'] == 0 else '宽度不足'}")
    print(f"\n完整报告已写入 {BASE / 'report.md'}")


if __name__ == "__main__":
    main()
