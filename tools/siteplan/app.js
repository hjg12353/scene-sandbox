
(function () {
'use strict';
var S = window.__SITE__;
var state = { bid: 'all', floor: 'all', labels: true, cols: false, site: true };

var scene = new THREE.Scene();
var BG = new THREE.Color(0xe9f1f8).convertSRGBToLinear();
scene.background = BG;
scene.fog = new THREE.Fog(BG, 1800, 4200);

var camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 1.5, 4200);
camera.up.set(0, 0, 1);
camera.position.set(640, -300, 560);

var SHADOW = (new URLSearchParams(location.search).get('shadow') === '1');
var renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = SHADOW;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
document.getElementById('view').appendChild(renderer.domElement);

var controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(330, 260, 6);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minPolarAngle = 0.03;
controls.minDistance = 5;
controls.maxDistance = 2600;
controls.update();

scene.add(new THREE.HemisphereLight(0xdcecff, 0xb9c2ae, 0.32));
scene.add(new THREE.AmbientLight(0xffffff, 0.10));
var sun = new THREE.DirectionalLight(0xfff1dd, 0.95);
sun.position.set(-300, -120, 420);
sun.castShadow = SHADOW;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -520; sun.shadow.camera.right = 520;
sun.shadow.camera.top = 520; sun.shadow.camera.bottom = -520;
sun.shadow.camera.near = 40; sun.shadow.camera.far = 1500;
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.35;
sun.target.position.set(370, 260, 0);
scene.add(sun); scene.add(sun.target);

var _MATC = {}, _FLATC = {};
function std(c, r) {
  var k = 's' + c + '_' + (r === undefined ? 0.9 : r);
  if (_MATC[k]) return _MATC[k];
  var m = new THREE.MeshStandardMaterial({ color: c, roughness: r === undefined ? 0.9 : r, metalness: 0.02 });
  m.color.convertSRGBToLinear();
  _MATC[k] = m;
  return m;
}
function flat(c, op) {
  var k = 'f' + c + '_' + op;
  if (_FLATC[k]) return _FLATC[k];
  var m = new THREE.MeshBasicMaterial({ color: c, transparent: op < 1, opacity: op,
    side: THREE.DoubleSide, depthWrite: false });
  m.color.convertSRGBToLinear();
  _FLATC[k] = m;
  return m;
}
var MAT = {
  slab: std(0xc7c9cb, 0.95), roof: std(0xb9c4b0, 0.95), white: std(0xf7f3ea, 0.9),
  column: std(0xa8acb1, 0.85), core: std(0x4b5a63, 0.85), shop: std(0xf1ece2, 0.9),
  sign: std(0x6b5a48, 0.9), line: new THREE.MeshBasicMaterial({ color: 0xf2f2ee }),
  glass: new THREE.MeshPhysicalMaterial({ color: 0x9cc9ea, transparent: true, opacity: 0.9,
    roughness: 0.15, metalness: 0.05, side: THREE.DoubleSide, depthWrite: false }),
  esc: new THREE.MeshPhysicalMaterial({ color: 0x8fd0ef, transparent: true, opacity: 0.6,
    roughness: 0.25, metalness: 0.05, side: THREE.DoubleSide }),
  pax: new THREE.MeshBasicMaterial({ color: 0x1e88e5, transparent: true, opacity: 0.55,
    side: THREE.DoubleSide, depthWrite: false }),
  goods: new THREE.MeshBasicMaterial({ color: 0xf57c00, transparent: true, opacity: 0.6,
    side: THREE.DoubleSide, depthWrite: false })
};
Object.keys(MAT).forEach(function (k) { if (MAT[k].color) MAT[k].color.convertSRGBToLinear(); });

var gSite = new THREE.Group();
scene.add(gSite);
var gBuild = new THREE.Group();
scene.add(gBuild);

function box(x0, x1, y0, y1, z0, z1, mat, noShadow) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return null;
  var m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  if (!noShadow) { m.castShadow = true; m.receiveShadow = true; }
  return m;
}
function InstPool() { this.p = {}; }
InstPool.prototype.push = function (mat, x0, x1, y0, y1, z0, z1, noShadow) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return;
  var k = mat.uuid + (noShadow ? 'n' : 's');
  var a = this.p[k] || (this.p[k] = { mat: mat, ns: !!noShadow, m: [] });
  a.m.push([x0, x1, y0, y1, z0, z1]);
};
InstPool.prototype.pushCyl = function (mat, x, y, r, z0, z1, seg, noShadow) {
  if (r <= 0 || z1 - z0 < 1e-4) return;
  var k = mat.uuid + '_c' + seg + (noShadow ? 'n' : 's');
  var a = this.p[k] || (this.p[k] = { mat: mat, ns: !!noShadow, cyl: seg, m: [] });
  a.m.push([x, y, r, z0, z1]);
};
InstPool.prototype.flush = function (target) {
  var self = this;
  Object.keys(this.p).forEach(function (k) {
    var a = self.p[k], n = a.m.length;
    if (n < 8) {
      for (var i = 0; i < n; i++) {
        var r = a.m[i];
        if (a.cyl) {
          var cy = new THREE.Mesh(new THREE.CylinderGeometry(r[2], r[2], r[4] - r[3], a.cyl), a.mat);
          cy.rotation.x = Math.PI / 2;
          cy.position.set(r[0], r[1], (r[3] + r[4]) / 2);
          if (!a.ns) { cy.castShadow = true; cy.receiveShadow = true; }
          target.add(cy);
        } else {
          var b = box(r[0], r[1], r[2], r[3], r[4], r[5], a.mat, a.ns);
          if (b) target.add(b);
        }
      }
      return;
    }
    var im, mtx = new THREE.Matrix4();
    if (a.cyl) {
      im = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, a.cyl), a.mat, n);
      var quat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);
      var pos = new THREE.Vector3(), scl = new THREE.Vector3();
      for (var m1 = 0; m1 < n; m1++) {
        var c1 = a.m[m1];
        pos.set(c1[0], c1[1], (c1[3] + c1[4]) / 2);
        scl.set(c1[2], c1[2], c1[4] - c1[3]);
        mtx.compose(pos, quat, scl);
        im.setMatrixAt(m1, mtx);
      }
    } else {
      im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), a.mat, n);
      for (var j = 0; j < n; j++) {
        var q = a.m[j];
        mtx.makeScale(q[1] - q[0], q[3] - q[2], q[5] - q[4]);
        mtx.setPosition((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (q[4] + q[5]) / 2);
        im.setMatrixAt(j, mtx);
      }
    }
    im.instanceMatrix.needsUpdate = true;
    im.castShadow = !a.ns;
    im.receiveShadow = !a.ns;
    im.frustumCulled = false;
    target.add(im);
  });
};
function slabMesh(W, D, holes, z, t, mat) {
  var shape = new THREE.Shape();
  shape.moveTo(0, 0); shape.lineTo(W, 0); shape.lineTo(W, D); shape.lineTo(0, D); shape.closePath();
  (holes || []).forEach(function (h) {
    var p = new THREE.Path();
    p.moveTo(h[0], h[2]); p.lineTo(h[1], h[2]); p.lineTo(h[1], h[3]); p.lineTo(h[0], h[3]); p.closePath();
    shape.holes.push(p);
  });
  var g = new THREE.ExtrudeGeometry(shape, { depth: t, bevelEnabled: false });
  var m = new THREE.Mesh(g, mat);
  m.position.z = z - t;
  m.castShadow = m.receiveShadow = true;
  return m;
}
function polyMesh(p) {
  var o = p.outer || [];
  if (o.length < 3) return null;
  var shape = new THREE.Shape();
  shape.moveTo(o[0][0], o[0][1]);
  for (var i = 1; i < o.length; i++) shape.lineTo(o[i][0], o[i][1]);
  shape.closePath();
  (p.holes || []).forEach(function (h) {
    if (!h || h.length < 3) return;
    var path = new THREE.Path();
    path.moveTo(h[0][0], h[0][1]);
    for (var j = 1; j < h.length; j++) path.lineTo(h[j][0], h[j][1]);
    path.closePath();
    shape.holes.push(path);
  });
  var geo;
  if (p.th) geo = new THREE.ExtrudeGeometry(shape, { depth: p.th, bevelEnabled: false });
  else geo = new THREE.ShapeGeometry(shape);
  var mat = new THREE.MeshStandardMaterial({
    color: p.c, roughness: 0.94, metalness: 0.01, side: THREE.DoubleSide,
    transparent: p.op !== undefined, opacity: p.op !== undefined ? p.op : 1
  });
  mat.color.convertSRGBToLinear();
  var m = new THREE.Mesh(geo, mat);
  m.position.z = p.z || 0;
  m.castShadow = !!p.th;
  m.receiveShadow = !!p.th;
  return m;
}
function strip(p0, p1, z, mat, width, h) {
  var dx = p1[0] - p0[0], dy = p1[1] - p0[1];
  var len = Math.hypot(dx, dy);
  if (len < 0.2) return null;
  var m = new THREE.Mesh(new THREE.BoxGeometry(len, width, h), mat);
  m.position.set((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z);
  m.rotation.z = Math.atan2(dy, dx);
  return m;
}
function labelSprite(text, x, y, z, scale) {
  var fs = 46, pad = 24;
  var cv = document.createElement('canvas');
  var ctx = cv.getContext('2d');
  var font = 'bold ' + fs + 'px "Microsoft YaHei", sans-serif';
  ctx.font = font;
  var tw = ctx.measureText(text).width;
  cv.width = Math.ceil(tw + pad * 2);
  cv.height = fs + pad + 10;
  ctx = cv.getContext('2d');
  ctx.font = font;
  ctx.fillStyle = 'rgba(28,35,44,0.80)';
  var rr = 12;
  ctx.beginPath();
  ctx.moveTo(rr, 4);
  ctx.arcTo(cv.width - 4, 4, cv.width - 4, cv.height - 4, rr);
  ctx.arcTo(cv.width - 4, cv.height - 4, 4, cv.height - 4, rr);
  ctx.arcTo(4, cv.height - 4, 4, 4, rr);
  ctx.arcTo(4, 4, cv.width - 4, 4, rr);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#fff';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, pad, cv.height / 2 + 2);
  var tex = new THREE.CanvasTexture(cv);
  tex.minFilter = THREE.LinearFilter;
  tex.encoding = THREE.sRGBEncoding;
  var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  var h = 4.2 * (scale || 1);
  sp.scale.set(h * cv.width / cv.height, h, 1);
  sp.position.set(x, y, z);
  sp.renderOrder = 20;
  return sp;
}

/* ---------- 场地 ---------- */
(function site() {
  var g = new THREE.Mesh(new THREE.PlaneGeometry(S.site.W + 120, S.site.H + 120), std(0xb8c8a0, 1.0));
  g.position.set(S.site.W / 2, S.site.H / 2, -0.12);
  g.receiveShadow = true;
  gSite.add(g);
  gSite.add(box(0, S.site.W, 0, S.site.H, -0.2, -0.02, std(0xe6dfcf, 1.0), true));
  // 东西向主路 + 南北向主路
  gSite.add(box(0, S.site.W, 10, 28, -0.18, -0.005, std(0xa39c8e, 1.0), true));
  gSite.add(box(236, 258, 0, 240, -0.18, -0.005, std(0xa39c8e, 1.0), true));
  // 商业综合体前广场 + 体育中心前广场
  gSite.add(box(40, 182.8, 28, 80, -0.16, 0.005, std(0xefe8d8, 1.0), true));
  gSite.add(box(196, 232, 40, 150, -0.14, 0.01, std(0xdcd6c2, 1.0), true));
  // 两栋之间的步行连廊
  gSite.add(box(40, 540, 36, 42, -0.12, 0.012, std(0xd9d1bd, 1.0), true));
  // 道路中线
  gSite.add(box(0, S.site.W, 18.85, 19.15, -0.01, 0.01, std(0xf4f0e6, 1.0), true));
  gSite.add(box(246.85, 247.15, 0, 240, -0.01, 0.01, std(0xf4f0e6, 1.0), true));
  // 行道树
  for (var i = 0; i < 9; i++) {
    tree(60 + i * 64, 4);
    tree(60 + i * 64, 34);
  }
  for (var j = 0; j < 6; j++) {
    tree(240, 12 + j * 62);
  }
  gSite.add(labelSprite('商业综合体', 111, 151, 22, 1.05));
  gSite.add(labelSprite('体育中心', 420, 160, 30, 1.05));
  gSite.add(labelSprite('公园', 210, 375, 22, 1.0));
  gSite.add(labelSprite('活力广场', 560, 375, 22, 1.0));
  gSite.add(labelSprite('主入口广场', 111, 50, 6, 0.7));
  gSite.add(labelSprite('中央广场', 214, 95, 6, 0.7));
  gSite.add(labelSprite('主路', 470, 19, 4, 0.55));

  function tree(x, y) {
    var t = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 3.0, 8), std(0x8a6a4a, 0.95));
    t.rotation.x = Math.PI / 2;
    t.position.set(x, y, 1.5);
    gSite.add(t);
    var c = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 2.6, 4.2, 10), std(0x6f9a5a, 0.95));
    c.rotation.x = Math.PI / 2;
    c.position.set(x, y, 4.6);
    c.castShadow = true;
    gSite.add(c);
  }
})();

