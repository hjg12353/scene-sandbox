
(function () {
'use strict';
var D = window.__BP_DATA__;
var W = D.W;
var state = { floor: 'all', flows: true, labels: true, cols: false };

var scene = new THREE.Scene();
var BG = new THREE.Color(0xe9f1f8).convertSRGBToLinear();
scene.background = BG;
scene.fog = new THREE.Fog(BG, 500, 1400);

var camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.3, 3200);
camera.up.set(0, 0, 1);
camera.position.set(190, -160, 100);

var renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
document.getElementById('view').appendChild(renderer.domElement);

var controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(71.4, 71.4, 6);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minPolarAngle = 0.03;
controls.minDistance = 4;
controls.maxDistance = 1000;
controls.update();

scene.add(new THREE.HemisphereLight(0xdcecff, 0xb9c2ae, 0.30));
scene.add(new THREE.AmbientLight(0xffffff, 0.10));
var sun = new THREE.DirectionalLight(0xfff1dd, 0.95);
sun.position.set(-200, -60, 260);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -190; sun.shadow.camera.right = 190;
sun.shadow.camera.top = 190; sun.shadow.camera.bottom = -190;
sun.shadow.camera.near = 40; sun.shadow.camera.far = 900;
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.3;
sun.target.position.set(71.4, 71.4, 0);
scene.add(sun); scene.add(sun.target);
var fill = new THREE.DirectionalLight(0xdbe7ff, 0.08);
fill.position.set(260, 180, 150);
fill.target.position.set(71.4, 71.4, 0);
scene.add(fill); scene.add(fill.target);

var STDS = {}, FLATS = {};
function std(c, r) {
  var k = c + '_' + (r === undefined ? 0.9 : r);
  if (!STDS[k]) {
    var m = new THREE.MeshStandardMaterial({ color: c, roughness: r === undefined ? 0.9 : r, metalness: 0.02 });
    m.color.convertSRGBToLinear();
    STDS[k] = m;
  }
  return STDS[k];
}
function flat(c, op) {
  var k = c + '_' + op;
  if (!FLATS[k]) {
    var m = new THREE.MeshBasicMaterial({ color: c, transparent: op < 1, opacity: op,
      side: THREE.DoubleSide, depthWrite: false });
    m.color.convertSRGBToLinear();
    FLATS[k] = m;
  }
  return FLATS[k];
}
var MAT = {
  slab: std(0xc7c9cb, 0.95),
  roof: std(0xb9c4b0, 0.95),
  white: std(0xf7f3ea, 0.9),
  column: std(0xa8acb1, 0.85),
  core: std(0x4b5a63, 0.85),
  glass: new THREE.MeshPhysicalMaterial({ color: 0x9cc9ea, transparent: true, opacity: 0.26,
    roughness: 0.15, metalness: 0.05, side: THREE.DoubleSide, depthWrite: false }),
  esc: new THREE.MeshPhysicalMaterial({ color: 0x8fd0ef, transparent: true, opacity: 0.6,
    roughness: 0.25, metalness: 0.05, side: THREE.DoubleSide }),
  shop: std(0xf1ece2, 0.9),
  sign: std(0x6b5a48, 0.9),
  line: new THREE.MeshBasicMaterial({ color: 0xf2f2ee }),
  pax: new THREE.MeshBasicMaterial({ color: 0x1e88e5, transparent: true, opacity: 0.55,
    side: THREE.DoubleSide, depthWrite: false }),
  goods: new THREE.MeshBasicMaterial({ color: 0xf57c00, transparent: true, opacity: 0.6,
    side: THREE.DoubleSide, depthWrite: false })
};
[MAT.slab, MAT.roof, MAT.white, MAT.column, MAT.core, MAT.glass, MAT.esc, MAT.shop, MAT.sign, MAT.line, MAT.pax, MAT.goods]
  .forEach(function (m) { if (m.color) m.color.convertSRGBToLinear(); });

var gRoot = new THREE.Group();
var gFloors = {}, gFac = {}, gCols = {}, gRoof = new THREE.Group(),
    gEnv = new THREE.Group(), gCorr = new THREE.Group(),
    gFlows = new THREE.Group(), gLabels = new THREE.Group(), gSite = new THREE.Group();
gRoot.add(gRoof, gEnv, gCorr, gFlows, gLabels, gSite);
scene.add(gRoot);

function box(x0, x1, y0, y1, z0, z1, mat, noShadow) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return null;
  var m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  if (!noShadow) { m.castShadow = true; m.receiveShadow = true; }
  return m;
}

