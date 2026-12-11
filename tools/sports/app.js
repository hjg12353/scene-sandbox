
(function () {
'use strict';
var D = window.__SC__;
var W = D.W, DD = D.D;
var state = { floor: 'all', labels: true, layers: {} };

var TOGGLES = [
  ['roof', '屋面', ['roof']],
  ['wall', '外墙/玻璃', ['facade']],
  ['field', '场地/跑道', ['field', 'track']],
  ['mark', '标线/田赛', ['mark']],
  ['court', '球馆场地', ['court']],
  ['seat', '看台座椅', ['seat']],
  ['equip', '内装家具', ['equip']],
  ['structure', '钢结构', ['structure']],
  ['light', '灯柱', ['light']],
  ['site', '场地台阶', ['site']]
];
var LAYER_ON = {};
TOGGLES.forEach(function (t) { state.layers[t[0]] = true; });
function layerOn(L) {
  for (var i = 0; i < TOGGLES.length; i++) {
    if (TOGGLES[i][2].indexOf(L) >= 0) return state.layers[TOGGLES[i][0]];
  }
  return true;
}

var scene = new THREE.Scene();
var BG = new THREE.Color(0xe9f1f8).convertSRGBToLinear();
scene.background = BG;
scene.fog = new THREE.Fog(BG, 900, 2600);

var camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 1.2, 4200);
camera.up.set(0, 0, 1);
camera.position.set(330, -270, 230);

var renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.getElementById('view').appendChild(renderer.domElement);

var controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(120, 80, 8);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minPolarAngle = 0.03;
controls.minDistance = 4;
controls.maxDistance = 2000;
controls.update();

scene.add(new THREE.HemisphereLight(0xdcecff, 0xb9c2ae, 0.34));
scene.add(new THREE.AmbientLight(0xffffff, 0.11));
var sun = new THREE.DirectionalLight(0xfff1dd, 0.95);
sun.position.set(-260, -120, 420);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -300; sun.shadow.camera.right = 300;
sun.shadow.camera.top = 300; sun.shadow.camera.bottom = -300;
sun.shadow.camera.near = 40; sun.shadow.camera.far = 1400;
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.35;
sun.target.position.set(120, 80, 0);
scene.add(sun); scene.add(sun.target);
var fill = new THREE.DirectionalLight(0xdbe7ff, 0.10);
fill.position.set(300, 220, 220);
scene.add(fill);

var MATS = {};
function std(c, r) {
  var k = 's' + c + '_' + (r === undefined ? 0.9 : r);
  if (!MATS[k]) {
    var m = new THREE.MeshStandardMaterial({ color: c, roughness: r === undefined ? 0.9 : r, metalness: 0.02 });
    m.color.convertSRGBToLinear();
    MATS[k] = m;
  }
  return MATS[k];
}
var MAT = {
  slab: std(0xc7c9cb, 0.95),
  white: std(0xf7f3ea, 0.9),
  glass: new THREE.MeshPhysicalMaterial({ color: 0x9cc9ea, transparent: true, opacity: 0.26,
    roughness: 0.15, metalness: 0.05, side: THREE.DoubleSide, depthWrite: false }),
  glass2: new THREE.MeshPhysicalMaterial({ color: 0x8ec7e8, transparent: true, opacity: 0.34,
    roughness: 0.12, metalness: 0.05, side: THREE.DoubleSide, depthWrite: false })
};
MAT.glass.color.convertSRGBToLinear();
MAT.glass2.color.convertSRGBToLinear();

var gRoot = new THREE.Group();
scene.add(gRoot);
var gFloors = {}, gFac = {}, gLayers = {}, gLabels = new THREE.Group();
TOGGLES.forEach(function (t) { t[2].forEach(function (L) { gLayers[L] = new THREE.Group(); gRoot.add(gLayers[L]); }); });
gRoot.add(gLabels);

function box(x0, x1, y0, y1, z0, z1, mat, noShadow) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return null;
  var m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  if (!noShadow) { m.castShadow = true; m.receiveShadow = true; }
  return m;
}
function slab(W2, D2, z, t, mat) {
  var shape = new THREE.Shape();
  shape.moveTo(0, 0); shape.lineTo(W2, 0); shape.lineTo(W2, D2); shape.lineTo(0, D2); shape.closePath();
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
function matFor(p) {
  if (p.op !== undefined) return flatMat(p.c, p.op);
  return std(p.c, 0.9);
}
var FLATS = {};
function flatMat(c, op) {
  var k = c + '_' + op;
  if (!FLATS[k]) {
    var m = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: op,
      side: THREE.DoubleSide, depthWrite: false });
    m.color.convertSRGBToLinear();
    FLATS[k] = m;
  }
  return FLATS[k];
}

