/* bb-counter.js: the 3D kitchen counter on the title screen. The bun rolls after a finger, the mouse or the arrow keys, an ant
   walks its rounds, a scallion waits, and the steamer is the door into the game.
   BB.counter(el, {onDoor, hat}) mounts it (three.js through ND.stage; the element's own picture stays without WebGL).
   It also runs as the launch screen: head_html calls BB.launch() before Anvil has loaded, so there is something to play with
   while the app starts. The Landing page then takes the same stage over (BB.adoptLaunch) instead of starting a new one. */
(function () {
  'use strict';
  var BB = window.BB = window.BB || {}, INK = 0x3d2416;

  // ---------------------------------------------------------------- the drawn look: flat toon colours with an ink edge
  BB.toon = function (T) {
    var g = new T.DataTexture(new Uint8Array([150, 215, 255]), 3, 1, T.RedFormat); g.minFilter = g.magFilter = T.NearestFilter; g.needsUpdate = true;
    var ink = new T.MeshBasicMaterial({ color: INK, side: T.BackSide }), mats = {};
    var K = {
      mat: function (c) { return mats[c] || (mats[c] = new T.MeshToonMaterial({ color: c, gradientMap: g })); },
      mesh: function (geo, c, edge) {   // edge = the ink line's width in units
        var m = new T.Mesh(geo, typeof c === 'object' ? c : K.mat(c)); m.castShadow = true;
        if (edge !== 0) {
          var o = geo.clone(), p = o.attributes.position, n = o.attributes.normal, w = edge || 0.03;
          // corners that share a place share one direction, so the line has no gaps
          var at = {}, i, k, v; for (i = 0; i < p.count; i++) { k = [p.getX(i), p.getY(i), p.getZ(i)].map(function (q) { return Math.round(q * 200); }).join(); v = at[k] || (at[k] = [0, 0, 0]); v[0] += n.getX(i); v[1] += n.getY(i); v[2] += n.getZ(i); at['#' + i] = k; }
          for (i = 0; i < p.count; i++) { v = at[at['#' + i]]; var l = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) || 1; p.setXYZ(i, p.getX(i) + v[0] / l * w, p.getY(i) + v[1] / l * w, p.getZ(i) + v[2] / l * w); }
          m.add(new T.Mesh(o, ink));
        }
        return m;
      },
      box: function (w, h, d, c, e) { return K.mesh(new T.BoxGeometry(w, h, d), c, e); },
      cyl: function (a, b, h, c, e, n) { return K.mesh(new T.CylinderGeometry(a, b, h, n || 28), c, e); },
      ball: function (r, c, e) { return K.mesh(new T.SphereGeometry(r, 24, 16), c, e); },
      at: function (m, x, y, z) { m.position.set(x, y, z); return m; },
      light: function (scene, size) {
        scene.add(new T.HemisphereLight(0xffffff, 0xf0d0a0, 1.7)); var s = new T.DirectionalLight(0xfff2d8, 2.1); s.position.set(-4, 9, 5); s.castShadow = true;
        s.shadow.mapSize.set(1024, 1024); var c = s.shadow.camera; c.left = c.bottom = -size; c.right = c.top = size; c.far = 30; s.shadow.bias = -0.002; s.shadow.normalBias = 0.03; scene.add(s);
      },
      word: function (text, w, h, size, bg) {   // a painted label
        var c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w); var x = c.getContext('2d');
        if (bg) { x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height); } x.fillStyle = '#3d2416'; x.font = '700 ' + size + 'px Fredoka, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 256, c.height / 2 + size * 0.05);
        var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: t, transparent: !bg }));
      },
      steamer: function (r, h) {   // a bamboo steamer: rings, slats and a lid
        var g2 = new T.Group(), base = K.cyl(r, r, h, 0xe3b368); base.position.y = h / 2; g2.add(base);
        [0.12, 0.88].forEach(function (q) { var b = K.cyl(r * 1.05, r * 1.05, h * 0.16, 0xb97f3a, 0.015); b.position.y = h * q; g2.add(b); });
        var lid = new T.Group(), top = K.mesh(new T.SphereGeometry(r * 1.02, 28, 8, 0, Math.PI * 2, 0, Math.PI / 2), 0xf0cf8e); top.scale.y = 0.3; lid.add(top);
        var knob = K.ball(r * 0.13, 0xb97f3a); knob.position.y = r * 0.34; lid.add(knob); lid.position.y = h; g2.add(lid); g2.lid = lid; return g2;
      },
      bun: function (r, hat) {
        var g3 = new T.Group(), pts = [[0, 0], [0.86, 0], [1, 0.12], [1.02, 0.4], [0.93, 0.78], [0.7, 1.12], [0.38, 1.34], [0.1, 1.42], [0, 1.42]].map(function (q) { return new T.Vector2(q[0] * r, q[1] * r); });
        var body = K.mesh(new T.LatheGeometry(new T.SplineCurve(pts).getPoints(26), 30), 0xfffaf0, 0.035); g3.add(body);
        for (var i = 0; i < 7; i++) { var f = K.box(r * 0.06, r * 0.05, r * 0.42, 0xc99a63, 0); f.position.set(Math.sin(i * 0.9) * r * 0.3, r * 1.32, Math.cos(i * 0.9) * r * 0.3); f.rotation.set(0.42, i * 0.9, 0, 'YXZ'); g3.add(f); }
        var kn = K.ball(r * 0.12, 0xffe9c4, 0.02); kn.position.y = r * 1.44; g3.add(kn);
        [-1, 1].forEach(function (s) {
          var e = K.ball(r * 0.105, INK, 0); e.scale.set(1, 1.35, 0.5); e.position.set(s * r * 0.33, r * 0.66, r * 0.93); g3.add(e); var w = K.ball(r * 0.035, 0xffffff, 0); w.position.set(s * r * 0.33 + r * 0.03, r * 0.72, r * 0.99); g3.add(w);
          var c = K.ball(r * 0.14, 0xf7a9a0, 0); c.scale.set(1.25, 0.7, 0.3); c.position.set(s * r * 0.6, r * 0.45, r * 0.8); c.rotation.y = s * 0.6; g3.add(c);
        });
        var m = new T.Mesh(new T.TorusGeometry(r * 0.1, r * 0.03, 8, 14, Math.PI), new T.MeshBasicMaterial({ color: INK })); m.rotation.z = Math.PI; m.position.set(0, r * 0.52, r * 1.0); g3.add(m);
        if (hat === 'toque') { var hh = K.cyl(r * 0.45, r * 0.4, r * 0.4, 0xffffff); hh.position.y = r * 1.55; g3.add(hh); [[0, 0], [0.28, 0.1], [-0.28, 0.1], [0, -0.25]].forEach(function (q) { var p = K.ball(r * 0.33, 0xffffff); p.position.set(q[0] * r, r * 1.92, q[1] * r); g3.add(p); }); }
        g3.traverse(function (q) { if (q.isMesh) q.castShadow = true; }); return g3;
      }
    };
    return K;
  };

  // ---------------------------------------------------------------- the counter
  BB.counter = function (el, o) {
    o = o || {}; var keys = {}, aim = null, h, off = [];
    function on(t, n, f, q) { t.addEventListener(n, f, q); off.push(function () { t.removeEventListener(n, f, q); }); }
    var MAP = { ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd' };
    function typing(e) { return /INPUT|TEXTAREA|SELECT/.test((e.target || {}).tagName || '') || document.querySelector('.modal.in, .bb-modal-bg, #lk-root[open]'); }
    on(window, 'keydown', function (e) { var k = MAP[e.code]; if (!k || e.ctrlKey || e.metaKey || e.altKey || typing(e)) return; if (!el.isConnected || window.scrollY > el.offsetHeight * 0.6) return; keys[k] = 1; aim = null; e.preventDefault(); });
    on(window, 'keyup', function (e) { var k = MAP[e.code]; if (k) keys[k] = 0; });
    on(window, 'blur', function () { keys = {}; });
    var st = { moved: false, got: false, t0: performance.now(), firstMove: 0 };
    h = window.ND.stage(el, { fov: 30, camera: [0, 7.6, 9.2], look: [0, 0.2, 0.3], build: function (ctx) {
      var T = ctx.THREE, K = BB.toon(T), S = ctx.scene, W = 4.1, D = 2.1, R = ctx.renderer; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
      K.light(S, 6);
      var top = K.box(W * 2 + 1.1, 0.42, D * 2 + 1.1, 0xe9bd7d, 0.045); top.position.y = -0.21; top.receiveShadow = true; S.add(top);
      var front = K.box(W * 2 + 0.7, 1.1, D * 2 + 0.6, 0xb6713d, 0.045); front.position.y = -1; S.add(front);
      [-2.6, 0, 2.6].forEach(function (x) { var dr = K.box(2.2, 0.62, 0.08, 0xd08d50, 0.03); dr.position.set(x, -0.98, D + 0.36); S.add(dr); var kn = K.ball(0.09, 0xf4b63c, 0.02); kn.position.set(x, -0.98, D + 0.47); S.add(kn); });
      for (var i = 0; i < 9; i++) for (var j = 0; j < 5; j++) if ((i + j) % 2) { var ti = new T.Mesh(new T.PlaneGeometry(1.02, 1.02), K.mat(0xf6e0b4)); ti.rotation.x = -Math.PI / 2; ti.position.set((i - 4) * 1.02, 0.004, (j - 2) * 1.02); ti.receiveShadow = true; S.add(ti); }
      // a cutting board with a knife, a bowl, a sauce bottle, a plant: things to roll around
      var solid = [];
      function put(m, x, z, r, y) { m.position.set(x, y || 0, z); S.add(m); if (r) solid.push([x, z, r]); return m; }
      var pot = new T.Group(); pot.add(K.at(K.cyl(0.36, 0.27, 0.48, 0xc8643a), 0, 0.24, 0)); [[0, 0.85, 0, 0.34], [-0.24, 0.66, 0.05, 0.25], [0.25, 0.68, 0.02, 0.26]].forEach(function (q) { pot.add(K.at(K.ball(q[3], 0x5e9c4a), q[0], q[1], q[2])); }); put(pot, -3.55, -1.55, 0.42);
      var bowl = new T.Group(); bowl.add(K.at(K.cyl(0.62, 0.36, 0.44, 0x2e9c8f), 0, 0.22, 0)); bowl.add(K.at(K.cyl(0.54, 0.54, 0.06, 0xf4c95e, 0), 0, 0.43, 0)); bowl.add(K.at(K.ball(0.14, 0xfff7ea, 0.02), 0.16, 0.5, 0.05)); bowl.add(K.at(K.ball(0.1, 0x5e9c4a, 0.02), -0.2, 0.48, 0.12)); put(bowl, 0.35, -1.3, 0.66);
      var bot = new T.Group(); bot.add(K.at(K.cyl(0.2, 0.23, 0.7, 0x6b2b1c), 0, 0.35, 0)); bot.add(K.at(K.cyl(0.09, 0.16, 0.24, 0x6b2b1c), 0, 0.8, 0)); bot.add(K.at(K.cyl(0.11, 0.11, 0.12, 0xe0483a), 0, 0.96, 0)); put(bot, -1.55, 1.35, 0.27);
      var door = K.steamer(0.78, 0.62); put(door, 3.15, -0.9, 0);
      var hole = new T.Mesh(new T.PlaneGeometry(0.72, 0.5), new T.MeshBasicMaterial({ color: 0x5a2f16 })); hole.position.set(-0.36, 0.3, 0.72); hole.rotation.y = -0.46; door.add(hole);
      var glow = new T.Mesh(new T.PlaneGeometry(0.6, 0.4), new T.MeshBasicMaterial({ color: 0xffd76a })); glow.position.set(-0.37, 0.27, 0.735); glow.rotation.y = -0.46; door.add(glow);
      var sign = new T.Group(); sign.add(K.at(K.cyl(0.035, 0.035, 0.8, 0x8a5a33, 0.015), 0, 0.4, 0)); sign.add(K.at(K.box(1.15, 0.42, 0.08, 0xfff7ea), 0, 0.95, 0)); var w = K.word((BB.store && BB.store.get('bb.sign', '')) || 'Level 1', 1.05, 0.36, 128); w.position.set(0, 0.95, 0.06); sign.add(w); put(sign, 3.55, 0.72, 0.1); sign.rotation.y = -0.2;
      var veg = new T.Group(); [-0.09, 0, 0.09].forEach(function (x, n) { var s = K.cyl(0.05, 0.05, 0.62, 0x6fae4e, 0.02, 10); s.position.set(x, 0.32, 0); s.rotation.z = (n - 1) * 0.16; veg.add(s); var q = K.cyl(0.062, 0.062, 0.18, 0xfff7ea, 0.02, 10); q.position.set(x * 0.6, 0.06, 0); veg.add(q); }); put(veg, 0.3, 0.95, 0);
      var ant = new T.Group(), legs = []; ant.add(K.at(K.ball(0.17, 0x7a2f1c), -0.24, 0.2, 0)); ant.add(K.at(K.ball(0.12, 0x7a2f1c), 0, 0.2, 0)); ant.add(K.at(K.ball(0.14, 0x7a2f1c), 0.21, 0.23, 0));
      [-1, 1].forEach(function (s) { ant.add(K.at(K.ball(0.035, 0xffffff, 0.01), 0.32, 0.29, s * 0.06)); for (var n = 0; n < 3; n++) { var lg = K.cyl(0.018, 0.018, 0.26, INK, 0, 6); lg.position.set((n - 1) * 0.11, 0.1, s * 0.15); lg.rotation.x = s * 0.9; ant.add(lg); legs.push(lg); } }); put(ant, 1.6, 0.2, 0);
      var bun = K.bun(0.42, o.hat); S.add(bun);
      var p = { x: -2.6, z: 0.35, vx: 0, vz: 0, face: 0.6, sq: 0, hurt: 0, gone: 0 }, ray = new T.Raycaster(), plane = new T.Plane(new T.Vector3(0, 1, 0), 0), hit = new T.Vector3(), a0 = 0;
      S.traverse(function (m) { if (m.isMesh && m !== hole && m !== glow && !m.material.map) m.receiveShadow = m.receiveShadow || m.parent !== bun; });
      function point(e) {
        var b = el.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), ctx.camera);
        if (ray.ray.intersectPlane(plane, hit)) aim = { x: Math.max(-W, Math.min(W, hit.x)), z: Math.max(-D, Math.min(D, hit.z)) };
      }
      el.style.touchAction = 'pan-y';
      on(el, 'pointerdown', function (e) { if (e.target.closest('a,button')) return; point(e); }); on(el, 'pointermove', function (e) { if (e.pointerType === 'mouse' || e.buttons) point(e); });
      on(el, 'touchmove', function (e) { if (e.cancelable && Math.abs(p.vx) + Math.abs(p.vz) > 0.4) e.preventDefault(); }, { passive: false });
      on(el, 'pointerleave', function () { aim = null; });
      function step(dt, t) {
        var ix = (keys.r ? 1 : 0) - (keys.l ? 1 : 0), iz = (keys.d ? 1 : 0) - (keys.u ? 1 : 0), sp = 4.3, q;
        if (!ix && !iz && aim) { var dx = aim.x - p.x, dz = aim.z - p.z, d = Math.sqrt(dx * dx + dz * dz); if (d > 0.12) { q = Math.min(1, d / 0.7); ix = dx / d * q; iz = dz / d * q; } }
        else if (ix && iz) { ix *= 0.72; iz *= 0.72; }
        if (p.hurt > 0) { p.hurt -= dt; ix = iz = 0; }
        q = 1 - Math.exp(-dt * 9); p.vx += (ix * sp - p.vx) * q; p.vz += (iz * sp - p.vz) * q; p.x += p.vx * dt; p.z += p.vz * dt;
        if (!st.moved && (ix || iz)) { st.moved = true; st.firstMove = performance.now(); if (o.onMove) o.onMove(); }
        p.x = Math.max(-W, Math.min(W, p.x)); p.z = Math.max(-D, Math.min(D, p.z));
        solid.forEach(function (s) { var ax = p.x - s[0], az = p.z - s[1], l = Math.sqrt(ax * ax + az * az) || 1, m = s[2] + 0.4; if (l < m) { p.x = s[0] + ax / l * m; p.z = s[1] + az / l * m; } });
        a0 += dt * 0.75; var ax2 = 1.55 + Math.cos(a0) * 0.35, az2 = 0.15 + Math.sin(a0) * 1.6; ant.rotation.y = Math.atan2(-Math.cos(a0) * 1.6, -Math.sin(a0) * 0.35); ant.position.set(ax2, 0, az2);
        legs.forEach(function (g, n) { g.rotation.z = Math.sin(t * 16 + n * 2) * 0.5; });
        var gx = p.x - ax2, gz = p.z - az2, gl = Math.sqrt(gx * gx + gz * gz); if (gl < 0.62 && p.hurt <= 0) { p.hurt = 0.55; p.vx = gx / gl * 6; p.vz = gz / gl * 6; p.sq = 1; }
        if (!st.got && Math.abs(p.x - 0.3) + Math.abs(p.z - 0.95) < 0.7) { st.got = true; if (o.onFood) o.onFood(); }
        if (st.got && veg.scale.x > 0.02) { veg.position.y += dt * 2.6; veg.rotation.y += dt * 12; veg.scale.multiplyScalar(1 - dt * 2.6); if (veg.scale.x < 0.1) veg.visible = false; }
        var ex = p.x - 2.75, ez = p.z + 0.05; if (!p.gone && st.moved && ex * ex + ez * ez < 0.34) { p.gone = 0.001; if (o.onDoor) o.onDoor(); }
      }
      function place(t) {
        var v = Math.min(1, Math.sqrt(p.vx * p.vx + p.vz * p.vz) / 4), hop = Math.abs(Math.sin(t * 9)) * 0.16 * v, sq = 1 + Math.sin(t * 2.4) * 0.02 - (p.hurt > 0 ? 0.35 : 0) + (v > 0.2 ? Math.cos(t * 18) * 0.05 : 0);
        bun.position.set(p.x, hop, p.z); bun.scale.set(1 + (1 - sq) * 0.6, sq, 1 + (1 - sq) * 0.6);
        var want = v > 0.12 ? Math.atan2(p.vx, p.vz) * 0.75 : 0.12, dd = want - p.face; p.face += dd * 0.16; bun.rotation.y = p.face; bun.rotation.z = -p.vx * 0.03;
        if (p.gone) { p.gone = Math.min(1, p.gone + 0.05); bun.scale.multiplyScalar(1 - p.gone * 0.97); bun.position.y += p.gone * 0.3; }
        var g4 = 0.5 + 0.5 * Math.sin(t * 3.2); glow.material.color.setRGB(1, 0.7 + g4 * 0.2, 0.25 + g4 * 0.25); door.lid.position.y = 0.62 + (st.got || p.gone ? 0.16 + g4 * 0.05 : 0.02 * g4); door.lid.rotation.z = st.got || p.gone ? -0.12 : 0;
      }
      st.info = function () { return { x: p.x, z: p.z, moved: st.moved, got: st.got, ready: st.ready }; };
      st.reset = function () { p.gone = 0; p.x = -2.6; p.z = 0.35; p.vx = p.vz = 0; aim = null; };
      return {
        resize: function (w2, h2) { var a = w2 / h2, c = ctx.camera, k = Math.max(1, 1.7 / a); c.position.set(0, 7.6 * k, 9.2 * k); c.fov = 30; c.lookAt(0, a < 1.2 ? 0 : 0.15, 0.25); c.updateProjectionMatrix(); },
        frame: function (t, dt) { if (!st.ready) { st.ready = performance.now(); el.setAttribute('data-ready', Math.round(st.ready)); } if (ctx.still) { bun.position.set(p.x, 0, p.z); ant.position.set(1.6, 0, 0.2); return; } step(dt, t); place(t); },
        dispose: function () { off.forEach(function (f) { f(); }); }
      };
    } });
    return { state: st, info: function () { return st.info ? st.info() : null; }, reset: function () { if (st.reset) st.reset(); }, options: o, el: el,
      rest: function () { if (!st.ready && h) h.dispose(); },   // Play was pressed before the counter was drawn: don't spend time on it
      dispose: function () { off.forEach(function (f) { f(); }); if (h) h.dispose(); } };
  };

  // ---------------------------------------------------------------- the launch screen
  /* While Anvil loads: the title and the counter, straight from the page's head. The door (or the Play button) remembers the
     wish; the Landing page reads it (BB.launched.go) and opens level 1 the moment the app is there. */
  BB.launched = null;  // always there: startup.py reads it on every address
  BB.launch = function () {
    var h = location.hash.replace(/^#!?\/?/, '').split('/')[0].split('?')[0];
    if (BB.launched || (h && h !== 'landing') || !document.body || document.documentElement.classList.contains('bb-ready')) return;
    var w = document.createElement('div'); w.id = 'nd-bb-launch'; w.className = 'bb nd-bb-hero';
    w.innerHTML = '<div class="nd-bb-stage"></div><div class="nd-bb-herotext"><p class="g-logo">Busy <span>Bun</span></p><p class="nd-bb-tag">Roll into the steamer to start.</p><button type="button" class="bb-btn big red">▶ Play</button></div>';
    document.body.appendChild(w);
    document.documentElement.classList.add('nd-bb-launching');
    var L = BB.launched = { el: w, go: false }, stage = w.firstChild, b = w.querySelector('button');
    function go() { if (L.go) return; L.go = true; L.counter.rest(); b.textContent = 'Opening the kitchen…'; b.disabled = true; if (L.onGo) L.onGo(); }
    b.onclick = go; L.counter = BB.counter(stage, { onDoor: go });  // needs nd-stage.js: head_html waits for it
    setTimeout(function () { if (BB.launched === L && w.isConnected) BB.endLaunch(); }, 60000);
  };
  // The Landing page: move the running stage into its own place, or start one there.
  BB.adoptLaunch = function (slot, o) {
    var L = BB.launched, c; document.documentElement.classList.remove('nd-bb-launching');
    if (L && L.counter && L.el.isConnected) {
      c = L.counter; slot.replaceWith(c.el); c.options.onDoor = o.onDoor; L.el.remove(); BB.launched = null;
      return { go: L.go, counter: c };
    }
    if (L) { L.el.remove(); BB.launched = null; }
    slot.className = 'nd-bb-stage'; return { go: false, counter: BB.counter(slot, o) };
  };
  BB.endLaunch = function () { var L = BB.launched; document.documentElement.classList.remove('nd-bb-launching'); if (L) { L.counter.dispose(); L.el.remove(); BB.launched = null; } };
})();