function slabMesh(holes, z, t, mat) {
  var shape = new THREE.Shape();
  shape.moveTo(0, 0); shape.lineTo(W, 0); shape.lineTo(W, W); shape.lineTo(0, W); shape.closePath();
  (holes || []).forEach(function (h) {
    var p = new THREE.Path();
    p.moveTo(h[0], h[2]); p.lineTo(h[1], h[2]); p.lineTo(h[1], h[3]); p.lineTo(h[0], h[3]); p.closePath();
    shape.holes.push(p);
  });
  var geo = new THREE.ExtrudeGeometry(shape, { depth: t, bevelEnabled: false });
  var m = new THREE.Mesh(geo, mat);
  m.position.z = z - t;
  m.castShadow = m.receiveShadow = true;
  return m;
}

function strip(p0, p1, z, colorMat, width, h) {
  var dx = p1[0] - p0[0], dy = p1[1] - p0[1];
  var len = Math.hypot(dx, dy);
  if (len < 0.2) return;
  var geo = new THREE.BoxGeometry(len, width, h);
  var m = new THREE.Mesh(geo, colorMat);
  m.position.set((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z);
  m.rotation.z = Math.atan2(dy, dx);
  gFlows.add(m);
}

/* ---------- 场地 ---------- */
(function buildSite() {
  var g = new THREE.Mesh(new THREE.PlaneGeometry(W + 40, W + 40), std(0xc7d3ab, 1.0));
  g.position.set(W / 2, W / 2, -0.06);
  g.receiveShadow = true;
  gSite.add(g);
  gSite.add(box(0, W, 0, W, -0.18, -0.02, std(0xe5ddca, 1.0), true));
  // 南主入口雨棚
  gSite.add(box(62.4, 79.6, -3.6, 1.8, 5.2, 5.7, std(0xf2eee6, 0.8)));
  // 东/西次入口 + 北侧货口雨棚
  gSite.add(box(W, W + 3.8, 52, 70, 5.2, 5.7, std(0xf2eee6, 0.8)));
  gSite.add(box(-3.8, 0, 52, 70, 5.2, 5.7, std(0xf2eee6, 0.8)));
  gSite.add(box(26, 44, W, W + 3.8, 5.2, 5.7, std(0xe6dcc6, 0.8)));
  // 1F 门框（南/东/西/北货口）
  [[64.6, 66.2], [75.8, 77.4]].forEach(function (p) {
    gSite.add(box(p[0], p[1], -0.35, 0.35, 0, 3.6, std(0x4a4f55, 0.6)));
  });
  [[54, 56], [66, 68]].forEach(function (p) {
    gSite.add(box(W - 0.35, W + 0.35, p[0], p[1], 0, 3.6, std(0x4a4f55, 0.6)));
    gSite.add(box(-0.35, 0.35, p[0], p[1], 0, 3.6, std(0x4a4f55, 0.6)));
  });
  gSite.add(box(29.7, 30.0, W - 0.35, W + 0.35, 0, 4.0, std(0x4a4f55, 0.6)));
  gSite.add(box(40.0, 40.3, W - 0.35, W + 0.35, 0, 4.0, std(0x4a4f55, 0.6)));
  // 北侧货车坡道（示意）
  var r = D.site.ramp;
  var geo = new THREE.BoxGeometry(r[1] - r[0], Math.hypot(r[3] - r[2], 4.5), 0.35);
  var m = new THREE.Mesh(geo, std(0x9aa0a5, 0.95));
  m.position.set((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, -2.2);
  m.rotation.x = Math.atan2(4.5, r[3] - r[2]);
  gSite.add(m);
})();

/* ---------- 楼层：楼板 + 区域 + 店铺 + 核心筒 + 外立面 ---------- */
/* ---------- 合批池 ---------- */
var POOLS = {};

function poolOf(key, g) {
  if (!POOLS[key]) POOLS[key] = { g: g, box: {}, cyl: {} };
  return POOLS[key];
}

function flushPool(pool) {
  var m4 = new THREE.Matrix4();
  var quat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);
  var pos = new THREE.Vector3(), scl = new THREE.Vector3();
  Object.keys(pool.box).forEach(function (k) {
    var e = pool.box[k], n = e.m.length;
    if (!n) return;
    var im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), e.mat, n);
    for (var i = 0; i < n; i++) {
      var r = e.m[i];
      m4.makeScale(r[1] - r[0], r[3] - r[2], r[5] - r[4]);
      m4.setPosition((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (r[4] + r[5]) / 2);
      im.setMatrixAt(i, m4);
    }
    im.instanceMatrix.needsUpdate = true;
    if (!e.ns) { im.castShadow = true; im.receiveShadow = true; }
    pool.g.add(im);
  });
  Object.keys(pool.cyl).forEach(function (k) {
    var e = pool.cyl[k], n = e.m.length;
    if (!n) return;
    var im = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, e.seg), e.mat, n);
    for (var i = 0; i < n; i++) {
      var r = e.m[i];
      pos.set(r[0], r[1], (r[3] + r[4]) / 2);
      scl.set(r[2], r[4] - r[3], r[2]);
      m4.compose(pos, quat, scl);
      im.setMatrixAt(i, m4);
    }
    im.instanceMatrix.needsUpdate = true;
    if (!e.ns) { im.castShadow = true; im.receiveShadow = true; }
    pool.g.add(im);
  });
}