/* ---------- 单栋建筑 ---------- */
function buildBuilding(b) {
  if (!b.W) b.W = 142.8;
  if (!b.D) b.D = b.W;
  if (!b.x) b.x = 0;
  if (!b.y) b.y = 0;
  var G = new THREE.Group();
  G.position.set(b.x, b.y, 0);
  gBuild.add(G);
  var gFloors = {}, gFac = {}, gCols = {};
  var gEnv = new THREE.Group(), gCorr = new THREE.Group(), gDuct = new THREE.Group(),
      gEsc = new THREE.Group(), gFlows = new THREE.Group(), gLabels = new THREE.Group(),
      gRoof = new THREE.Group(), gPrim = new THREE.Group(), gRoofItems = new THREE.Group();
  G.add(gEnv, gCorr, gDuct, gEsc, gFlows, gLabels, gRoof, gPrim, gRoofItems);

  (b.floors || []).forEach(function (f) {
    var g = new THREE.Group();
    gFloors[f.key] = g;
    G.add(g);
    if (f.autoSlab === false) {
      (f.slabRects || []).forEach(function (r) {
        var m = box(r[0], r[1], r[2], r[3], f.z - 0.22, f.z, MAT.slab);
        if (m) g.add(m);
      });
    } else {
      g.add(slabMesh(b.W, b.D, f.holes || [], f.z, 0.2, MAT.slab));
    }
    (f.zones || []).forEach(function (z) {
      var name, r, c;
      if (Array.isArray(z)) { name = z[0]; r = z[1]; c = z[2]; } else { name = z.name; r = [z.x0, z.x1, z.y0, z.y1]; c = z.c; }
      if (r[1] - r[0] < 0.2 || r[3] - r[2] < 0.2) return;
      if ((f.key === '2F' || f.key === '3F') && String(name).indexOf('中庭') >= 0) return;
      var m = box(r[0], r[1], r[2], r[3], f.z + 0.01, f.z + 0.07, flat(c, 0.92), true);
      if (m) g.add(m);
    });
    var pool = new InstPool();
    (f.units || []).forEach(function (u) {
      if (u.x1 - u.x0 < 0.2 || u.y1 - u.y0 < 0.2) return;
      pool.push(flat(u.c || '#d8b06a', 0.95), u.x0, u.x1, u.y0, u.y1, f.z + 0.08, f.z + 0.12, true);
      if (f.key !== 'B1') {
        var t = 0.09, sz0 = f.z + 0.12, sz1 = f.z + 2.1, sb0 = f.z + 2.1, sb1 = f.z + 2.55;
        pool.push(MAT.shop, u.x0, u.x1, u.y0 - t, u.y0 + t, sz0, sz1, true);
        pool.push(MAT.shop, u.x0, u.x1, u.y1 - t, u.y1 + t, sz0, sz1, true);
        pool.push(MAT.shop, u.x0 - t, u.x0 + t, u.y0, u.y1, sz0, sz1, true);
        pool.push(MAT.shop, u.x1 - t, u.x1 + t, u.y0, u.y1, sz0, sz1, true);
        pool.push(MAT.sign, u.x0, u.x1, u.y0 - t, u.y0 + t, sb0, sb1, true);
        pool.push(MAT.sign, u.x0, u.x1, u.y1 - t, u.y1 + t, sb0, sb1, true);
        pool.push(MAT.sign, u.x0 - t, u.x0 + t, u.y0, u.y1, sb0, sb1, true);
        pool.push(MAT.sign, u.x1 - t, u.x1 + t, u.y0, u.y1, sb0, sb1, true);
      } else {
        pool.push(MAT.line, u.x0, u.x1, u.y0, u.y0 + 0.12, f.z + 0.02, f.z + 0.05, true);
      }
    });
    pool.flush(g);
    (f.cores || []).forEach(function (c) {
      var name, r, col;
      if (Array.isArray(c)) { name = c[0]; r = c[1]; col = c[2]; } else { name = c.name; r = [c.x0, c.x1, c.y0, c.y1]; col = c.c; }
      var m = box(r[0], r[1], r[2], r[3], f.z, f.z + 4.5, std(col, 0.85));
      if (m) g.add(m);
    });
    var fac = new THREE.Group();
    gFac[f.key] = fac;
    G.add(fac);
    if (f.facades) {
      f.facades.forEach(function (fc) {
        fac.add(box(fc.x0, fc.x1, fc.y0, fc.y1, fc.z0, fc.z1,
          fc.glass ? MAT.glass : std(fc.c || 0xf7f3ea, 0.9), !!fc.glass));
      });
    } else {
      var glassS = (f.key === '1F' || f.key === '2F' || f.key === '3F');
      fac.add(box(0, b.W, -0.18, 0.18, f.z, f.z + 4.5, glassS ? MAT.glass : MAT.white, true));
      fac.add(box(0, b.W, b.D - 0.18, b.D + 0.18, f.z, f.z + 4.5, MAT.white));
      fac.add(box(-0.18, 0.18, 0, b.D, f.z, f.z + 4.5, MAT.white));
      fac.add(box(b.W - 0.18, b.W + 0.18, 0, b.D, f.z, f.z + 4.5, glassS ? MAT.glass : MAT.white, true));
    }
    (f.labels || []).forEach(function (lb) {
      var sp = labelSprite(lb.t, lb.x, lb.y, lb.z, lb.s);
      sp.userData.fl = lb.fl;
      gLabels.add(sp);
    });
    (f.pax || []).forEach(function (path) {
      for (var i = 0; i < path.length - 1; i++) {
        var m = strip(path[i], path[i + 1], f.z + 0.16, MAT.pax, 2.0, 0.08);
        if (m) { m.userData.fl = f.key; gFlows.add(m); }
      }
    });
    (f.goods || []).forEach(function (path) {
      for (var i = 0; i < path.length - 1; i++) {
        var m = strip(path[i], path[i + 1], f.z + 0.18, MAT.goods, 1.6, 0.08);
        if (m) { m.userData.fl = f.key; gFlows.add(m); }
      }
    });
  });

  var envPool = new InstPool();
  (b.env || []).forEach(function (e) {
    envPool.push(std(e.c, 0.9), e.x0, e.x1, e.y0, e.y1, e.z0, e.z1);
  });
  envPool.flush(gEnv);
  (b.corridors || []).forEach(function (c) {
    var m = box(c.x0, c.x1, c.y0, c.y1, c.z, c.z + 0.04, flat(c.c, 0.9), true);
    if (m) { m.userData.fl = c.fl; gCorr.add(m); }
  });
  (b.ducts || []).forEach(function (d) {
    var m = box(d.x0, d.x1, d.y0, d.y1, d.z0, d.z1, std(0x8a9a9a, 0.9));
    if (m) gDuct.add(m);
  });
  (b.escalators || []).forEach(function (e) {
    var dy = e.ytop - e.ybot, dz = e.ztop - e.zbot, len = Math.hypot(dy, dz);
    var m = new THREE.Mesh(new THREE.BoxGeometry(e.x1 - e.x0, len, 0.35), MAT.esc);
    m.position.set((e.x0 + e.x1) / 2, (e.ybot + e.ytop) / 2, (e.zbot + e.ztop) / 2);
    m.rotation.x = Math.atan2(dz, dy);
    gEsc.add(m);
  });
  if ((b.columns || []).length) {
    (b.floors || []).forEach(function (f) {
      if (!gCols[f.key]) { gCols[f.key] = new THREE.Group(); G.add(gCols[f.key]); }
      var cp = new InstPool();
      b.columns.forEach(function (c) {
        cp.push(MAT.column, c.x - 0.3, c.x + 0.3, c.y - 0.3, c.y + 0.3, f.z, f.z + 4.5);
      });
      cp.flush(gCols[f.key]);
    });
  }
  var primPool = new InstPool();
  (b.primitives || []).forEach(function (p) {
    var m = null;
    if (p.t === 'box') {
      var noSh = (p.layer === 'mark' || p.layer === 'field' || p.layer === 'track' ||
                  p.layer === 'court' || p.layer === 'tree') || p.op !== undefined;
      primPool.push(p.op !== undefined ? flat(p.c, p.op) : std(p.c, 0.9),
        p.x0, p.x1, p.y0, p.y1, p.z0, p.z1, noSh);
      return;
    } else if (p.t === 'cyl') {
      primPool.pushCyl(std(p.c, 0.85), p.x, p.y, p.r, p.z0, p.z1, p.seg || 20, false);
      return;
    } else if (p.t === 'ring') {
      m = new THREE.Mesh(new THREE.RingGeometry(p.r0, p.r1, 64),
        new THREE.MeshStandardMaterial({ color: p.c, roughness: 0.9, side: THREE.DoubleSide,
          transparent: p.op !== undefined, opacity: p.op !== undefined ? p.op : 1 }));
      m.scale.set(p.sx || 1, p.sy || 1, 1);
      m.position.set(p.x, p.y, p.z0);
    } else if (p.t === 'poly') {
      m = polyMesh(p);
    }
    if (m) {
      m.userData.fl = p.fl;
      if (p.layer === 'mark' || p.layer === 'field' || p.layer === 'track' || p.layer === 'court') {
        m.castShadow = false;
        m.receiveShadow = false;
      } else {
        if (!m.receiveShadow) m.castShadow = true;
        m.receiveShadow = true;
      }
      gPrim.add(m);
    }
  });
  primPool.flush(gPrim);
  if (b.roofZ) {
    gRoof.add(slabMesh(b.W, b.D, b.roofHole || [], b.roofZ, 0.2, MAT.roof));
    gRoof.add(box(0, b.W, -0.18, 0.18, b.roofZ, b.roofZ + 1.0, MAT.white));
    gRoof.add(box(0, b.W, b.D - 0.18, b.D + 0.18, b.roofZ, b.roofZ + 1.0, MAT.white));
    gRoof.add(box(-0.18, 0.18, 0, b.D, b.roofZ, b.roofZ + 1.0, MAT.white));
    gRoof.add(box(b.W - 0.18, b.W + 0.18, 0, b.D, b.roofZ, b.roofZ + 1.0, MAT.white));
  }
  (b.roofItems || []).forEach(function (r) {
    var m = box(r.x0, r.x1, r.y0, r.y1, r.z0, r.z1, std(r.c, 0.9));
    if (m) gRoofItems.add(m);
  });
  b.g = { G: G, gFloors: gFloors, gFac: gFac, gCols: gCols, gEnv: gEnv, gCorr: gCorr,
    gDuct: gDuct, gEsc: gEsc, gFlows: gFlows, gLabels: gLabels, gRoof: gRoof,
    gPrim: gPrim, gRoofItems: gRoofItems };
  b.floors = b.floors || [];
  b.roofZ = b.roofZ || 0;
}