/* ---------- 场地地面 ---------- */
var ground = new THREE.Mesh(new THREE.PlaneGeometry(340, 240), std(0xc7d3ab, 1.0));
ground.position.set(120, 80, -0.42);
ground.receiveShadow = true;
gRoot.add(ground);
gRoot.add(box(-30, 270, -30, 190, -0.4, -0.28, std(0xd8d0bf, 1.0), true));

/* ---------- 楼板 ---------- */
D.floors.forEach(function (f) {
  var g = new THREE.Group();
  gFloors[f.key] = g;
  gRoot.add(g);
  if (f.autoSlab === false) {
    (f.slabRects || []).forEach(function (r) {
      var m = box(r[0], r[1], r[2], r[3], f.z - 0.22, f.z, MAT.slab);
      if (m) g.add(m);
    });
  } else {
    g.add(slab(W, DD, f.z, 0.22, MAT.slab));
  }
  (f.zones || []).forEach(function (z) {
    var name, r, c;
    if (Array.isArray(z)) { name = z[0]; r = z[1]; c = z[2]; }
    else { name = z.name; r = [z.x0, z.x1, z.y0, z.y1]; c = z.c; }
    if (r[1] - r[0] < 0.2 || r[3] - r[2] < 0.2) return;
    var m = box(r[0], r[1], r[2], r[3], f.z + 0.01, f.z + 0.07, flatMat(c, 0.92), true);
    if (m) g.add(m);
  });
  (f.labels || []).forEach(function (lb) {
    var sp = labelSprite(lb.t, lb.x, lb.y, lb.z, lb.s);
    sp.userData.fl = lb.fl;
    gLabels.add(sp);
  });
});

/* ---------- 围护（1F/2F 外墙由 primitives 的 facade 层提供） ---------- */
/* facade 层已经在 primitives 中，这里只做透明度控制 */

/* ---------- 合批池 ---------- */
var POOLS = {};

function poolOf(L, fl, g) {
  var key = L + '|' + (fl || '');
  if (!POOLS[key]) POOLS[key] = { g: g, fl: fl, box: {}, cyl: {} };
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
    im.userData.fl = pool.fl;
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
    im.userData.fl = pool.fl;
    if (!e.ns) { im.castShadow = true; im.receiveShadow = true; }
    pool.g.add(im);
  });
}