function pushBox(pool, mat, ns, x0, x1, y0, y1, z0, z1) {
  var k = 'b' + mat.uuid + (ns ? 'n' : 's');
  var e = pool.box[k] || (pool.box[k] = { mat: mat, ns: ns, m: [] });
  e.m.push([x0, x1, y0, y1, z0, z1]);
}

function pushCyl(pool, mat, seg, ns, x, y, r, z0, z1) {
  var k = 'c' + mat.uuid + '_' + seg + (ns ? 'n' : 's');
  var e = pool.cyl[k] || (pool.cyl[k] = { mat: mat, ns: ns, seg: seg, m: [] });
  e.m.push([x, y, r, z0, z1]);
}

D.floors.forEach(function (f) {
  var g = new THREE.Group();
  gFloors[f.key] = g;
  gRoot.add(g);
  g.add(slabMesh(f.holes, f.z, f.t || 0.2, MAT.slab));

  f.zones.forEach(function (z) {
    if (z.x1 - z.x0 < 0.2 || z.y1 - z.y0 < 0.2) return;
    // 2F/3F 的中庭是挑空，不铺区域色块
    if ((f.key === '2F' || f.key === '3F') && z.name.indexOf('中庭') >= 0) return;
    var m = box(z.x0, z.x1, z.y0, z.y1, f.z + 0.01, f.z + 0.07, flat(z.c, 0.92), true);
    if (m) g.add(m);
  });
  var pool = poolOf('floor:' + f.key, g);
  f.units.forEach(function (u) {
    if (u.x1 - u.x0 < 0.2 || u.y1 - u.y0 < 0.2) return;
    pushBox(pool, flat(u.c, 0.95), true, u.x0, u.x1, u.y0, u.y1, f.z + 0.08, f.z + 0.12);
    // 店铺隔断：让铺位从“色块”变成有墙的店
    if (f.key !== 'B1') {
      var t = 0.09, sz0 = f.z + 0.12, sz1 = f.z + 2.1;
      pushBox(pool, MAT.shop, true, u.x0, u.x1, u.y0 - t, u.y0 + t, sz0, sz1);
      pushBox(pool, MAT.shop, true, u.x0, u.x1, u.y1 - t, u.y1 + t, sz0, sz1);
      pushBox(pool, MAT.shop, true, u.x0 - t, u.x0 + t, u.y0, u.y1, sz0, sz1);
      pushBox(pool, MAT.shop, true, u.x1 - t, u.x1 + t, u.y0, u.y1, sz0, sz1);
      var sb0 = f.z + 2.1, sb1 = f.z + 2.55;
      pushBox(pool, MAT.sign, true, u.x0, u.x1, u.y0 - t, u.y0 + t, sb0, sb1);
      pushBox(pool, MAT.sign, true, u.x0, u.x1, u.y1 - t, u.y1 + t, sb0, sb1);
      pushBox(pool, MAT.sign, true, u.x0 - t, u.x0 + t, u.y0, u.y1, sb0, sb1);
      pushBox(pool, MAT.sign, true, u.x1 - t, u.x1 + t, u.y0, u.y1, sb0, sb1);
    }
  });
  flushPool(pool);
  if (f.key === 'B1') {
    f.units.forEach(function (u) {
      pushBox(pool, MAT.line, true, u.x0, u.x1, u.y0, u.y0 + 0.12, f.z + 0.02, f.z + 0.05);
    });
    flushPool(pool);
  }
  f.cores.forEach(function (c) {
    var m = box(c.x0, c.x1, c.y0, c.y1, f.z, f.z + 4.5, std(c.c, 0.85));
    if (m) g.add(m);
  });

  // 外立面
  var fac = new THREE.Group();
  gFac[f.key] = fac;
  gRoot.add(fac);
  var glassS = f.key === '1F' || f.key === '2F' || f.key === '3F';
  fac.add(box(0, W, -0.18, 0.18, f.z, f.z + 4.5, glassS ? MAT.glass : MAT.white, true));
  fac.add(box(0, W, W - 0.18, W + 0.18, f.z, f.z + 4.5, MAT.white));
  fac.add(box(-0.18, 0.18, 0, W, f.z, f.z + 4.5, MAT.white));
  fac.add(box(W - 0.18, W + 0.18, 0, W, f.z, f.z + 4.5, glassS ? MAT.glass : MAT.white, true));

  // 标签
  f.labels.forEach(function (lb) {
    var fs = 46, pad = 24;
    var cv = document.createElement('canvas');
    var ctx = cv.getContext('2d');
    var font = 'bold ' + fs + 'px "Microsoft YaHei", sans-serif';
    ctx.font = font;
    var tw = ctx.measureText(lb.t).width;
    cv.width = Math.ceil(tw + pad * 2);
    cv.height = fs + pad + 10;
    ctx = cv.getContext('2d');
    ctx.font = font;
    ctx.fillStyle = 'rgba(28,35,44,0.78)';
    ctx.beginPath();
    var rr = 12;
    ctx.moveTo(rr, 4);
    ctx.arcTo(cv.width - 4, 4, cv.width - 4, cv.height - 4, rr);
    ctx.arcTo(cv.width - 4, cv.height - 4, 4, cv.height - 4, rr);
    ctx.arcTo(4, cv.height - 4, 4, 4, rr);
    ctx.arcTo(4, 4, cv.width - 4, 4, rr);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.textBaseline = 'middle';
    ctx.fillText(lb.t, pad, cv.height / 2 + 2);
    var tex = new THREE.CanvasTexture(cv);
    tex.minFilter = THREE.LinearFilter;
    tex.encoding = THREE.sRGBEncoding;
    var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
    var h = 4.2 * (lb.s || 1);
    sp.scale.set(h * cv.width / cv.height, h, 1);
    sp.position.set(lb.x, lb.y, lb.z);
    sp.renderOrder = 20;
    sp.userData.fl = lb.fl;
    gLabels.add(sp);
  });

  // 客流/货流
  f.pax.forEach(function (path) {
    for (var i = 0; i < path.length - 1; i++) {
      var before = gFlows.children.length;
      strip(path[i], path[i + 1], f.z + 0.16, MAT.pax, 2.0, 0.08);
      for (var k = before; k < gFlows.children.length; k++) gFlows.children[k].userData.fl = f.key;
    }
  });
  f.goods.forEach(function (path) {
    for (var i = 0; i < path.length - 1; i++) {
      var before = gFlows.children.length;
      strip(path[i], path[i + 1], f.z + 0.18, MAT.goods, 1.6, 0.08);
      for (var k = before; k < gFlows.children.length; k++) gFlows.children[k].userData.fl = f.key;
    }
  });
});

