
(function () {
'use strict';
var D = window.__PK__;
var W = D.W, DD = D.D;
var state = { layers: {}, labels: true };

var TOGGLES = [
  ['ground', '园路跑道', ['ground']],
  ['lawn', '草坪草坡', ['lawn']],
  ['water', '水体', ['water']],
  ['plaza', '广场设施', ['plaza']],
  ['pav', '亭廊建筑', ['pav']],
  ['play', '游乐健身', ['play']],
  ['tree', '乔木', ['tree']],
  ['light', '灯具', ['light']],
  ['extra', '座椅外摆', ['extra']]
];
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
scene.fog = new THREE.Fog(BG, 1500, 3600);

var camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 1.0, 4200);
camera.up.set(0, 0, 1);
camera.position.set(560, -300, 270);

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
controls.target.set(330, 130, 4);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minPolarAngle = 0.03;
controls.minDistance = 5;
controls.maxDistance = 2400;
controls.update();

scene.add(new THREE.HemisphereLight(0xdcecff, 0xb9c2ae, 0.34));
scene.add(new THREE.AmbientLight(0xffffff, 0.11));
var sun = new THREE.DirectionalLight(0xfff1dd, 0.95);
sun.position.set(-300, -140, 420);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -420; sun.shadow.camera.right = 420;
sun.shadow.camera.top = 420; sun.shadow.camera.bottom = -420;
sun.shadow.camera.near = 40; sun.shadow.camera.far = 1400;
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.35;
sun.target.position.set(330, 130, 0);
scene.add(sun); scene.add(sun.target);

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
var FLATS = {};
function flat(c, op) {
  var k = c + '_' + op;
  if (!FLATS[k]) {
    var m = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: op,
      side: THREE.DoubleSide, depthWrite: false });
    m.color.convertSRGBToLinear();
    FLATS[k] = m;
  }
  return FLATS[k];
}

var gRoot = new THREE.Group();
scene.add(gRoot);
var gLayers = {}, gLabels = new THREE.Group();
TOGGLES.forEach(function (t) { t[2].forEach(function (L) { if (!gLayers[L]) { gLayers[L] = new THREE.Group(); gRoot.add(gLayers[L]); } }); });
gRoot.add(gLabels);

function box(x0, x1, y0, y1, z0, z1, mat, noShadow) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return null;
  var m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  if (!noShadow) { m.castShadow = true; m.receiveShadow = true; }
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
  var geo = p.th ? new THREE.ExtrudeGeometry(shape, { depth: p.th, bevelEnabled: false })
                 : new THREE.ShapeGeometry(shape);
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
function matFor(p) { return p.op !== undefined ? flat(p.c, p.op) : std(p.c, 0.9); }

/* 地面底板 */
var pad = new THREE.Mesh(new THREE.PlaneGeometry(760, 340), std(0xd6dcc9, 1.0));
pad.position.set(330, 130, -0.3);
pad.receiveShadow = true;
gRoot.add(pad);

/* 楼层底板 */
(D.floors || []).forEach(function (f) {
  var g = new THREE.Group();
  gRoot.add(g);
  if (f.autoSlab === false) {
    (f.slabRects || []).forEach(function (r) {
      var m = box(r[0], r[1], r[2], r[3], f.z - 0.22, f.z, std(0xc7c9cb, 0.95));
      if (m) g.add(m);
    });
  } else {
    var shape = new THREE.Shape();
    shape.moveTo(0, 0); shape.lineTo(W, 0); shape.lineTo(W, DD); shape.lineTo(0, DD); shape.closePath();
    var geo = new THREE.ExtrudeGeometry(shape, { depth: 0.22, bevelEnabled: false });
    var m = new THREE.Mesh(geo, std(0xc7c9cb, 0.95));
    m.position.z = f.z - 0.22;
    m.castShadow = m.receiveShadow = true;
    g.add(m);
  }
  (f.zones || []).forEach(function (z) {
    var name, r, c;
    if (Array.isArray(z)) { name = z[0]; r = z[1]; c = z[2]; }
    else { name = z.name; r = [z.x0, z.x1, z.y0, z.y1]; c = z.c; }
    var mm = box(r[0], r[1], r[2], r[3], f.z + 0.01, f.z + 0.07, flat(c, 0.92), true);
    if (mm) g.add(mm);
  });
  (f.labels || []).forEach(function (lb) {
    var sp = labelSprite(lb.t, lb.x, lb.y, lb.z, lb.s);
    gLabels.add(sp);
  });
});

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