S.buildings.forEach(buildBuilding);

/* ---------- 状态 ---------- */
function apply() {
  S.buildings.forEach(function (b) {
    var onB = (state.bid === 'all' || state.bid === b.id);
    b.g.G.visible = onB;
    var oneFloor = (state.bid !== 'all' && state.floor !== 'all');
    b.floors.forEach(function (f) {
      var on = onB && (state.bid === 'all' || state.floor === 'all' || state.floor === f.key);
      b.g.gFloors[f.key].visible = on;
      b.g.gFac[f.key].visible = on;
      if (b.g.gCols[f.key]) b.g.gCols[f.key].visible = state.cols && on;
    });
    b.g.gRoof.visible = onB && (state.bid === 'all' || state.floor === 'all' || state.floor === 'roof');
    b.g.gRoofItems.visible = b.g.gRoof.visible;
    b.g.gEnv.visible = onB && (state.bid === 'all' || state.floor === 'all' || state.floor !== 'roof');
    b.g.gCorr.visible = b.g.gEnv.visible;
    b.g.gDuct.visible = onB;
    b.g.gEsc.visible = onB;
    b.g.gPrim.visible = onB;
    b.g.gPrim.children.forEach(function (m) {
      m.visible = onB && (state.floor === 'all' || m.userData.fl === undefined ||
        m.userData.fl === state.floor);
    });
    b.g.gLabels.visible = onB && state.labels;
    b.g.gLabels.children.forEach(function (s) {
      s.visible = state.labels && (state.bid === 'all' || state.floor === 'all' || s.userData.fl === state.floor);
    });
    b.g.gFlows.visible = onB && (state.bid !== 'all' && state.floor !== 'all' && state.floor !== 'roof');
    b.g.gFlows.children.forEach(function (m) { m.visible = (m.userData.fl === state.floor); });
  });
  gSite.visible = state.site;
  var iso = (state.bid !== 'all' && state.floor !== 'all');
  MAT.white.transparent = iso;
  MAT.white.opacity = iso ? 0.12 : 1;
  MAT.white.depthWrite = !iso;
  MAT.white.needsUpdate = true;
  MAT.glass.opacity = iso ? 0.06 : 0.60;
  MAT.glass.needsUpdate = true;
}