/* ---------- 中庭扶梯 + 中庭栏板 + 3F 低模内装 ---------- */
D.escalators.forEach(function (e) {
  var dy = e.ytop - e.ybot, dz = e.ztop - e.zbot;
  var len = Math.hypot(dy, dz);
  var geo = new THREE.BoxGeometry(e.x1 - e.x0, len, 0.35);
  var m = new THREE.Mesh(geo, MAT.esc);
  m.position.set((e.x0 + e.x1) / 2, (e.ybot + e.ytop) / 2, (e.zbot + e.ztop) / 2);
  m.rotation.x = Math.atan2(dz, dy);
  m.castShadow = true;
  gRoot.add(m);
});
[4.5, 9.0].forEach(function (z) {
  gRoot.add(box(84, 142.8, 41.97, 42.03, z, z + 1.1, MAT.glass, true));
  gRoot.add(box(84, 142.8, 83.97, 84.03, z, z + 1.1, MAT.glass, true));
  gRoot.add(box(83.97, 84.03, 42, 84, z, z + 1.1, MAT.glass, true));
  gRoot.add(box(142.77, 142.83, 42, 84, z, z + 1.1, MAT.glass, true));
});
D.env.forEach(function (e) {
  var m = box(e.x0, e.x1, e.y0, e.y1, e.z0, e.z1, std(e.c, 0.9));
  if (m) { m.userData.fl = e.fl; gEnv.add(m); }
});
D.corridors.forEach(function (c) {
  var m = box(c.x0, c.x1, c.y0, c.y1, c.z, c.z + 0.04, flat(c.c, 0.9), true);
  if (m) { m.userData.fl = c.fl; gCorr.add(m); }
});
D.ducts.forEach(function (d) {
  var m = box(d.x0, d.x1, d.y0, d.y1, d.z0, d.z1, std(0x8a9a9a, 0.9));
  if (m) gRoot.add(m);
});