/* primitives */
D.primitives.forEach(function (p) {
  var L = p.layer || 'extra';
  var g = gLayers[L] || gLayers.extra;
  var flatLayer = (L === 'ground' || L === 'water' || L === 'lawn' || L === 'plaza');
  var ns = flatLayer || p.op !== undefined;

  if (p.t === 'box' && p.op === undefined) {
    pushBox(poolOf(L, g), matFor(p), flatLayer, p.x0, p.x1, p.y0, p.y1, p.z0, p.z1);
    return;
  }
  if (p.t === 'cyl' && p.op === undefined) {
    pushCyl(poolOf(L, g), matFor(p), p.seg || 18, false, p.x, p.y, p.r, p.z0, p.z1);
    return;
  }
  var m = null;
  if (p.t === 'box') {
    m = box(p.x0, p.x1, p.y0, p.y1, p.z0, p.z1, matFor(p), p.op !== undefined);
  } else if (p.t === 'cyl') {
    m = new THREE.Mesh(new THREE.CylinderGeometry(p.r, p.r, p.z1 - p.z0, p.seg || 18), matFor(p));
    m.rotation.x = Math.PI / 2;
    m.position.set(p.x, p.y, (p.z0 + p.z1) / 2);
  } else if (p.t === 'poly') {
    m = polyMesh(p);
  }
  if (m) {
    if (flatLayer) { m.castShadow = false; m.receiveShadow = false; }
    m.userData.layer = L;
    g.add(m);
  }
});
Object.keys(POOLS).forEach(function (k) { flushPool(POOLS[k]); });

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

var CAMS = {
  iso: [[560, -300, 270], [330, 130, 3]],
  plan: [[330, 120, 640], [330, 130, 0]],
  near: [[250, -60, 120], [330, 130, 2]]
};
function apply() {
  Object.keys(gLayers).forEach(function (L) {
    gLayers[L].visible = layerOn(L);
  });
  gLabels.visible = state.labels;
}
var flyAnim = null;
function fly(pos, tgt) {
  if (flyAnim) cancelAnimationFrame(flyAnim);
  var p0 = camera.position.clone(), t0 = controls.target.clone();
  var p1 = new THREE.Vector3(pos[0], pos[1], pos[2]);
  var t1 = new THREE.Vector3(tgt[0], tgt[1], tgt[2]);
  var ts = performance.now();
  (function frame() {
    var u = Math.min(1, (performance.now() - ts) / 800);
    var e = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
    camera.position.lerpVectors(p0, p1, e);
    controls.target.lerpVectors(t0, t1, e);
    camera.lookAt(controls.target);
    if (u < 1) flyAnim = requestAnimationFrame(frame); else flyAnim = null;
  })();
}

var elLayers = document.getElementById('layers');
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
var chkLabels = document.getElementById('chkLabels');
chkLabels.onchange = function () { state.labels = chkLabels.checked; apply(); };
[].slice.call(document.querySelectorAll('[data-cam]')).forEach(function (b) {
  b.onclick = function () {
    var c = CAMS[b.getAttribute('data-cam')];
    if (c) fly(c[0], c[1]);
  };
});
document.getElementById('btnReset').onclick = function () {
  TOGGLES.forEach(function (t) { state.layers[t[0]] = true; CHK[t[0]].checked = true; });
  state.labels = true; chkLabels.checked = true;
  apply(); fly(CAMS.iso[0], CAMS.iso[1]);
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
var _l = _q.get('layers');
if (_l) {
  _l.split(',').forEach(function (k) {
    if (k.charAt(0) === '-' && CHK[k.slice(1)]) {
      state.layers[k.slice(1)] = false;
      CHK[k.slice(1)].checked = false;
    }
  });
}
var _c = _q.get('cam');
if (_c && CAMS[_c]) { camera.position.set(CAMS[_c][0][0], CAMS[_c][0][1], CAMS[_c][0][2]); }
apply();
if (!_c && CAMS.iso) fly(CAMS.iso[0], CAMS.iso[1]);

var counts = {};
D.primitives.forEach(function (p) { counts[p.layer] = (counts[p.layer] || 0) + 1; });
document.getElementById('kpi').innerHTML =
  '范围 <b>660×260m</b> · 14.7ha · 绿化率 <b>66.5%</b><br>' +
  '跑道 <b>2.4m×1,050m</b> · 亭 <b>9</b> + 廊架 <b>5</b><br>' +
  '广场 <b>30,000㎡</b> · 活动容量约 15,000 人<br>' +
  '构件 <b>' + D.primitives.length + '</b> 个';
window.__S = { scene: scene, camera: camera, controls: controls, renderer: renderer, state: state, D: D };
})();
