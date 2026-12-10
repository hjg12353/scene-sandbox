# -*- coding: utf-8 -*-
"""生成 3D 沙盘 3d_preview.html：体块 + 楼板 + 柱网 + 交通核 + 场地边界 + 流线层（可开关）。"""
from pathlib import Path

import yaml
import plotly.graph_objects as go

BASE = Path(__file__).resolve().parent
BAY_M = 8.4
N = 17
W = BAY_M * N                      # 建筑边长 142.8 m
SITE_EXT = 20.0                    # 场地外扩
SLAB_T = 0.15                      # 楼板厚 150mm

FLOOR_RANGE = {
    "floor_B1": (-4.5, 0.0),
    "floor_1F": (0.0, 4.5),
    "floor_2F": (4.5, 9.0),
    "floor_3F": (9.0, 13.5),
}
FLOOR_TAG = {"floor_B1": "B1", "floor_1F": "1F", "floor_2F": "2F", "floor_3F": "3F"}

TYPE_COLORS = {
    "parking": "#d9d9d9", "loading": "#c49a6c", "cold_storage": "#a8d4e6",
    "mechanical": "#b0b0b0", "supermarket_sales": "#9fd39f", "retail_small": "#f4c27a",
    "atrium_circulation": "#f7e07a", "back_of_house": "#c9a6e0", "dining": "#f2a1a1",
    "retail_service": "#f7c6a3", "cinema": "#8e6bbf", "entertainment_esports": "#e58fd0",
    "fitness": "#7fc8c0", "reading_lounge": "#9ec7ea", "children_entertainment": "#f7b7d2",
}
ZONE_CN = {
    "b1_parking_A": "停车A", "b1_parking_B": "停车B", "b1_loading_dock": "卸货平台",
    "b1_cold_storage": "冷库", "b1_equipment": "设备用房",
    "f1_supermarket": "超市卖场", "f1_tenant_shops": "临街小铺", "f1_atrium": "中庭/通道",
    "f2_dining_north": "餐饮北区", "f2_retail_service": "零售服务",
    "f3_cinema": "影院", "f3_esports": "电竞馆", "f3_fitness": "健身",
    "f3_reading_kids": "阅读+儿童",
}

# ---- 阶段7：聚焦模式对象归组 + 子分区配色 ----
FOCUS_OF = {
    "f1_supermarket": "sm",
    "f2_dining_north": "dining",
    "f3_esports": "esports",
}
SUB_COLORS = {
    "sm_entry_front": "#e0e0e0", "sm_cashier": "#ffb300",
    "sm_aisle_ns_s": "#cfd8dc", "sm_aisle_ew": "#cfd8dc", "sm_aisle_ns_n": "#cfd8dc",
    "sm_shelves_sw": "#aed581", "sm_shelves_se": "#aed581",
    "sm_shelves_nw": "#aed581", "sm_shelves_ne": "#aed581",
    "sm_fresh_cold": "#4fc3f7", "sm_backroom": "#b39ddb",
    "dn_kitchen": "#e57373", "dn_dining": "#ffb74d",
}

# ---- 交通核位置（米）----
STAIR_CENTERS = [
    (4.2, 138.6), (63.0, 138.6), (79.8, 138.6), (138.6, 138.6),   # 北侧4部
    (4.2, 71.4), (138.6, 71.4),                                    # 东西长边中点
    (4.2, 4.2), (63.0, 4.2), (79.8, 4.2), (138.6, 4.2),            # 南侧4部
]
PE_CENTERS = [(67.0, 67.0), (74.0, 67.0)]                          # 客梯（南侧中庭）
FREIGHT_CENTER = (36.0, 126.0)                                     # 货梯（北侧后勤核，B1卸货⇄2F后厨）
ENTRANCE_RECT = (64.8, 78.0, -6.0, 0.0, 0.0, 6.0)                  # 南主入口体块
YARD_LOOP = [(4, 142.8), (92, 142.8), (92, 158), (4, 158), (4, 142.8)]
RAMP_XY = (142.8, 150.4, 56.0, 66.0)                               # 地库坡道口（东侧）

BOX_I = [0, 0, 4, 4, 0, 0, 1, 1, 2, 2, 3, 3]
BOX_J = [2, 3, 5, 6, 1, 5, 2, 6, 3, 7, 0, 4]
BOX_K = [1, 2, 6, 7, 5, 4, 6, 5, 7, 6, 4, 7]