/* ---------- 3F 屋面 + 屋顶设施 ---------- */
(function buildRoof() {
  gRoof.add(slabMesh([[84, 142.8, 42, 84]], 13.5, 0.2, MAT.roof));
  // 中庭天窗
  var sky = box(84, 142.8, 42, 84, 13.48, 13.54, MAT.glass, true);
  gRoof.add(sky);
  // 女儿墙
  gRoof.add(box(0, W, -0.18, 0.18, 13.5, 14.7, MAT.white));
  gRoof.add(box(0, W, W - 0.18, W + 0.18, 13.5, 14.7, MAT.white));
  gRoof.add(box(-0.18, 0.18, 0, W, 13.5, 14.7, MAT.white));
  gRoof.add(box(W - 0.18, W + 0.18, 0, W, 13.5, 14.7, MAT.white));
  D.roofItems.forEach(function (r) {
    var m = box(r.x0, r.x1, r.y0, r.y1, r.z0, r.z1, std(r.c, 0.9));
    if (m) gRoof.add(m);
  });
})();

/* ---------- 结构柱（默认隐藏） ---------- */
D.floors.forEach(function (f) {
  var g = new THREE.Group();
  gCols[f.key] = g;
  gRoot.add(g);
  D.columns.forEach(function (c) {
    var m = box(c.x - 0.3, c.x + 0.3, c.y - 0.3, c.y + 0.3, f.z, f.z + 4.5, MAT.column);
    if (m) g.add(m);
  });
});

