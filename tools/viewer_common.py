# -*- coding: utf-8 -*-
"""查看器公共增强脚本：自由漫游摄像机 + 性能 HUD

三份查看器（site_preview / sports_preview / park_preview）都暴露 window.__S，
这里在页面末尾注入一段自包含脚本：

  F 或面板按钮  切换 环绕 / 漫游
  W A S D      前后左右（相对镜头朝向）
  Q / E        升 / 降
  Shift        加速 3 倍
  鼠标左键拖动  转头
  滚轮         调速度

HUD 显示：模式 / 速度 / 坐标 / FPS / draw call，方便定位问题和验证优化。
"""

FLY_JS = r"""
(function () {
  var V = window.__S;
  if (!V || !V.camera || !V.controls || !V.renderer) return;
  var camera = V.camera, controls = V.controls, renderer = V.renderer;
  var up = new THREE.Vector3(0, 0, 1);
  var mode = 'orbit';
  var keys = {};
  var speed = 45;
  var pitch = 0;
  var drag = false, lastX = 0, lastY = 0;

  /* ---------- HUD ---------- */
  var hud = document.createElement('div');
  hud.style.cssText = 'position:fixed;right:14px;bottom:54px;z-index:40;' +
    'background:rgba(18,26,36,.78);color:#dfe8f2;border-radius:8px;padding:7px 11px;' +
    'font:11px/1.55 "Microsoft YaHei",sans-serif;white-space:pre;pointer-events:none;';
  document.body.appendChild(hud);

  var btn = document.createElement('button');
  btn.textContent = '漫游 (F)';
  btn.style.cssText = 'position:fixed;right:14px;bottom:14px;z-index:41;' +
    'background:#3c7d54;color:#fff;border:0;border-radius:8px;padding:7px 13px;' +
    'font:12px "Microsoft YaHei",sans-serif;cursor:pointer;box-shadow:0 3px 10px rgba(0,0,0,.2)';
  document.body.appendChild(btn);

  var origUpdate = controls.update;
  function setMode(m) {
    mode = m;
    if (m === 'fly') {
      // 漫游时停掉 OrbitControls.update，否则 lookAt(target) 会把鼠标转头拉回去
      controls.enabled = false;
      controls.update = function () {};
    } else {
      controls.enabled = true;
      controls.update = origUpdate;
      controls.target.copy(camera.position).addScaledVector(
        camera.getWorldDirection(new THREE.Vector3()), 30);
      origUpdate.call(controls);
    }
    if (m === 'fly') { pitch = 0; }
    btn.textContent = (m === 'fly') ? '环绕 (F)' : '漫游 (F)';
    btn.style.background = (m === 'fly') ? '#b5652f' : '#3c7d54';
  }
  btn.onclick = function () { setMode(mode === 'fly' ? 'orbit' : 'fly'); };
  addEventListener('keydown', function (e) {
    if (e.code === 'KeyF' && !e.ctrlKey && !e.metaKey) { setMode(mode === 'fly' ? 'orbit' : 'fly'); }
    keys[e.code] = true;
  });
  addEventListener('keyup', function (e) { keys[e.code] = false; });

  /* ---------- 鼠标转头 ---------- */
  var el = renderer.domElement;
  el.addEventListener('mousedown', function (e) {
    if (mode !== 'fly' || e.button !== 0) return;
    drag = true; lastX = e.clientX; lastY = e.clientY;
    el.style.cursor = 'grabbing';
  });
  addEventListener('mouseup', function () { drag = false; el.style.cursor = ''; });
  addEventListener('mousemove', function (e) {
    if (!drag || mode !== 'fly') return;
    var dx = e.clientX - lastX, dy = e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    camera.rotateOnWorldAxis(up, -dx * 0.0032);
    var np = pitch - dy * 0.0028;
    np = Math.max(-1.45, Math.min(1.45, np));
    camera.rotateX(np - pitch);
    pitch = np;
  });
  el.addEventListener('wheel', function (e) {
    if (mode !== 'fly') return;
    e.preventDefault();
    speed = Math.max(6, Math.min(400, speed * (e.deltaY > 0 ? 0.86 : 1.16)));
  }, { passive: false });

  /* ---------- 移动 ---------- */
  var clock = new THREE.Clock();
  function tick() {
    requestAnimationFrame(tick);
    var dt = Math.min(0.1, clock.getDelta());
    if (mode === 'fly') {
      var fwd = new THREE.Vector3();
      camera.getWorldDirection(fwd);
      var right = new THREE.Vector3().crossVectors(fwd, up).normalize();
      var v = speed * (keys['ShiftLeft'] || keys['ShiftRight'] ? 3.0 : 1.0) * dt;
      var mv = new THREE.Vector3();
      if (keys['KeyW'] || keys['ArrowUp']) mv.add(fwd);
      if (keys['KeyS'] || keys['ArrowDown']) mv.addScaledVector(fwd, -1);
      if (keys['KeyD'] || keys['ArrowRight']) mv.add(right);
      if (keys['KeyA'] || keys['ArrowLeft']) mv.addScaledVector(right, -1);
      if (keys['KeyE'] || keys['Space']) mv.add(up);
      if (keys['KeyQ']) mv.addScaledVector(up, -1);
      if (mv.lengthSq() > 0) {
        mv.normalize().multiplyScalar(v);
        camera.position.add(mv);
        if (camera.position.z < 1.4) camera.position.z = 1.4;
      }
      controls.target.copy(camera.position).addScaledVector(fwd, 30);
    }
    updateHud();
  }

  /* ---------- FPS / draw call ---------- */
  var frames = 0, t0 = performance.now(), fps = 0;
  function updateHud() {
    frames++;
    var now = performance.now();
    if (now - t0 > 500) { fps = Math.round(frames * 1000 / (now - t0)); frames = 0; t0 = now; }
    if (mode === 'fly') {
      hud.textContent = '漫游 · 速度 ' + Math.round(speed) + ' m/s\n' +
        'X ' + camera.position.x.toFixed(0) + '  Y ' + camera.position.y.toFixed(0) +
        '  Z ' + camera.position.z.toFixed(1) + '\n' +
        'FPS ' + fps + ' · draw ' + (renderer.info.render.calls || 0);
    } else {
      hud.textContent = '环绕 · FPS ' + fps + ' · draw ' + (renderer.info.render.calls || 0) + '\n' +
        '按 F 或右下角按钮进入漫游';
    }
  }
  // URL: ?fly=1 直接进漫游；?x=&y=&z= 指定落点（方便分享一个机位）
  var Q = new URLSearchParams(location.search);
  // 兼容 #fly=1;x=300;y=60;z=2 这种写法（分享机位时不怕 & 被截断）
  (location.hash || '').replace(/^#/, '').split(/[;&]/).forEach(function (kv) {
    var i = kv.indexOf('=');
    if (i > 0 && Q.get(kv.slice(0, i)) === null) Q.set(kv.slice(0, i), kv.slice(i + 1));
  });
  if (Q.get('x') !== null && Q.get('y') !== null) {
    var px = parseFloat(Q.get('x')), py = parseFloat(Q.get('y'));
    var pz = Q.get('z') === null ? 40 : parseFloat(Q.get('z'));
    camera.position.set(px, py, pz);
    // 页面自身的入场动画会覆盖机位，等动画结束再落一次
    setTimeout(function () { camera.position.set(px, py, pz); }, 1100);
  }
  if (Q.get('fly') === '1') setMode('fly');
  tick();
})();
"""