def _verts(x0, x1, y0, y1, z0, z1):
    return ([x0, x1, x1, x0, x0, x1, x1, x0],
            [y0, y0, y1, y1, y0, y0, y1, y1],
            [z0, z0, z0, z0, z1, z1, z1, z1])


def add_multi_box(fig, boxes, color, name, opacity=1.0, meta=None,
                  showlegend=True, flatshading=True):
    X, Y, Z, I, J, K = [], [], [], [], [], []
    for k, (x0, x1, y0, y1, z0, z1) in enumerate(boxes):
        vx, vy, vz = _verts(x0, x1, y0, y1, z0, z1)
        o = 8 * k
        X += vx
        Y += vy
        Z += vz
        I += [o + a for a in BOX_I]
        J += [o + a for a in BOX_J]
        K += [o + a for a in BOX_K]
    fig.add_trace(go.Mesh3d(x=X, y=Y, z=Z, i=I, j=J, k=K, color=color, opacity=opacity,
                            name=name, meta=meta or {}, showlegend=showlegend,
                            flatshading=flatshading))


def add_quad_traces(fig, quads, color, name, opacity=0.30, meta=None, showlegend=True):
    X, Y, Z, I, J, K = [], [], [], [], [], []
    for k, pts in enumerate(quads):
        o = 4 * k
        X += [p[0] for p in pts]
        Y += [p[1] for p in pts]
        Z += [p[2] for p in pts]
        I += [o, o]
        J += [o + 1, o + 2]
        K += [o + 2, o + 3]
    fig.add_trace(go.Mesh3d(x=X, y=Y, z=Z, i=I, j=J, k=K, color=color, opacity=opacity,
                            name=name, meta=meta or {}, showlegend=showlegend,
                            flatshading=True))


def add_text(fig, x, y, z, text, color="#1e1e1e", size=10, meta=None):
    fig.add_trace(go.Scatter3d(x=[x], y=[y], z=[z], mode="text", text=[text],
                               textfont=dict(size=size, color=color),
                               showlegend=False, hoverinfo="skip", meta=meta or {}))


