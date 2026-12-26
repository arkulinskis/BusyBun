/* bb-world3d.js: the Journey as a table set with 16 plates, one per world, in 3D (three.js through ND.stage).
   BB.world3d(el, {worlds: [{key, theme, free, locked, cur, done}], sel, hat}, onPick(key)) -> {select(key), dispose()}
   Freed worlds carry a red lantern, locked ones are grey and under a lid, the bun stands on the world that is next, golden
   dots mark the way walked so far. Everything that stands still is baked into two meshes, so phones draw a handful of
   things. The world cards under it do the same as plain buttons. */
(function () {
  'use strict';
  var BB = window.BB;

  // What stands on each plate. K = the drawing kit of bb-counter.js; a(mesh, x, y, z) adds one piece.
  var RED = 0xd8473a, GOLD = 0xf4b63c, WOOD = 0xb97f3a, CREAM = 0xfff7ea, GREEN = 0x5e9c4a, TEAL = 0x2e9c8f, DARK = 0x5a2f16;
  function house(K, a, x, z, w, wall, roof) { a(K.box(w, w * 0.7, w * 0.8, wall), x, w * 0.35, z); var r = K.cyl(0.02, w * 0.82, w * 0.55, roof, 0.03, 4); r.rotation.y = Math.PI / 4; a(r, x, w * 0.95, z); a(K.box(w * 0.24, w * 0.4, 0.03, DARK, 0.01), x, w * 0.2, z + w * 0.41); }
  function tree(K, a, x, z, s, c) { a(K.cyl(0.05 * s, 0.07 * s, 0.4 * s, WOOD, 0.02, 8), x, 0.2 * s, z); a(K.ball(0.27 * s, c), x, 0.55 * s, z); }
  function lantern(K, a, x, y, z, c, s) { s = s || 1; var b = K.ball(0.15 * s, c, 0.025); b.scale.y = 1.15; a(b, x, y, z); a(K.cyl(0.07 * s, 0.07 * s, 0.05 * s, GOLD, 0.015, 10), x, y + 0.17 * s, z); a(K.cyl(0.07 * s, 0.07 * s, 0.05 * s, GOLD, 0.015, 10), x, y - 0.17 * s, z); }
  var SET = {
    kitchen: function (K, a) { house(K, a, -0.18, -0.12, 0.66, CREAM, RED); a(K.cyl(0.17, 0.15, 0.2, 0x8c98a3), 0.46, 0.1, 0.2); a(K.cyl(0.18, 0.18, 0.03, 0x5d6b78), 0.46, 0.22, 0.2); },
    market: function (K, a) { a(K.box(0.9, 0.3, 0.36, WOOD), 0, 0.15, 0.05); [-0.42, 0.42].forEach(function (x) { a(K.cyl(0.03, 0.03, 0.8, WOOD, 0.015, 8), x, 0.4, 0.05); }); for (var i = 0; i < 5; i++) a(K.box(0.2, 0.06, 0.6, i % 2 ? CREAM : RED, 0.02), -0.4 + i * 0.2, 0.82, 0.05); lantern(K, a, -0.25, 0.58, 0.3, GOLD, 0.7); lantern(K, a, 0.25, 0.58, 0.3, RED, 0.7); },
    dimsum: function (K, a) { [[-0.24, 0, 0.36], [-0.24, 0.22, 0.36], [-0.24, 0.44, 0.36], [0.36, 0, 0.28], [0.36, 0.22, 0.28]].forEach(function (q) { a(K.cyl(q[2], q[2], 0.18, 0xe3b368), q[0], q[1] + 0.09, 0); a(K.cyl(q[2] * 1.04, q[2] * 1.04, 0.05, WOOD, 0.012), q[0], q[1] + 0.18, 0); }); },
    spice: function (K, a) { a(K.cyl(0.03, 0.46, 0.95, 0xc8431f, 0.03, 7), -0.1, 0.47, -0.05); a(K.cyl(0.03, 0.17, 0.32, 0xffd76a, 0.02, 7), -0.1, 0.82, -0.05); a(K.cyl(0.03, 0.3, 0.55, 0xe0793a, 0.03, 7), 0.42, 0.27, 0.12); },
    harbour: function (K, a) { a(K.cyl(0.66, 0.66, 0.05, 0x3d8fd1, 0.02), 0, 0.03, 0); var h = K.box(0.72, 0.2, 0.32, RED); a(h, 0, 0.18, 0.05); a(K.cyl(0.025, 0.025, 0.75, WOOD, 0.012, 8), 0, 0.6, 0.05); var s = K.box(0.4, 0.42, 0.03, CREAM, 0.02); a(s, 0.2, 0.68, 0.05); },
    banquet: function (K, a) { [[0.95, 0], [0.7, 0.36], [0.45, 0.68]].forEach(function (q) { a(K.box(q[0] * 0.72, 0.2, q[0] * 0.55, RED), 0, q[1] + 0.1, 0); var r = K.cyl(q[0] * 0.3, q[0] * 0.62, 0.15, GOLD, 0.03, 4); r.rotation.y = Math.PI / 4; a(r, 0, q[1] + 0.27, 0); }); },
    noodle: function (K, a) { a(K.cyl(0.52, 0.3, 0.36, 0x3d6fb1), 0, 0.18, 0); a(K.cyl(0.46, 0.46, 0.05, 0xf4d98e, 0), 0, 0.37, 0); a(K.ball(0.11, CREAM, 0.02), -0.15, 0.42, 0.1); [0, 0.1].forEach(function (d) { var c = K.cyl(0.02, 0.03, 1, RED, 0.012, 8); c.rotation.z = -0.7; a(c, 0.3 + d, 0.62, -0.1 + d); }); },
    bakery: function (K, a) { [[-0.3, 0.1, 0], [0.12, 0.1, 0.18], [0.3, 0.1, -0.2]].forEach(function (q) { var l = K.ball(0.27, 0xd99a52); l.scale.set(1.2, 0.75, 0.85); a(l, q[0], 0.18, q[2]); a(K.box(0.24, 0.03, 0.04, 0xf7d9a5, 0), q[0], 0.39, q[2]); }); house(K, a, -0.05, -0.34, 0.42, 0xffe2b8, 0x8a5a33); },
    garden: function (K, a) { tree(K, a, -0.4, -0.2, 1, GREEN); tree(K, a, 0.42, -0.25, 0.8, 0x7ab85c); a(K.ball(0.24, TEAL), 0.02, 0.24, 0.15); a(K.cyl(0.05, 0.09, 0.06, 0x1f7a6f, 0.015, 10), 0.02, 0.5, 0.15); var s = K.cyl(0.03, 0.05, 0.3, TEAL, 0.02, 8); s.rotation.z = -0.9; a(s, 0.32, 0.3, 0.15); },
    lake: function (K, a) { a(K.cyl(0.7, 0.7, 0.05, 0x5fb3c9, 0.02), 0, 0.03, 0); [[-0.32, 0.18], [0.36, -0.1], [0.05, 0.38]].forEach(function (q) { a(K.cyl(0.2, 0.2, 0.03, GREEN, 0.015, 14), q[0], 0.08, q[1]); }); for (var i = 0; i < 6; i++) { var p = K.ball(0.11, 0xf2a0b5, 0.02); p.scale.set(0.7, 1.4, 0.7); a(p, -0.32 + Math.cos(i * 1.05) * 0.1, 0.22, 0.18 + Math.sin(i * 1.05) * 0.1); } },
    terrace: function (K, a) { [[0.66, 0x8fbf5a], [0.5, 0x6fae4e], [0.34, 0x8fbf5a], [0.18, 0x6fae4e]].forEach(function (q, i) { a(K.cyl(q[0], q[0] + 0.04, 0.15, q[1], 0.025, 20), -0.04 * i, 0.08 + i * 0.15, -0.05 * i); }); },
    cellar: function (K, a) { [[-0.36, 0, 0.23, 0x7ab85c], [0.08, 0.14, 0.27, 0xc8643a], [0.42, -0.12, 0.2, 0x9b59d0]].forEach(function (q) { a(K.cyl(q[2], q[2] * 0.85, q[2] * 1.9, q[3]), q[0], q[2] * 0.95, q[1]); a(K.cyl(q[2] * 0.75, q[2] * 0.75, 0.08, WOOD, 0.015), q[0], q[2] * 1.95, q[1]); }); },
    orchard: function (K, a) { tree(K, a, -0.38, 0, 1.05, 0xe7b53c); tree(K, a, 0.34, -0.22, 1.2, GREEN); [0, 1, 2].forEach(function (i) { a(K.cyl(0.19 - i * 0.04, 0.2 - i * 0.03, 0.1, GOLD, 0.02), 0.24, 0.06 + i * 0.1, 0.28); }); },
    frost: function (K, a) { [[-0.3, 0.24, 0.1, 0.48], [0.22, 0.32, -0.12, 0.64], [0.36, 0.14, 0.32, 0.28]].forEach(function (q, i) { var b = K.box(q[3], q[3], q[3] * 0.9, i % 2 ? 0xd9f1ff : 0xb7def5); b.rotation.y = 0.4 + i; a(b, q[0], q[1], q[2]); }); },
    festival: function (K, a) { [[-0.42, 0.62], [0, 0.86], [0.42, 0.62]].forEach(function (q, i) { a(K.cyl(0.025, 0.025, q[1] + 0.2, WOOD, 0.012, 8), q[0], (q[1] + 0.2) / 2, -0.05); lantern(K, a, q[0], q[1], 0.1, i % 2 ? GOLD : RED, 1.25); }); },
    dragon: function (K, a) { [[-0.52, 0.16, 0.2, 0.17], [-0.3, 0.34, -0.02, 0.2], [-0.02, 0.3, -0.18, 0.22], [0.2, 0.44, 0, 0.24]].forEach(function (q) { a(K.ball(q[3], 0x3f9a6b), q[0], q[1], q[2]); a(K.cyl(0.01, 0.07, 0.16, GOLD, 0.015, 6), q[0], q[1] + q[3] + 0.04, q[2]); }); a(K.box(0.36, 0.28, 0.34, 0x3f9a6b), 0.46, 0.6, 0.16); a(K.box(0.2, 0.14, 0.28, 0x7fcf9a), 0.68, 0.54, 0.2); [-0.1, 0.12].forEach(function (z) { a(K.ball(0.05, CREAM, 0.012), 0.52, 0.78, 0.16 + z); var h = K.cyl(0.01, 0.04, 0.24, GOLD, 0.012, 6); h.rotation.z = 0.5; a(h, 0.34, 0.86, 0.16 + z); }); }
  };
  var PLATE = { kitchen: 0xf6e0b4, market: 0x6d5a8a, dimsum: 0xffd9a0, spice: 0xf3b27a, harbour: 0xbfe0ee, banquet: 0xffe08a, noodle: 0xf7cfa8, bakery: 0xffe6c4, garden: 0xcfe6a8, lake: 0xbfe6e0, terrace: 0xdcecb0, cellar: 0xb9a28c, orchard: 0xfbe39a, frost: 0xe6f5ff, festival: 0xf5a7a0, dragon: 0xb9a2d8 };

  function bake(T, K, groups) {   // many small meshes -> one coloured mesh and one ink mesh
    var P = [[], []], N = [[], []], C = [], v = new T.Vector3(), n = new T.Vector3(), nm = new T.Matrix3(), col = new T.Color();
    groups.forEach(function (g) {
      g.o.updateMatrixWorld(true);
      g.o.traverse(function (m) {
        if (!m.isMesh) return; var ink = m.material.side === T.BackSide ? 1 : 0, q = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry, p = q.attributes.position, r = q.attributes.normal; nm.getNormalMatrix(m.matrixWorld);
        col.copy(m.material.color); if (g.grey) { var l = col.r * 0.3 + col.g * 0.55 + col.b * 0.15; col.setRGB(l * 0.35 + 0.42, l * 0.34 + 0.38, l * 0.32 + 0.34); }
        for (var i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); n.fromBufferAttribute(r, i).applyMatrix3(nm).normalize(); P[ink].push(v.x, v.y, v.z); N[ink].push(n.x, n.y, n.z); if (!ink) C.push(col.r, col.g, col.b); }
      });
      g.o.traverse(function (m) { if (m.geometry) m.geometry.dispose(); });
    });
    return [0, 1].map(function (k) {
      var g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P[k], 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N[k], 3)); if (!k) g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); return g;
    });
  }

  BB.world3d = function (el, o, onPick) {
    var sel = o.sel, api = {}, last = null;
    var h = window.ND.stage(el, { fov: 26, camera: [0, 10, 10], look: [0, 0, 0], build: function (ctx) {
      var T = ctx.THREE, K = BB.toon(T), S = ctx.scene, R = ctx.renderer, ws = o.worlds, n = ws.length, made = null, spots = [], cols = 0, bun = K.bun(0.27, o.hat), ring;
      R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; K.light(S, 9); S.add(bun);
      ring = new T.Mesh(new T.TorusGeometry(0.98, 0.055, 10, 48), K.mat(GOLD)); ring.rotation.x = Math.PI / 2; S.add(ring);
      function build(c) {
        cols = c; if (made) { made.forEach(function (m) { S.remove(m); m.geometry.dispose(); }); ctx.pickables.forEach(function (m) { S.remove(m); m.geometry.dispose(); }); ctx.pickables.length = 0; }
        var rows = Math.ceil(n / c), gs = [], dx = 2.35, dz = 2.35, w = c * dx + 0.5, d = rows * dz + 0.5; spots = [];
        var table = new T.Group(); table.add(K.at(K.box(w + 0.5, 0.34, d + 0.4, 0xd9a05f, 0.05), 0, -0.37, 0)); table.add(K.at(K.box(w - 0.1, 0.04, d - 0.1, 0xe9bd7d, 0.02), 0, -0.19, 0)); table.add(K.at(K.box(w * 0.92, 0.02, d * 0.34, 0xc94032, 0.02), 0, -0.165, 0));
        gs.push({ o: table });
        ws.forEach(function (x, i) {
          var row = Math.floor(i / c), k = i % c, cx = (row % 2 ? c - 1 - k : k); spots.push({ x: (cx - (c - 1) / 2) * dx, z: (row - (rows - 1) / 2) * dz + (k % 2 ? 0.16 : -0.16) });
        });
        ws.forEach(function (x, i) {
          var p = spots[i], g = new T.Group(); g.position.set(p.x, 0, p.z);
          g.add(K.at(K.cyl(0.9, 0.62, 0.15, 0xffffff, 0.035, 36), 0, -0.08, 0)); g.add(K.at(K.cyl(0.78, 0.78, 0.03, PLATE[x.theme] || 0xf6e0b4, 0, 36), 0, 0.01, 0));
          (SET[x.theme] || SET.kitchen)(K, function (m, a, b, c2) { m.position.set(a, b + 0.02, c2 - 0.08); g.add(m); });
          gs.push({ o: g, grey: x.locked });
          var f = new T.Group(); f.position.set(p.x - 0.72, 0, p.z + 0.55);   // the flag: how far this world is
          f.add(K.at(K.cyl(0.02, 0.02, 0.5, WOOD, 0.012, 8), 0, 0.25, 0)); f.add(K.at(K.box(0.3, 0.2, 0.03, x.free ? 0x5e9c4a : x.locked ? 0x9a8f84 : GOLD, 0.02), 0.15, 0.42, 0)); gs.push({ o: f });
          if (x.free) { var q = new T.Group(); q.position.set(p.x, 0, p.z); lantern(K, function (m, a, b, c2) { m.position.set(a, b, c2); q.add(m); }, 0.74, 0.26, 0.5, RED, 1.1); gs.push({ o: q }); }
          if (i) { var a0 = spots[i - 1], len = Math.hypot(p.x - a0.x, p.z - a0.z), way = new T.Group(); for (var s = 0.42; s <= 0.6; s += 0.09) { var dot = K.ball(0.075, ws[i - 1].free ? GOLD : CREAM, 0.018); dot.position.set(a0.x + (p.x - a0.x) * s, -0.1, a0.z + (p.z - a0.z) * s); way.add(dot); } if (len) gs.push({ o: way }); }
          var hit = new T.Mesh(new T.CylinderGeometry(1, 1, 1, 12), new T.MeshBasicMaterial({ visible: false })); hit.position.set(p.x, 0.4, p.z); hit.userData.key = x.key; S.add(hit); ctx.pickables.push(hit);
        });
        var geos = bake(T, K, gs), solid = new T.Mesh(geos[0], made ? made[0].material : new T.MeshToonMaterial({ vertexColors: true, gradientMap: K.mat(GOLD).gradientMap })), ink = new T.Mesh(geos[1], made ? made[1].material : new T.MeshBasicMaterial({ color: 0x3d2416, side: T.BackSide }));
        solid.castShadow = solid.receiveShadow = true; S.add(solid); S.add(ink); made = [solid, ink];
      }
      function idx(k) { for (var i = 0; i < n; i++) if (ws[i].key === k) return i; return 0; }
      api.go = function (k) { sel = k; };
      function put(t) {
        var c = ws.findIndex(function (x) { return x.cur; }); c = c < 0 ? 0 : c; var s = spots[idx(sel)], b = spots[c];
        ring.position.set(s.x, 0.03 + (ctx.still ? 0 : Math.sin(t * 3) * 0.02), s.z); bun.position.set(b.x + 0.42, 0.03 + (ctx.still ? 0 : Math.abs(Math.sin(t * 3.4)) * 0.16), b.z + 0.5); bun.rotation.y = ctx.still ? 0 : Math.sin(t * 1.1) * 0.35;
      }
      return {
        resize: function (w, hh) {
          var a = w / hh, c = n <= 4 ? n : a > 1.75 ? 8 : a > 1.15 ? 6 : 4; if (c !== cols) build(c);
          var rows = Math.ceil(n / cols), W = cols * 2.35 + 1.3, D = rows * 2.35 + 1.2, cam = ctx.camera, tan = Math.tan(13 * Math.PI / 180), dist = Math.max(W / 2 / tan / a + D * 0.33, (D * 0.78 + 0.9) / 2 / tan + D * 0.12);
          cam.position.set(0, dist * 0.77, dist * 0.64); cam.lookAt(0, 0.1, 0.05); cam.far = 200; cam.updateProjectionMatrix();
        },
        frame: function (t) { put(t); if (!last) { last = 1; el.setAttribute('data-ready', '1'); } },
        pick: function (m) { if (onPick && m.userData.key) onPick(m.userData.key); }
      };
    } });
    return { select: function (k) { if (api.go) api.go(k); if (h) h.redraw(); }, dispose: function () { if (h) h.dispose(); } };
  };
})();
