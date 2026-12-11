(function () {
  'use strict';

  /* ---------------------------------------------------------- 数据 */
  var DS = window.__SCENE__;
  var scenes = DS.scenes || [];
  var site = DS.site || { W: 200, H: 120 };

  var LAYER_NAME = { site: '场地', massing: '体量', detail: '细节', roof: '屋面' };
  var layerKeys = [];
  scenes.forEach(function (s) {
    (s.primitives || []).forEach(function (p) {
      var k = p.layer || 'detail';
      if (layerKeys.indexOf(k) < 0) layerKeys.push(k);
    });
  });
  if (!layerKeys.length) layerKeys = ['site', 'massing', 'detail'];
  var layerOn = {};
  layerKeys.forEach(function (k) { layerOn[k] = true; });

  var state = { sc: 'all', floor: 'all', labels: true };

  /* ---------------------------------------------------------- 场景 */
  var scene = new THREE.Scene();
  var BG = new THREE.Color(0xe9f1f8).convertSRGBToLinear();
  scene.background = BG;
  scene.fog = new THREE.Fog(BG, Math.max(site.W, site.H) * 3, Math.max(site.W, site.H) * 8);

  var camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.5, 8000);
  camera.up.set(0, 0, 1);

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
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.maxPolarAngle = Math.PI * 0.495;
  controls.minDistance = 2;

  var span = Math.max(site.W, site.H);
  controls.target.set(site.W / 2, site.H / 2, 0);
  camera.position.set(site.W / 2 + span * 0.55, site.H / 2 - span * 0.75, span * 0.6);
  controls.maxDistance = span * 6;
  controls.update();

  scene.add(new THREE.HemisphereLight(0xdcecff, 0xb9c2ae, 0.34));
  scene.add(new THREE.AmbientLight(0xffffff, 0.11));
  var sun = new THREE.DirectionalLight(0xfff1dd, 0.95);
  sun.position.set(-span * 0.6, -span * 0.3, span);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  var sc2 = span * 0.8;
  sun.shadow.camera.left = -sc2; sun.shadow.camera.right = sc2;
  sun.shadow.camera.top = sc2; sun.shadow.camera.bottom = -sc2;
  sun.shadow.camera.near = 10; sun.shadow.camera.far = span * 4;
  sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.35;
  sun.target.position.set(site.W / 2, site.H / 2, 0);
  scene.add(sun); scene.add(sun.target);

  /* ---------------------------------------------------------- 材质 */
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
    if (op >= 1) return std(c, 0.9);
    var k = c + '_' + op;
    if (!FLATS[k]) {
      var m = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: op, side: THREE.DoubleSide, depthWrite: false });
      m.color.convertSRGBToLinear();
      FLATS[k] = m;
    }
    return FLATS[k];
  }

  var gRoot = new THREE.Group();
  scene.add(gRoot);

  function box(x0, x1, y0, y1, z0, z1, mat, noShadow) {
    if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return null;
    var m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
    m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    if (!noShadow) { m.castShadow = true; m.receiveShadow = true; }
    return m;
  }

  /* ---------------------------------------------------------- 实例化 */
  function poolNew() { return {}; }
  function poolBox(c, mat, fl, x0, x1, y0, y1, z0, z1) {
    var k = mat.uuid + '|' + (fl || '');
    if (!c[k]) c[k] = { mat: mat, kind: 'box', fl: fl, list: [] };
    c[k].list.push([x0, x1, y0, y1, z0, z1]);
  }
  function poolCyl(c, mat, seg, fl, x, y, r, z0, z1) {
    var k = mat.uuid + '_' + seg + '|' + (fl || '');
    if (!c[k]) c[k] = { mat: mat, kind: 'cyl', seg: seg, fl: fl, list: [] };
    c[k].list.push([x, y, r, z0, z1]);
  }
  function flushPool(c, group) {
    var m4 = new THREE.Matrix4();
    Object.keys(c).forEach(function (k) {
      var e = c[k], n = e.list.length;
      if (!n) return;
      var im;
      if (e.kind === 'box') {
        im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), e.mat, n);
        e.list.forEach(function (r, i) {
          m4.makeScale(r[1] - r[0], r[3] - r[2], r[5] - r[4]);
          m4.setPosition((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (r[4] + r[5]) / 2);
          im.setMatrixAt(i, m4);
        });
      } else {
        im = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, e.seg), e.mat, n);
        e.list.forEach(function (r, i) {
          m4.makeRotationX(Math.PI / 2);
          m4.scale(new THREE.Vector3(r[2], r[4] - r[3], r[2]));
          m4.setPosition(r[0], r[1], (r[3] + r[4]) / 2);
          im.setMatrixAt(i, m4);
        });
      }
      im.instanceMatrix.needsUpdate = true;
      im.castShadow = true;
      im.receiveShadow = true;
      im.userData.fl = e.fl;
      group.add(im);
    });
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
    var mat = new THREE.MeshStandardMaterial({ color: p.c, roughness: 0.94, metalness: 0.01, side: THREE.DoubleSide, transparent: p.op !== undefined, opacity: p.op !== undefined ? p.op : 1 });
    mat.color.convertSRGBToLinear();
    var m = new THREE.Mesh(geo, mat);
    m.position.z = p.z || 0;
    m.castShadow = !!p.th;
    m.receiveShadow = !!p.th;
    return m;
  }

  function rectOf(o) {
    if (Array.isArray(o)) return [o[1][0], o[1][1], o[1][2], o[1][3]];
    return [o.x0, o.x1, o.y0, o.y1];
  }
  function colorOf(o) { return Array.isArray(o) ? o[2] : (o.c || '#cccccc'); }
  function nameOf(o) { return Array.isArray(o) ? o[0] : o.name; }

  /* ---------------------------------------------------------- 标签 */
  var gLabels = new THREE.Group();
  gRoot.add(gLabels);
  function labelSprite(text, x, y, z, scale) {
    var fs = 46, pad = 24;
    var cv = document.createElement('canvas');
    var ctx = cv.getContext('2d');
    var font = 'bold ' + fs + 'px "Microsoft YaHei", sans-serif';
    ctx.font = font;
    cv.width = Math.ceil(ctx.measureText(text).width + pad * 2);
    cv.height = fs + pad + 10;
    ctx = cv.getContext('2d');
    ctx.font = font;
    ctx.fillStyle = 'rgba(28,35,44,0.80)';
    var r = 12;
    ctx.beginPath();
    ctx.moveTo(r, 4);
    ctx.arcTo(cv.width - 4, 4, cv.width - 4, cv.height - 4, r);
    ctx.arcTo(cv.width - 4, cv.height - 4, 4, cv.height - 4, r);
    ctx.arcTo(4, cv.height - 4, 4, 4, r);
    ctx.arcTo(4, 4, cv.width - 4, 4, r);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.textBaseline = 'middle';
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

  /* ---------------------------------------------------------- 构建 */
  function buildScene(s) {
    var G = new THREE.Group();
    G.position.set(s.x || 0, s.y || 0, 0);
    gRoot.add(G);
    s._g = { G: G, floors: {}, prims: {}, labels: [] };

    (s.floors || []).forEach(function (f) {
      var g = new THREE.Group();
      s._g.floors[f.key] = g;
      G.add(g);
      if (s.slab !== false && f.slab !== false) {
        var sm = box(0, s.W || site.W, 0, s.D || site.H, (f.z || 0) - 0.2, f.z || 0, std('#c7c9cb'));
        if (sm) g.add(sm);
      }
      if ((f.zones || []).length) {
        var zp = poolNew();
        (f.zones || []).forEach(function (z) {
          var r = rectOf(z);
          poolBox(zp, flat(colorOf(z), 0.92), null, r[0], r[1], r[2], r[3], (f.z || 0) + 0.01, (f.z || 0) + 0.07);
        });
        flushPool(zp, g);
      }
      if ((f.units || []).length) {
        var up = poolNew();
        (f.units || []).forEach(function (u) {
          poolBox(up, flat(u.c || '#d8b06a', 0.95), null, u.x0, u.x1, u.y0, u.y1,
                  (f.z || 0) + 0.08, (f.z || 0) + 0.12);
        });
        flushPool(up, g);
      }
      (f.cores || []).forEach(function (c) {
        var r = rectOf(c);
        var m = box(r[0], r[1], r[2], r[3], f.z || 0, (f.z || 0) + 4.0, std('#4b5a63'));
        if (m) g.add(m);
      });
      (f.labels || []).forEach(function (lb) {
        if (!lb.t) return;
        var sp = labelSprite(lb.t, lb.x, lb.y, lb.z || 3, lb.s || 1);
        sp.position.x += s.x || 0;
        sp.position.y += s.y || 0;
        sp.userData.fl = f.key;
        gLabels.add(sp);
        s._g.labels.push(sp);
      });
    });

    var pools = {};
    (s.labels || []).forEach(function (lb) {
      var sp = labelSprite(lb.t, lb.x, lb.y, lb.z || 3, lb.s || 1);
      sp.position.x += s.x || 0;
      sp.position.y += s.y || 0;
      gLabels.add(sp);
      s._g.labels.push(sp);
    });

    (s.primitives || []).forEach(function (p) {
      var L = p.layer || 'detail';
      if (!s._g.prims[L]) { s._g.prims[L] = new THREE.Group(); G.add(s._g.prims[L]); }
      if (!pools[L]) pools[L] = { box: poolNew(), cyl: poolNew() };
      var m = null;
      if (p.t === 'box') {
        if (p.op === undefined) {
          poolBox(pools[L].box, std(p.c, 0.9), p.fl, p.x0, p.x1, p.y0, p.y1, p.z0, p.z1);
          return;
        }
        poolBox(pools[L].box, flat(p.c, p.op), p.fl, p.x0, p.x1, p.y0, p.y1, p.z0, p.z1);
        return;
        /* 不透明之外的 box 也走合批 */
        m = box(p.x0, p.x1, p.y0, p.y1, p.z0, p.z1,
          p.op !== undefined ? flat(p.c, p.op) : std(p.c, 0.9), p.op !== undefined);
      } else if (p.t === 'poly') {
        m = polyMesh(p);
      } else if (p.t === 'cyl') {
        if (p.op === undefined) {
          poolCyl(pools[L].cyl, std(p.c, 0.85), p.seg || 18, p.fl, p.x, p.y, p.r, p.z0, p.z1);
          return;
        }
        poolCyl(pools[L].cyl, flat(p.c, p.op), p.seg || 18, p.fl, p.x, p.y, p.r, p.z0, p.z1);
        return;
        m = new THREE.Mesh(new THREE.CylinderGeometry(p.r, p.r, p.z1 - p.z0, p.seg || 18),
          p.op !== undefined ? flat(p.c, p.op) : std(p.c, 0.85));
        m.rotation.x = Math.PI / 2;
        m.position.set(p.x, p.y, (p.z0 + p.z1) / 2);
      } else if (p.t === 'ring') {
        m = new THREE.Mesh(new THREE.RingGeometry(p.r0, p.r1, 48),
          new THREE.MeshStandardMaterial({ color: p.c, side: THREE.DoubleSide, roughness: 0.9, transparent: p.op !== undefined, opacity: p.op !== undefined ? p.op : 1 }));
        m.scale.set(p.sx || 1, p.sy || 1, 1);
        m.position.set(p.x, p.y, p.z0);
      }
      if (m) {
        m.userData.fl = p.fl;
        if (p.op === undefined && p.t !== 'poly') { m.castShadow = true; m.receiveShadow = true; }
        s._g.prims[L].add(m);
      }
    });
    Object.keys(pools).forEach(function (L) {
      flushPool(pools[L].box, s._g.prims[L]);
      flushPool(pools[L].cyl, s._g.prims[L]);
    });
  }
  scenes.forEach(buildScene);

  /* ---------------------------------------------------------- UI */
  var elS = document.getElementById('scenes');
  var elF = document.getElementById('floors');
  var elL = document.getElementById('layers');
  var chkLabels = document.getElementById('chkLabels');
  var CHK = {};

  function floorsAll() {
    var out = [];
    scenes.forEach(function (s) {
      (s.floors || []).forEach(function (f) { if (out.indexOf(f.key) < 0) out.push(f.key); });
    });
    return out;
  }

  function buildUI() {
    elS.innerHTML = '';
    if (scenes.length > 1) {
      var all = document.createElement('button');
      all.textContent = '全部';
      all.className = state.sc === 'all' ? 'on' : '';
      all.onclick = function () { state.sc = 'all'; state.floor = 'all'; buildUI(); apply(); flyIso(); };
      elS.appendChild(all);
      scenes.forEach(function (s) {
        var b = document.createElement('button');
        b.textContent = s.name || s.id;
        b.className = state.sc === s.id ? 'on' : '';
        b.onclick = function () { state.sc = s.id; state.floor = 'all'; buildUI(); apply(); flyTo(s); };
        elS.appendChild(b);
      });
    } else {
      var only = document.createElement('button');
      only.textContent = scenes[0].name || scenes[0].id || '场景';
      only.className = 'on';
      elS.appendChild(only);
    }

    elF.innerHTML = '';
    var ab = document.createElement('button');
    ab.textContent = '全部';
    ab.className = state.floor === 'all' ? 'on' : '';
    ab.onclick = function () { state.floor = 'all'; buildUI(); apply(); };
    elF.appendChild(ab);
    floorsAll().forEach(function (k) {
      var b = document.createElement('button');
      b.textContent = k;
      b.className = state.floor === k ? 'on' : '';
      b.onclick = function () { state.floor = k; buildUI(); apply(); };
      elF.appendChild(b);
    });
  }

  layerKeys.forEach(function (k) {
    var lab = document.createElement('label');
    lab.className = 'ck';
    var cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.checked = true;
    cb.onchange = function () { layerOn[k] = cb.checked; apply(); };
    CHK[k] = cb;
    lab.appendChild(cb);
    lab.appendChild(document.createTextNode(' ' + (LAYER_NAME[k] || k)));
    elL.appendChild(lab);
  });
  chkLabels.onchange = function () { state.labels = chkLabels.checked; apply(); };

  function apply() {
    scenes.forEach(function (s) {
      var on = state.sc === 'all' || state.sc === s.id;
      s._g.G.visible = on;
      Object.keys(s._g.floors).forEach(function (k) {
        s._g.floors[k].visible = on && (state.floor === 'all' || state.floor === k);
      });
      Object.keys(s._g.prims).forEach(function (L) {
        var g = s._g.prims[L];
        g.visible = on && layerOn[L];
        g.children.forEach(function (m) {
          m.visible = (state.floor === 'all' || !m.userData.fl || m.userData.fl === state.floor);
        });
      });
      s._g.labels.forEach(function (sp) {
        sp.visible = state.labels && (state.floor === 'all' || sp.userData.fl === state.floor);
      });
    });
  }

  /* ---------------------------------------------------------- 相机 */
  var flyAnim = null;
  function fly(pos, tgt) {
    if (flyAnim) cancelAnimationFrame(flyAnim);
    var p0 = camera.position.clone(), t0 = controls.target.clone();
    var p1 = new THREE.Vector3(pos[0], pos[1], pos[2]);
    var t1 = new THREE.Vector3(tgt[0], tgt[1], tgt[2]);
    var ts = performance.now();
    (function frame() {
      var u = Math.min(1, (performance.now() - ts) / 700);
      var e = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
      camera.position.lerpVectors(p0, p1, e);
      controls.target.lerpVectors(t0, t1, e);
      camera.lookAt(controls.target);
      if (u < 1) flyAnim = requestAnimationFrame(frame); else flyAnim = null;
    })();
  }
  function flyIso() {
    fly([site.W / 2 + span * 0.55, site.H / 2 - span * 0.75, span * 0.6],
        [site.W / 2, site.H / 2, 0]);
  }
  function flyTo(s) {
    var x = (s.x || 0) + (s.W || site.W) / 2;
    var y = (s.y || 0) + (s.D || site.H) / 2;
    var sp = Math.max(s.W || site.W, s.D || site.H);
    fly([x + sp * 0.5, y - sp * 0.7, sp * 0.55], [x, y, 0]);
  }
  function flyPlan() {
    fly([site.W / 2, site.H / 2 + 0.1, span * 1.25], [site.W / 2, site.H / 2, 0]);
  }
  function flyNear() {
    fly([site.W / 2 + span * 0.25, site.H / 2 - span * 0.4, span * 0.18],
        [site.W / 2, site.H / 2, 2]);
  }

  [].slice.call(document.querySelectorAll('[data-cam]')).forEach(function (b) {
    b.onclick = function () {
      var k = b.getAttribute('data-cam');
      if (k === 'plan') flyPlan(); else if (k === 'near') flyNear(); else flyIso();
    };
  });
  document.getElementById('btnReset').onclick = function () {
    state.sc = 'all'; state.floor = 'all'; state.labels = true;
    layerKeys.forEach(function (k) { layerOn[k] = true; CHK[k].checked = true; });
    chkLabels.checked = true;
    buildUI(); apply(); flyIso();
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

  /* ---------------------------------------------------------- 统计 */
  var prims = 0, zones = 0;
  scenes.forEach(function (s) {
    prims += (s.primitives || []).length;
    (s.floors || []).forEach(function (f) { zones += (f.zones || []).length; });
  });
  document.getElementById('stats').innerHTML =
    '场景 <b>' + scenes.length + '</b> · 楼层 <b>' + floorsAll().length +
    '</b> · 区域 <b>' + zones + '</b> · 构件 <b>' + prims + '</b>';

  buildUI();
  apply();
  if (new URLSearchParams(location.search).get('cam') !== 'plan') flyIso();

  window.__S = { scene: scene, camera: camera, controls: controls, renderer: renderer, state: state, DS: DS };
})();