POST_SCRIPT = """
(function () {
  function init() {
    var gd = document.getElementById('sandbox3d');
    if (!gd || !gd.data || !gd.data.length) { setTimeout(init, 150); return; }
    var floors = ['B1', '1F', '2F', '3F'];
    var hidden = {'B1': false, '1F': false, '2F': false, '3F': false};
    var flows = ['pax', 'goods', 'vehicle'];
    var flowCN = {'pax': '客流', 'goods': '货流', 'vehicle': '车流'};
    var showFlows = true;
    var flowHidden = {'pax': false, 'goods': false, 'vehicle': false};
    var focus = 'all';
    var colHidden = true;
    var tourRunning = false, tourAbort = false;
    var btns = {}, flowBtns = {};
    var baseOpa = gd.data.map(function (tr) { return tr.opacity == null ? 1 : tr.opacity; });

    var panel = document.createElement('div');
    panel.style.cssText = 'position:fixed;top:14px;left:14px;z-index:9999;background:rgba(255,255,255,0.96);' +
      'border:1px solid #d8dee6;border-radius:10px;padding:10px 12px;font-family:"Microsoft YaHei",Arial,sans-serif;' +
      'box-shadow:0 3px 12px rgba(0,0,0,0.15);width:196px;';
    var t = document.createElement('div');
    t.textContent = '楼层显示 / 隐藏';
    t.style.cssText = 'font-size:13px;font-weight:700;color:#333;margin-bottom:8px;';
    panel.appendChild(t);

    function styleBtn(b, on, strong) {
      b.style.cssText = 'margin-right:6px;padding:5px 12px;border-radius:7px;cursor:pointer;font-size:12px;' +
        'border:1px solid ' + (on ? (strong || '#2f6fb3') : '#c3c9d1') + ';' +
        'background:' + (on ? (strong ? '#ffe6d6' : '#dcebfb') : '#f2f4f7') + ';' +
        'color:' + (on ? (strong ? '#8a3b00' : '#12395e') : '#8a919b') + ';';
    }
    floors.forEach(function (f) {
      var b = document.createElement('button');
      b.textContent = f;
      styleBtn(b, true);
      b.onclick = function () { hidden[f] = !hidden[f]; styleBtn(b, !hidden[f]); apply(); };
      btns[f] = b;
      panel.appendChild(b);
    });
    var all = document.createElement('button');
    all.textContent = '全部显示';
    all.style.cssText = 'padding:5px 12px;border-radius:7px;cursor:pointer;font-size:12px;' +
      'border:1px solid #c3c9d1;background:#fff;color:#333;';
    all.onclick = function () {
      floors.forEach(function (f) { hidden[f] = false; styleBtn(btns[f], true); });
      flows.forEach(function (f) { flowHidden[f] = false; styleBtn(flowBtns[f], true, '#e07b39'); });
      showFlows = true;
      master.textContent = '流线显示：开';
      styleBtn(master, true, '#e07b39');
      sel.value = 'all'; focus = 'all';
      colHidden = true; colBox.checked = false;
      apply();
    };
    panel.appendChild(all);

    var t2 = document.createElement('div');
    t2.textContent = '流线图层';
    t2.style.cssText = 'font-size:13px;font-weight:700;color:#333;margin:9px 0 8px 0;';
    panel.appendChild(t2);
    var master = document.createElement('button');
    master.textContent = '流线显示：开';
    styleBtn(master, true, '#e07b39');
    master.onclick = function () {
      showFlows = !showFlows;
      master.textContent = '流线显示：' + (showFlows ? '开' : '关');
      styleBtn(master, showFlows, '#e07b39');
      apply();
    };
    panel.appendChild(master);
    flows.forEach(function (f) {
      var b = document.createElement('button');
      b.textContent = flowCN[f];
      styleBtn(b, true, '#e07b39');
      b.onclick = function () { flowHidden[f] = !flowHidden[f]; styleBtn(b, !flowHidden[f], '#e07b39'); apply(); };
      flowBtns[f] = b;
      panel.appendChild(b);
    });

    var t3 = document.createElement('div');
    t3.textContent = '聚焦模式';
    t3.style.cssText = 'font-size:13px;font-weight:700;color:#333;margin:11px 0 6px 0;';
    panel.appendChild(t3);
    var FOCUS_FLOOR = {'sm': '1F', 'dining': '2F', 'esports': '3F'};
    var sel = document.createElement('select');
    sel.style.cssText = 'width:100%;box-sizing:border-box;padding:5px 8px;border-radius:7px;' +
      'border:1px solid #c3c9d1;font-size:12px;color:#333;background:#fff;margin-bottom:8px;';
    [['all', '全部显示'], ['sm', '只看超市（1F）'], ['dining', '只看餐饮（2F）'],
     ['esports', '只看电竞（3F）'], ['core', '只看核心筒'], ['flows', '只看流线'],
     ['xray', '垂直贯通（X射线）']]
      .forEach(function (o) {
        var op = document.createElement('option');
        op.value = o[0]; op.textContent = o[1];
        sel.appendChild(op);
      });
    sel.onchange = function () { setFocus(sel.value); };
    panel.appendChild(sel);

    var colLabel = document.createElement('label');
    colLabel.style.cssText = 'display:flex;align-items:center;gap:6px;font-size:12px;color:#333;cursor:pointer;';
    var colBox = document.createElement('input');
    colBox.type = 'checkbox';
    colBox.checked = false;
    colBox.onchange = function () { colHidden = !colBox.checked; apply(); };
    colLabel.appendChild(colBox);
    colLabel.appendChild(document.createTextNode('显示结构柱（默认隐藏）'));
    panel.appendChild(colLabel);

    var t4 = document.createElement('div');
    t4.textContent = '自动漫游';
    t4.style.cssText = 'font-size:13px;font-weight:700;color:#333;margin:11px 0 6px 0;';
    panel.appendChild(t4);
    var tourBtn = document.createElement('button');
    tourBtn.textContent = '开启漫游（约 24s）';
    tourBtn.style.cssText = 'width:100%;padding:6px 10px;border-radius:7px;cursor:pointer;font-size:12px;' +
      'border:1px solid #7a5aa6;background:#efe7f8;color:#4c2f7a;';
    tourBtn.onclick = function () {
      if (tourRunning) { tourAbort = true; return; }
      startTour();
    };
    panel.appendChild(tourBtn);

    document.body.appendChild(panel);

    var hint = document.createElement('div');
    hint.textContent = '拖拽旋转 · 滚轮缩放 · 左面板：楼层 / 流线 / 聚焦模式（含X射线垂直贯通） / 结构柱 / 自动漫游 · 深灰小盒=核心筒（卫/井/梯）';
    hint.style.cssText = 'position:fixed;bottom:12px;left:14px;z-index:9999;font-family:"Microsoft YaHei",' +
      'Arial,sans-serif;font-size:12px;color:#666;background:rgba(255,255,255,0.85);padding:4px 10px;border-radius:6px;';
    document.body.appendChild(hint);

    function V(x, y, z) { return {x: x, y: y, z: z}; }
    function lerp3(a, b, t) { return V(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t); }
    function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function cam(eye, ctr) {
      Plotly.relayout(gd, 'scene.camera', {eye: eye, center: ctr, up: V(0, 0, 1)});
    }
    function animCamera(fe, fc, te, tc, dur, cb) {
      var t0 = performance.now();
      function frame() {
        if (tourAbort) { if (cb) cb(); return; }
        var t = Math.min(1, (performance.now() - t0) / dur);
        cam(lerp3(fe, te, ease(t)), lerp3(fc, tc, ease(t)));
        if (t < 1) { requestAnimationFrame(frame); } else if (cb) { cb(); }
      }
      requestAnimationFrame(frame);
    }
    function orbit(c, r, a0, a1, zEye, dur, cb) {
      var t0 = performance.now();
      function frame() {
        if (tourAbort) { if (cb) cb(); return; }
        var t = Math.min(1, (performance.now() - t0) / dur);
        var a = a0 + (a1 - a0) * ease(t);
        Plotly.relayout(gd, 'scene.camera', {
          eye: V(c.x + r * Math.cos(a), c.y + r * Math.sin(a), zEye),
          center: V(c.x, c.y, c.z), up: V(0, 0, 1)});
        if (t < 1) { requestAnimationFrame(frame); } else if (cb) { cb(); }
      }
      requestAnimationFrame(frame);
    }

    function setFocus(name) {
      focus = name;
      sel.value = name;
      var f = FOCUS_FLOOR[name];
      if (f && hidden[f]) { hidden[f] = false; styleBtn(btns[f], true); }
      apply();
      if (name === 'xray') {
        animCamera(V(1.9, -2.0, 1.1), V(0, 0, -0.04), V(1.05, -1.42, 0.52), V(0, 0, -0.04), 1100);
      }
    }

    function startTour() {
      tourRunning = true; tourAbort = false;
      tourBtn.textContent = '停止漫游';
      var steps = [
        function (next) { setFocus('all'); animCamera(V(1.6, -2.2, 2.0), V(0, 0, 0), V(0, -0.76, 0.73), V(0, -0.35, -0.01), 2600, next); },
        function (next) { animCamera(V(0, -0.76, 0.73), V(0, -0.35, -0.01), V(0.007, -0.54, -0.037), V(0.007, -0.486, -0.014), 2000, next); },
        function (next) { animCamera(V(0.007, -0.54, -0.037), V(0.007, -0.486, -0.014), V(0.060, -0.109, -0.043), V(0.060, 0.003, -0.043), 2600, next); },
        function (next) { setFocus('sm'); animCamera(V(0.060, -0.109, -0.043), V(0.060, 0.003, -0.043), V(-0.28, -0.062, 0.56), V(-0.198, 0.29, -0.086), 2400, next); },
        function (next) { orbit(V(-0.198, 0.29, -0.086), 0.52, -Math.PI / 2, Math.PI * 1.5, 0.42, 5600, next); },
        function (next) { setFocus('dining'); animCamera(V(-0.198, -0.23, 0.42), V(-0.198, 0.29, -0.086), V(-0.486, -0.109, 0.50), V(-0.313, 0.29, -0.086), 2200, next); },
        function (next) { orbit(V(-0.313, 0.29, -0.086), 0.50, Math.PI * 0.1, Math.PI * 2.1, 0.44, 5600, next); },
        function (next) { setFocus('all'); animCamera(V(0.163, 0.445, 0.44), V(-0.313, 0.29, -0.086), V(1.6, -2.2, 2.0), V(0, 0, 0), 2600, next); }
      ];
      (function run(i) {
        if (tourAbort || i >= steps.length) { finishTour(); return; }
        steps[i](function () { run(i + 1); });
      })(0);
    }
    function finishTour() {
      tourRunning = false; tourAbort = false;
      tourBtn.textContent = '开启漫游（约 24s）';
    }

    function apply() {
      var vis = [], opa = [];
      gd.data.forEach(function (tr, idx) {
        var m = tr.meta || {};
        if (m.structure === 'columns') {
          vis.push(focus === 'xray' ? true : !colHidden);
          opa.push(focus === 'xray' ? 0.22 : baseOpa[idx]);
          return;
        }
        var v = true;
        if (m.flow) { v = showFlows && !flowHidden[m.flow]; }
        if (m.floor) { v = v && !hidden[m.floor]; }
        if (focus === 'xray') {
          var f0 = m.focus || 'other';
          var r0 = m.role || 'zone';
          if (r0 === 'flow') { vis.push(false); opa.push(baseOpa[idx]); return; }
          vis.push(v);
          if (f0 === 'core') {
            var vert = (m.kind === 'shaft' || m.kind === 'stair' || m.vt === true);
            if (vert) { opa.push(r0 === 'label' ? 0.95 : 1.0); }
            else { opa.push(0.10); }
          } else if (r0 === 'slab') {
            opa.push(Math.min(baseOpa[idx], 0.35));
          } else {
            opa.push(r0 === 'label' ? 0.02 : 0.03);
          }
          return;
        }
        vis.push(v);
        if (!v || focus === 'all') { opa.push(baseOpa[idx]); return; }
        var f = m.focus || 'other';
        var hit = (focus === 'flows') ? (f === 'flows') : (f === focus);
        if (!hit) { opa.push(0.05); return; }
        var role = m.role || 'zone';
        if (role === 'zone') { opa.push(0.08); }
        else if (role === 'sub') { opa.push(0.97); }
        else { opa.push(baseOpa[idx]); }
      });
      Plotly.restyle(gd, {'visible': vis, 'opacity': opa});
    }
    apply();
  }
  if (document.readyState === 'complete') { init(); } else { window.addEventListener('load', init); }
})();
"""