/* ---------- primitives ---------- */
D.primitives.forEach(function (p) {
  var L = p.layer || 'structure';
  var g = gLayers[L] || gLayers.structure;
  var flatLayer = (L === 'mark' || L === 'field' || L === 'track' || L === 'court');
  var ns = flatLayer || p.op !== undefined;

  if (p.t === 'box' && p.op === undefined) {
    var pool = poolOf(L, p.fl, g), kb = 'b' + matFor(p).uuid;
    var eb = pool.box[kb] || (pool.box[kb] = { mat: matFor(p), ns: ns, m: [] });
    eb.m.push([p.x0, p.x1, p.y0, p.y1, p.z0, p.z1]);
    return;
  }
  if (p.t === 'cyl' && p.op === undefined) {
    var pool2 = poolOf(L, p.fl, g), kc = 'c' + matFor(p).uuid + '_' + (p.seg || 16);
    var ec = pool2.cyl[kc] || (pool2.cyl[kc] = { mat: matFor(p), ns: ns, seg: p.seg || 16, m: [] });
    ec.m.push([p.x, p.y, p.r, p.z0, p.z1]);
    return;
  }

  var m = null;
  if (p.t === 'box') {
    m = box(p.x0, p.x1, p.y0, p.y1, p.z0, p.z1, matFor(p), p.op !== undefined);
  } else if (p.t === 'cyl') {
    m = new THREE.Mesh(new THREE.CylinderGeometry(p.r, p.r, p.z1 - p.z0, p.seg || 16),
      matFor(p));
    m.rotation.x = Math.PI / 2;
    m.position.set(p.x, p.y, (p.z0 + p.z1) / 2);
    m.castShadow = true;
  } else if (p.t === 'ring') {
    m = new THREE.Mesh(new THREE.RingGeometry(p.r0, p.r1, 64),
      new THREE.MeshStandardMaterial({ color: p.c, roughness: 0.9, side: THREE.DoubleSide,
        transparent: p.op !== undefined, opacity: p.op !== undefined ? p.op : 1 }));
    m.scale.set(p.sx || 1, p.sy || 1, 1);
    m.position.set(p.x, p.y, p.z0);
    m.receiveShadow = true;
  } else if (p.t === 'poly') {
    m = polyMesh(p);
  }
  if (m) {
    m.userData.layer = L;
    m.userData.fl = p.fl;
    if (flatLayer) { m.castShadow = false; m.receiveShadow = false; }
    g.add(m);
  }
});

Object.keys(POOLS).forEach(function (k) { flushPool(POOLS[k]); });


/* ---------- 标签 ---------- */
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
  var rr2 = 12;
  ctx.beginPath();
  ctx.moveTo(rr2, 4);
  ctx.arcTo(cv.width - 4, 4, cv.width - 4, cv.height - 4, rr2);
  ctx.arcTo(cv.width - 4, cv.height - 4, 4, cv.height - 4, rr2);
  ctx.arcTo(4, cv.height - 4, 4, 4, rr2);
  ctx.arcTo(4, 4, cv.width - 4, 4, rr2);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, pad, cv.height / 2 + 2);
  var tex = new THREE.CanvasTexture(cv);
  tex.minFilter = THREE.LinearFilter;
  tex.encoding = THREE.sRGBEncoding;
  var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  var h = 4.0 * (scale || 1);
  sp.scale.set(h * cv.width / cv.height, h, 1);
  sp.position.set(x, y, z);
  sp.renderOrder = 20;
  return sp;
}

/* ---------- 状态 ---------- */
function primVisible(m) {
  var L = m.userData.layer, f = m.userData.fl;
  if (!layerOn(L)) return false;
  if (state.floor === 'all') return true;
  if (state.floor === 'roof') return (L === 'roof' || L === 'structure' || L === 'light');
  if (L === 'roof') return false;
  // 2F 是夹层，保留 1F 场地做参照
  if (state.floor === '2F') return true;
  if (f === undefined || f === null) return true;
  return f === state.floor;
}
var gFacadeMeshes = [];
Object.keys(gLayers).forEach(function (L) {
  if (L === 'facade') gFacadeMeshes = gLayers[L].children;
});
function apply() {
  var fl = state.floor;
  D.floors.forEach(function (f) {
    var on = (fl === 'all') || (fl === 'roof' && f.key === '1F') ||
             (f.key === '1F' && fl !== 'roof') || (fl === f.key);
    gFloors[f.key].visible = on;
  });
  Object.keys(gLayers).forEach(function (L) {
    gLayers[L].children.forEach(function (m) { m.visible = primVisible(m); });
  });
  // 围护半透明：非“全部”视图下让内部可见
  var iso = (fl !== 'all' && fl !== 'roof');
  gFacadeMeshes.forEach(function (m) {
    if (!m.userData.baseMat) m.userData.baseMat = m.material;
    if (iso) {
      if (!m.userData.isoMat) {
        var mm = m.userData.baseMat.clone();
        mm.transparent = true;
        mm.opacity = m.userData.baseMat.transparent ? 0.10 : 0.24;
        mm.depthWrite = false;
        m.userData.isoMat = mm;
      }
      m.material = m.userData.isoMat;
    } else if (m.userData.baseMat) {
      m.material = m.userData.baseMat;
    }
  });
  gLabels.visible = state.labels;
  gLabels.children.forEach(function (s) {
    s.visible = state.labels && (fl === 'all' || s.userData.fl === fl);
  });
}