var CAMS = {
  all: [[640, -300, 560], [330, 260, 5]],
  mall_20000: [[210, -25, 170], [111, 151, 6]],
  sports_center: [[590, -220, 235], [420, 160, 10]],
  park_plaza: [[640, -120, 320], [370, 370, 4]]
};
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
var elB = document.getElementById('bldgs');
var elF = document.getElementById('floors');
var chkLabels = document.getElementById('chkLabels');
var chkCols = document.getElementById('chkCols');
var chkSite = document.getElementById('chkSite');
var chkShadow = document.getElementById('chkShadow');
var inp = document.getElementById('inp');

function buildUI() {
  elB.innerHTML = '';
  var all = document.createElement('button');
  all.textContent = '全部';
  all.className = state.bid === 'all' ? 'on' : '';
  all.onclick = function () { state.bid = 'all'; state.floor = 'all'; buildUI(); apply(); fly(CAMS.all[0], CAMS.all[1]); };
  elB.appendChild(all);
  S.buildings.forEach(function (b) {
    var btn = document.createElement('button');
    btn.textContent = b.name;
    btn.className = state.bid === b.id ? 'on' : '';
    btn.onclick = function () {
      state.bid = b.id; state.floor = 'all'; buildUI(); apply();
      var c = CAMS[b.id] || [[b.x + b.W + 120, b.y - 120, 130], [b.x + b.W / 2, b.y + b.D / 2, 6]];
      fly(c[0], c[1]);
    };
    elB.appendChild(btn);
  });
  elF.innerHTML = '';
  var b = S.buildings.filter(function (x) { return x.id === state.bid; })[0];
  if (state.bid === 'all') {
    var btn = document.createElement('button');
    btn.textContent = '总图'; btn.className = 'on';
    elF.appendChild(btn);
  } else if (b) {
    var ab = document.createElement('button');
    ab.textContent = '全部'; ab.className = state.floor === 'all' ? 'on' : '';
    ab.onclick = function () { state.floor = 'all'; buildUI(); apply(); };
    elF.appendChild(ab);
    b.floors.forEach(function (f) {
      var fb = document.createElement('button');
      fb.textContent = f.key;
      fb.className = state.floor === f.key ? 'on' : '';
      fb.onclick = function () { state.floor = f.key; buildUI(); apply(); };
      elF.appendChild(fb);
    });
    if (b.roofZ || (b.primitives || []).some(function (p) { return p.fl === 'roof'; })) {
      var rb = document.createElement('button');
      rb.textContent = '屋面';
      rb.className = state.floor === 'roof' ? 'on' : '';
      rb.onclick = function () { state.floor = 'roof'; buildUI(); apply(); };
      elF.appendChild(rb);
    }
  }
}