# ---- 流线几何（米）----
PAX_QUADS = [  # 客流：南入口→中庭→扶梯→各层前场
    [(66, -12, 0.08), (76, -12, 0.08), (76, 58.8, 0.08), (66, 58.8, 0.08)],      # 入口→中庭
    [(66, 58.8, 0.08), (76, 58.8, 0.08), (76, 84, 0.08), (66, 84, 0.08)],        # 中庭
    [(66, 71, 0.08), (76, 71, 0.08), (76, 71, 13.42), (66, 71, 13.42)],          # 竖向（扶梯/电梯井）
    [(66, 84, 0.08), (76, 84, 0.08), (76, 105, 0.08), (66, 105, 0.08)],          # 1F 超市前场（止于货流带前）
    [(30, 82, 4.58), (76, 82, 4.58), (76, 88, 4.58), (30, 88, 4.58)],            # 2F 前场
    [(10, 83, 9.08), (76, 83, 9.08), (76, 89, 9.08), (10, 89, 9.08)],            # 3F 前场
]
GOODS_QUADS = [  # 货流：北侧场地→下坡→卸货平台(B1)→货梯→后厨(2F)
    [(8, 142.8, 0.08), (84, 142.8, 0.08), (84, 155, 0.08), (8, 155, 0.08)],      # 货车场
    [(30, 142.8, 0.08), (40, 142.8, 0.08), (40, 124, -4.42), (30, 124, -4.42)],  # 下坡段
    [(30, 128, -4.42), (40, 128, -4.42), (40, 110, -4.42), (30, 110, -4.42)],    # B1 卸货带
    [(34.9, 126.0, -4.42), (37.1, 126.0, -4.42), (37.1, 126.0, 9.0), (34.9, 126.0, 9.0)],  # 货梯竖井
]
VEHICLE_QUADS = [  # 车流：场地外部→坡道口→B1 停车区
    [(150.4, 56, 0.08), (160, 56, 0.08), (160, 66, 0.08), (150.4, 66, 0.08)],    # 场地引入
    [(95, 56, -4.42), (142.8, 56, -4.42), (142.8, 66, -4.42), (95, 66, -4.42)],  # B1 入库
]