/* ---------- 相机 ---------- */
var CAMS = {
  all: [[318, -258, 205], [120, 80, 7]],
  '1F': [[286, -208, 118], [120, 80, 3]],
  '2F': [[286, -208, 132], [120, 80, 9]],
  roof: [[330, -240, 290], [120, 80, 18]],
  plan: [[120, 40, 340], [120, 80, 0]],
  near: [[195, -145, 122], [120, 80, 6]],
  detail: [[176, 26, 62], [120, 80, 2]],
  south: [[140, -175, 62], [120, 60, 8]]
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
var floorBtns = [].slice.call(document.querySelectorAll('#floors [data-floor]'));
var elLayers = document.getElementById('layers');
var chkLabels = document.getElementById('chkLabels');
var CHK = {};
TOGGLES.forEach(function (t) {
  var lab = document.createElement('label');
  lab.className = 'ck';
  var cb = document.createElement('input');
  cb.type = 'checkbox';
  cb.checked = true;
  cb.onchange = function () { state.layers[t[0]] = cb.checked; apply(); };
  CHK[t[0]] = cb;
  lab.appendChild(cb);
  lab.appendChild(document.createTextNode(' ' + t[1]));
  elLayers.appendChild(lab);
});
function syncUI() {
  floorBtns.forEach(function (b) {
    b.classList.toggle('on', b.getAttribute('data-floor') === state.floor);
  });
}
floorBtns.forEach(function (b) {
  b.onclick = function () {
    state.floor = b.getAttribute('data-floor');
    syncUI(); apply();
    var c = CAMS[state.floor] || CAMS.all;
    fly(c[0], c[1]);
  };
});
chkLabels.onchange = function () { state.labels = chkLabels.checked; apply(); };
document.getElementById('btnReset').onclick = function () {
  state.floor = 'all'; state.labels = true;
  TOGGLES.forEach(function (t) { state.layers[t[0]] = true; CHK[t[0]].checked = true; });
  chkLabels.checked = true;
  syncUI(); apply(); fly(CAMS.all[0], CAMS.all[1]);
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
if (_q.get('ui') === '0') {
  document.getElementById('panel').style.display = 'none';
  document.getElementById('hint').style.display = 'none';
}
var _f = _q.get('floor');
if (_f && ['1F', '2F', 'roof', 'all'].indexOf(_f) >= 0) state.floor = _f;
var _c = _q.get('cam');
if (_c && CAMS[_c]) { camera.position.set(CAMS[_c][0][0], CAMS[_c][0][1], CAMS[_c][0][2]); }
var _l = _q.get('layers');
if (_l) {
  _l.split(',').forEach(function (k) {
    if (k.charAt(0) === '-' && CHK[k.slice(1)]) {
      state.layers[k.slice(1)] = false;
      CHK[k.slice(1)].checked = false;
    }
  });
}
syncUI(); apply();
if (!_c && CAMS[state.floor]) fly(CAMS[state.floor][0], CAMS[state.floor][1]);

var counts = {};
D.primitives.forEach(function (p) { counts[p.layer] = (counts[p.layer] || 0) + 1; });
document.getElementById('kpi').innerHTML =
  '体量 <b>240×160m</b>（38,400㎡）· 场地 <b>300×220m</b><br>' +
  '总建面 <b>44,400㎡</b> · 容积率 <b>0.67</b><br>' +
  '400m/8 道 · 内场 157.39×73m · 足球场 105×68m<br>' +
  '看台 <b>2,000 座</b> · 中央桁架 <b>177m</b><br>' +
  '低模构件 <b>' + D.primitives.length + '</b> 个';
window.__S = { scene: scene, camera: camera, controls: controls, renderer: renderer,
  state: state, D: D, counts: counts };
})();