chkLabels.onchange = function () { state.labels = chkLabels.checked; apply(); };
chkCols.onchange = function () { state.cols = chkCols.checked; apply(); };
chkSite.onchange = function () { state.site = chkSite.checked; apply(); };
chkShadow.onchange = function () {
  var on = chkShadow.checked;
  renderer.shadowMap.enabled = on;
  sun.castShadow = on;
  scene.traverse(function (o) { if (o.material) o.material.needsUpdate = true; });
};
document.getElementById('btnReset').onclick = function () {
  state.bid = 'all'; state.floor = 'all'; state.labels = true; state.cols = false; state.site = true;
  chkLabels.checked = true; chkCols.checked = false; chkSite.checked = true;
  chkShadow.checked = false;
  renderer.shadowMap.enabled = false; sun.castShadow = false;
  scene.traverse(function (o) { if (o.material) o.material.needsUpdate = true; });
  buildUI(); apply(); fly(CAMS.all[0], CAMS.all[1]);
};

inp.onchange = function () {
  var f = inp.files && inp.files[0];
  if (!f) return;
  var r = new FileReader();
  r.onload = function () {
    try {
      var b = JSON.parse(r.result);
      if (!b.id || !b.name || !b.floors) throw new Error('缺少 id/name/floors');
      if (S.buildings.some(function (x) { return x.id === b.id; })) b.id = b.id + '_' + Date.now();
      if (b.x === undefined) b.x = 200 + (S.buildings.length - 2) * 40;
      if (b.y === undefined) b.y = 60;
      S.buildings.push(b);
      buildBuilding(b);
      state.bid = b.id; state.floor = 'all';
      buildUI(); apply();
      var c = CAMS[b.id] || [[b.x + b.W + 120, b.y - 120, 130], [b.x + b.W / 2, b.y + b.D / 2, 6]];
      fly(c[0], c[1]);
    } catch (e) {
      alert('导入失败：' + e.message + '\n请检查 JSON 是否含 id/name/floors。');
    }
    inp.value = '';
  };
  r.readAsText(f);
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
var _qb = _q.get('bid');
if (_qb && (_qb === 'all' || S.buildings.some(function (b) { return b.id === _qb; }))) state.bid = _qb;
var _qf = _q.get('floor');
if (_qf) state.floor = _qf;
buildUI(); apply();
if (CAMS[state.bid]) fly(CAMS[state.bid][0], CAMS[state.bid][1]);
window.__S = { scene: scene, camera: camera, controls: controls, renderer: renderer, state: state, S: S };
})();