def _overlap(a, b):
    return (min(a[2], b[2]) - max(a[0], b[0]) > 0) and (min(a[3], b[3]) - max(a[1], b[1]) > 0)


def check_flows():
    pax_grade = (66, -12, 76, 105)
    goods_grade = (8, 142.8, 84, 155)
    veh_grade = (142.8, 56, 160, 66)
    goods_b1 = (30, 110, 40, 142.8)
    veh_b1 = (95, 56, 142.8, 66)
    checks = [
        ("客流 vs 货流（场地层）", _overlap(pax_grade, goods_grade)),
        ("客流 vs 车流（场地层）", _overlap(pax_grade, veh_grade)),
        ("货流 vs 车流（B1 层）", _overlap(goods_b1, veh_b1)),
    ]
    out = []
    for name, bad in checks:
        out.append(f"[flow-check] {name}: {'FAIL 存在同层交叉' if bad else 'PASS 无交叉'}")
    return out


def main():
    spec = yaml.safe_load((BASE / "project.yaml").read_text(encoding="utf-8"))
    fig = go.Figure()

    # 1) 功能体块 + 顶面描边 + 标签
    for fk, (z0, z1) in FLOOR_RANGE.items():
        tag = FLOOR_TAG[fk]
        for z in spec[fk]["zones"]:
            if "grid_span" not in z:
                continue
            xs, ys = z["grid_span"]["x"], z["grid_span"]["y"]
            x0, x1, y0, y1 = xs[0] * BAY_M, xs[1] * BAY_M, ys[0] * BAY_M, ys[1] * BAY_M
            area = (xs[1] - xs[0]) * (ys[1] - ys[0]) * BAY_M * BAY_M
            cn = ZONE_CN.get(z["id"], z["id"])
            fc = z.get("fire_compartment", "-")
            color = TYPE_COLORS.get(z["type"], "#cccccc")
            foc = FOCUS_OF.get(z["id"], "other")
            add_multi_box(fig, [(x0, x1, y0, y1, z0, z1)], color, cn, opacity=0.92,
                          meta={"floor": tag, "focus": foc, "role": "zone"})
            fig.data[-1].hovertext = f"{tag} · {cn}<br>面积 {area:,.0f} m² · 防火分区 {fc}<br>标高 {z0:+.1f} ~ {z1:+.1f} m"
            fig.data[-1].hoverinfo = "text"
            ex = [x0, x1, x1, x0, x0, None, x0, x0, None, x1, x1, None, x1, x1, None, x0, x0]
            ey = [y1, y1, y0, y0, y1, None, y0, y0, None, y0, y0, None, y1, y1, None, y1, y1]
            ez = [z1, z1, z1, z1, z1, None, z0, z1, None, z0, z1, None, z0, z1, None, z0, z1]
            fig.add_trace(go.Scatter3d(x=ex, y=ey, z=ez, mode="lines",
                                       line=dict(color="#3a3a3a", width=2),
                                       showlegend=False, hoverinfo="skip",
                                       meta={"floor": tag, "focus": foc, "role": "edge"}))
            add_text(fig, (x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.42, f"{cn} {area:,.0f}m²",
                     size=9.5, meta={"floor": tag, "focus": foc, "role": "label"})

    # 1.5) 核心筒小房间（阶段6：灰色实体盒；管井/楼梯贯通至屋面）
    CORE_GRAY = "#8a8f96"
    for r in spec.get("core_rooms") or []:
        s = r["grid_span"]
        x0, x1 = s["x"][0] * BAY_M, s["x"][1] * BAY_M
        y0, y1 = s["y"][0] * BAY_M, s["y"][1] * BAY_M
        fk = "floor_" + r["floor"]
        z0, z1 = FLOOR_RANGE[fk]
        kind = r.get("kind")
        if kind == "shaft":
            z1 = 13.5
        elif kind == "stair":
            z0, z1 = 0.0, 13.5
        elif kind == "exit_corridor":
            z0, z1 = 0.05, 0.55
        tag = FLOOR_TAG[fk]
        add_multi_box(fig, [(x0, x1, y0, y1, z0, z1)], CORE_GRAY, r["name"],
                      opacity=0.97, meta={"floor": tag, "focus": "core", "role": "sub",
                                          "kind": kind},
                      showlegend=False)
        fig.data[-1].hovertext = (f"{r['name']}（{kind}）<br>面积 {(x1 - x0) * (y1 - y0):,.1f} m² · "
                                  f"楼层 {r['floor']}")
        fig.data[-1].hoverinfo = "text"
        add_text(fig, (x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.25, r["name"],
                 size=7.0, meta={"floor": tag, "focus": "core", "role": "label",
                                 "kind": kind})

    # 1.6) 大空间内部子分区（阶段7：超市/餐饮地面色板，聚焦模式下清晰可见）
    for fk, (z0, z1) in FLOOR_RANGE.items():
        tag = FLOOR_TAG[fk]
        for z in spec[fk]["zones"]:
            subs = z.get("sub_zones") or []
            if not subs:
                continue
            foc = FOCUS_OF.get(z["id"], "other")
            for s in subs:
                sp = s["grid_span"]
                x0, x1 = sp["x"][0] * BAY_M, sp["x"][1] * BAY_M
                y0, y1 = sp["y"][0] * BAY_M, sp["y"][1] * BAY_M
                area = (sp["x"][1] - sp["x"][0]) * (sp["y"][1] - sp["y"][0]) * BAY_M * BAY_M
                add_multi_box(fig, [(x0, x1, y0, y1, z0 + 0.06, z0 + 0.5)],
                              SUB_COLORS.get(s["id"], "#bdbdbd"), s["name"], opacity=0.95,
                              meta={"floor": tag, "focus": foc, "role": "sub"},
                              showlegend=False)
                fig.data[-1].hovertext = (f"{tag} · {s['name']}<br>面积 {area:,.0f} m²"
                                          f"（{area / BAY_M / BAY_M:.1f} 跨）")
                fig.data[-1].hoverinfo = "text"
                add_text(fig, (x0 + x1) / 2, (y0 + y1) / 2, z0 + 0.66,
                         f"{s['name']} {area:,.0f}m²", size=6.5,
                         meta={"floor": tag, "focus": foc, "role": "label"})

    # 2) 楼板（150mm，半透明灰，全网格）
    for i, zs in enumerate([-4.5, 0.0, 4.5, 9.0, 13.5]):
        tag = {(-4.5): "B1", 0.0: "1F", 4.5: "2F", 9.0: "3F", 13.5: None}[zs]
        meta = {"focus": "other", "role": "slab"}
        if tag:
            meta["floor"] = tag
        add_multi_box(fig, [(0, W, 0, W, zs - SLAB_T - 0.02, zs - 0.02)], "#9aa4b0",
                      "楼板（半透明，150mm）" if i == 0 else "楼板",
                      opacity=0.35, meta=meta,
                      showlegend=(i == 0))

    # 3) 结构柱网（18×18 交点，600×600，贯通全层；默认隐藏，面板可开）
    cols = []
    for i in range(N + 1):
        for j in range(N + 1):
            cx, cy = i * BAY_M, j * BAY_M
            cols.append((cx - 0.3, cx + 0.3, cy - 0.3, cy + 0.3, -4.5, 13.5))
    add_multi_box(fig, cols, "#5a5f66", "结构柱 600×600（18×18=324根）", opacity=1.0,
                  meta={"structure": "columns", "focus": "other", "role": "column"},
                  showlegend=False)

    # 4) 疏散楼梯 ×10（净宽2m，贯穿全层）
    stairs = [(cx - 1.0, cx + 1.0, cy - 1.3, cy + 1.3, -4.5, 13.5) for cx, cy in STAIR_CENTERS]
    add_multi_box(fig, stairs, "#455a64", "疏散楼梯 ×10（净宽2m）", opacity=1.0,
                  meta={"focus": "core", "role": "sub", "kind": "stair", "vt": True})

    # 5) 客梯（中庭，透明蓝）+ 扶梯
    pe = [(cx - 1.2, cx + 1.2, cy - 1.2, cy + 1.2, -4.5, 13.5) for cx, cy in PE_CENTERS]
    add_multi_box(fig, pe, "#1e88e5", "客梯（中庭，透明蓝）", opacity=0.45,
                  meta={"focus": "core", "role": "sub", "vt": True})
    add_quad_traces(fig, [
        [(61, 76, 0.08), (63.4, 76, 0.08), (63.4, 68, 4.58), (61, 68, 4.58)],
        [(77, 76, 4.58), (79.4, 76, 4.58), (79.4, 68, 9.08), (77, 68, 9.08)],
    ], "#4fc3f7", "扶梯 1F→3F（中庭）", opacity=0.55,
        meta={"focus": "core", "role": "sub", "vt": True})

    # 6) 货梯（北侧后勤核，深绿；B1 卸货 ⇄ 2F 后厨）
    va = spec.get("vertical_anchors") or {}
    fx, fy = (va.get("freight_elevator") or {}).get("center_m") or list(FREIGHT_CENTER)
    add_multi_box(fig, [(fx - 1.5, fx + 1.5, fy - 1.5, fy + 1.5, -4.5, 13.5)],
                  "#1b5e20", "货梯（北侧后勤核）", opacity=0.90,
                  meta={"focus": "core", "role": "sub", "vt": True})

    # 7) 出入口：南主入口（红）/ 货车场线框（橙）/ 地库坡道（灰楔）
    ex0, ex1, ey0, ey1, ez0, ez1 = ENTRANCE_RECT
    add_multi_box(fig, [(ex0, ex1, ey0, ey1, ez0, ez1)], "#d62728", "南主入口", opacity=0.92,
                  meta={"focus": "other", "role": "zone"})
    fig.add_trace(go.Scatter3d(
        x=[p[0] for p in YARD_LOOP], y=[p[1] for p in YARD_LOOP],
        z=[0.08] * len(YARD_LOOP), mode="lines",
        line=dict(color="#f57c00", width=4), name="货车出入口/回车场（线框）",
        meta={"focus": "flows", "role": "flow"}))
    rx0, rx1, ry0, ry1 = RAMP_XY
    ramp_x = [rx0, rx1, rx1, rx0, rx0, rx1, rx1, rx0]
    ramp_y = [ry0, ry0, ry1, ry1, ry0, ry0, ry1, ry1]
    ramp_z = [-4.7, -4.7, -4.7, -4.7, -4.48, -0.2, -0.2, -4.48]
    fig.add_trace(go.Mesh3d(x=ramp_x, y=ramp_y, z=ramp_z, i=BOX_I, j=BOX_J, k=BOX_K,
                            color="#607d8b", opacity=0.9, name="地下车库坡道口（东侧）",
                            flatshading=True, meta={"focus": "flows", "role": "flow"}))

    # 8) 场地地坪（-4.5 以下外扩 20m，浅绿）
    add_multi_box(fig, [(-SITE_EXT, W + SITE_EXT, -SITE_EXT, W + SITE_EXT, -5.4, -4.7)],
                  "#c8e6c9", "场地地坪（道路/周边地块）", opacity=0.95,
                  meta={"focus": "other", "role": "slab"})

    # 9) 流线层
    add_quad_traces(fig, PAX_QUADS, "#1e88e5", "客流流线", opacity=0.28,
                    meta={"flow": "pax", "focus": "flows", "role": "flow"})
    add_quad_traces(fig, GOODS_QUADS, "#f57c00", "货流流线", opacity=0.30,
                    meta={"flow": "goods", "focus": "flows", "role": "flow"})
    add_quad_traces(fig, VEHICLE_QUADS, "#757575", "车流流线", opacity=0.35,
                    meta={"flow": "vehicle", "focus": "flows", "role": "flow"})

    # 10) 核心要素文字
    add_text(fig, 71.4, -3.0, 7.2, "南主入口", color="#d62728", size=11,
             meta={"focus": "other", "role": "label"})
    add_text(fig, 48.0, 152.0, 2.2, "货车出入口/回车场", color="#f57c00", size=11,
             meta={"focus": "flows", "role": "label"})
    add_text(fig, 146.6, 61.0, 2.6, "地下车库坡道口", color="#546e7a", size=11,
             meta={"focus": "flows", "role": "label"})
    add_text(fig, fx, fy, 14.6, "货梯", color="#1b5e20", size=10,
             meta={"focus": "core", "role": "label"})
    add_text(fig, 70.0, 62.0, 14.4, "客梯/扶梯（中庭）", color="#1565c0", size=10,
             meta={"focus": "core", "role": "label"})

    fig.update_layout(
        title=dict(text="commercial_complex_20000 · 3D 沙盘（体块/柱网 + 交通核 + 流线 + 核心筒 + 子分区 + 垂直贯通/漫游）",
                   x=0.5, font=dict(size=18)),
        scene=dict(
            xaxis=dict(title="X（m）", range=[-24, 166], backgroundcolor="rgba(246,248,251,1)",
                       gridcolor="#dde3ea"),
            yaxis=dict(title="Y（m）", range=[-24, 166], backgroundcolor="rgba(246,248,251,1)",
                       gridcolor="#dde3ea"),
            zaxis=dict(title="标高（m）", range=[-8, 17], backgroundcolor="rgba(246,248,251,1)",
                       gridcolor="#dde3ea"),
            aspectmode="manual", aspectratio=dict(x=1.3, y=1.3, z=0.72),
            camera=dict(eye=dict(x=1.65, y=1.55, z=0.95)),
        ),
        legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.78)", font=dict(size=9.5)),
        margin=dict(l=0, r=0, t=54, b=0),
        paper_bgcolor="white",
    )

    html = fig.to_html(
        full_html=True, include_plotlyjs=True, div_id="sandbox3d",
        post_script=POST_SCRIPT,
        config={"displaylogo": False, "responsive": True},
    )
    out = BASE / "3d_preview.html"
    out.write_text(html, encoding="utf-8")
    print(f"3D preview generated: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    for line in check_flows():
        print(line)


if __name__ == "__main__":
    main()