/* ---------- 状态 ---------- */
function apply() {
  var sel = state.floor;
  D.floors.forEach(function (f) {
    var on = (sel === 'all' || sel === f.key);
    gFloors[f.key].visible = on;
    gFac[f.key].visible = (sel === 'all' || sel === f.key);
    gCols[f.key].visible = state.cols && (sel === 'all' || sel === f.key);
  });
  gRoof.visible = (sel === 'all' || sel === 'roof');
  gSite.visible = (sel !== 'B1' && sel !== 'roof');
  gEnv.visible = (sel !== 'roof');
  gEnv.children.forEach(function (m) {
    m.visible = (sel === 'all' || m.userData.fl === sel);
  });
  gCorr.visible = (sel !== 'all' && sel !== 'roof');
  gCorr.children.forEach(function (m) {
    m.visible = (m.userData.fl === sel);
  });
  var iso = (sel !== 'all');
  MAT.white.transparent = iso;
  MAT.white.opacity = iso ? 0.12 : 1;
  MAT.white.depthWrite = !iso;
  MAT.white.needsUpdate = true;
  MAT.glass.opacity = iso ? 0.06 : 0.26;
  MAT.glass.needsUpdate = true;
  gFlows.visible = state.flows && (sel !== 'all' && sel !== 'roof');
  gFlows.children.forEach(function (m) { m.visible = (m.userData.fl === sel); });
  gLabels.visible = state.labels;
  gLabels.children.forEach(function (s) {
    s.visible = state.labels && (sel === 'all' || s.userData.fl === sel);
  });
}

function flyFor() {
  var f = state.floor;
  if (f === 'B1') return fly([165, -80, 58], [71.4, 71.4, -2]);
  if (f === '1F') return fly([165, -80, 78], [71.4, 71.4, 2.2]);
  if (f === '2F') return fly([165, -85, 90], [71.4, 71.4, 6.6]);
  if (f === '3F') return fly([165, -90, 102], [71.4, 71.4, 11.0]);
  if (f === 'roof') return fly([185, -110, 140], [71.4, 71.4, 13.5]);
  return fly([190, -160, 100], [71.4, 71.4, 5.0]);
}
var flyAnim = null;
function fly(pos, tgt) {
  if (flyAnim) cancelAnimationFrame(flyAnim);
  var p0 = camera.position.clone(), t0 = controls.target.clone();
  var p1 = new THREE.Vector3(pos[0], pos[1], pos[2]);
  var t1 = new THREE.Vector3(tgt[0], tgt[1], tgt[2]);
  var ts = performance.now();
  (function frame() {
    var u = Math.min(1, (performance.now() - ts) / 900);
    var e = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
    camera.position.lerpVectors(p0, p1, e);
    controls.target.lerpVectors(t0, t1, e);
    camera.lookAt(controls.target);
    if (u < 1) flyAnim = requestAnimationFrame(frame); else flyAnim = null;
  })();
}

/* ---------- UI ---------- */
var floorBtns = [].slice.call(document.querySelectorAll('#panel [data-floor]'));
var chkFlows = document.getElementById('chkFlows');
var chkLabels = document.getElementById('chkLabels');
var chkCols = document.getElementById('chkCols');
function syncUI() {
  floorBtns.forEach(function (b) {
    b.classList.toggle('on', b.getAttribute('data-floor') === state.floor);
  });
}
floorBtns.forEach(function (b) {
  b.onclick = function () {
    var f = b.getAttribute('data-floor');
    state.floor = (f === 'all') ? 'all' : (state.floor === f ? 'all' : f);
    syncUI(); apply(); flyFor();
  };
});
chkFlows.onchange = function () { state.flows = chkFlows.checked; apply(); };
chkLabels.onchange = function () { state.labels = chkLabels.checked; apply(); };
chkCols.onchange = function () { state.cols = chkCols.checked; apply(); };
document.getElementById('btnReset').onclick = function () {
  state.floor = 'all'; state.flows = true; state.labels = true; state.cols = false;
  chkFlows.checked = true; chkLabels.checked = true; chkCols.checked = false;
  syncUI(); apply(); fly([190, -160, 100], [71.4, 71.4, 5.0]);
};

addEventListener('resize', function () {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
(function loop() {
  requestAnimationFrame(loop);
  controls.update();
  renderer.render(scene, camera);
})();
var _q = new URLSearchParams(location.search);
var _f = _q.get('floor');
if (_f && ['B1', '1F', '2F', '3F', 'roof', 'all'].indexOf(_f) >= 0) {
  state.floor = _f;
  if (_f !== 'all') flyFor();
}
syncUI(); apply();
window.__S = { scene: scene, camera: camera, controls: controls, renderer: renderer, state: state };
})();
