/* Busy Bun: the Play Pass costumes (looks only, never speed, hearts or coins). Each one is drawn in the game's own hand:
   ink outlines, flat colours. back() behind the bun, body() clipped to the dough, front() over the face. r = the bun's
   radius; the body reaches from -0.95 r (top) to about 0.6 r. Hats still sit on top. The list for the shop (names,
   descriptions) is in client_code/Catalog.py: COSTUMES; the keys must match. */
(function () {
  'use strict';
  var Art = window.BB.Art, INK = '#3d2416', TAU = Math.PI * 2, circle = Art.circle, ellipse = Art.ellipse;
  function lw(r) { return Math.max(1.2, r * 0.07); }
  function shape(ctx, r, pts, fill, w) {
    ctx.beginPath(); pts.forEach(function (p, i) { if (i) { if (p.length === 4) ctx.quadraticCurveTo(p[0] * r, p[1] * r, p[2] * r, p[3] * r); else ctx.lineTo(p[0] * r, p[1] * r); } else ctx.moveTo(p[0] * r, p[1] * r); });
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = w || lw(r); ctx.lineJoin = 'round'; ctx.stroke();
  }
  function both(fn) { fn(-1); fn(1); }
  Art.COSTUMES = {
    panda: {
      back: function (ctx, r) { both(function (s) { circle(ctx, s * r * 0.68, -r * 0.72, r * 0.27, '#33272a', INK, lw(r)); circle(ctx, s * r * 0.68, -r * 0.7, r * 0.12, '#7a5f64'); }); },
      body: function (ctx, r, t, o) {
        ellipse(ctx, 0, r * 0.62, r * 1.2, r * 0.26, '#33272a');
        if (!o.back) both(function (s) { ellipse(ctx, (o.lookX || 0) * r * 0.16 + s * r * 0.34, (o.lookY || 0) * r * 0.1 + r * 0.04, r * 0.23, r * 0.27, '#4a393d', null, 0, s * 0.5); });
      },
      front: function (ctx, r, t, o, fx, fy) { if (o.back) return; both(function (s) { circle(ctx, fx + s * r * 0.32, fy - r * 0.05, r * 0.13, '#fff'); circle(ctx, fx + s * r * 0.32, fy - r * 0.04, r * 0.075, INK); }); ellipse(ctx, fx, fy + r * 0.12, r * 0.08, r * 0.05, INK); }
    },
    space: {
      back: function (ctx, r) { ctx.fillStyle = '#8fa3b5'; ctx.strokeStyle = INK; ctx.lineWidth = lw(r); both(function (s) { Art.rr(ctx, s * r * 0.98 - r * 0.16, -r * 0.35, r * 0.32, r * 0.75, r * 0.1); ctx.fill(); ctx.stroke(); }); },
      body: function (ctx, r) { ctx.fillStyle = '#e6edf3'; ctx.fillRect(-r * 1.2, r * 0.32, r * 2.4, r); ctx.fillStyle = '#e0683a'; ctx.fillRect(-r * 1.2, r * 0.3, r * 2.4, r * 0.09); },
      front: function (ctx, r, t) {
        ctx.beginPath(); ctx.ellipse(0, -r * 0.14, r * 1.12, r * 1.0, 0, 0, TAU); ctx.fillStyle = 'rgba(160,215,245,.2)'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw(r) * 1.7; ctx.stroke(); ctx.strokeStyle = '#eef4f8'; ctx.lineWidth = lw(r) * 0.8; ctx.stroke();
        ctx.beginPath(); ctx.arc(-r * 0.1, -r * 0.2, r * 0.82, Math.PI * 1.08, Math.PI * 1.36); ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = r * 0.11; ctx.lineCap = 'round'; ctx.stroke();
        ctx.beginPath(); ctx.moveTo(r * 0.55, -r * 0.98); ctx.lineTo(r * 0.72, -r * 1.36); ctx.strokeStyle = INK; ctx.lineWidth = lw(r); ctx.stroke(); circle(ctx, r * 0.73, -r * 1.4, r * 0.11, Math.sin(t * 5) > 0 ? '#ffd34d' : '#e0683a', INK, lw(r) * 0.7);
      }
    },
    dragon: {
      back: function (ctx, r, t) {
        for (var i = 0; i < 5; i++) { var a = Math.PI * (1.12 + i * 0.19); shape(ctx, r, [[Math.cos(a - 0.1) * 0.95, Math.sin(a - 0.1) * 0.9], [Math.cos(a) * 1.34, Math.sin(a) * 1.24 + 0.02 * Math.sin(t * 4 + i)], [Math.cos(a + 0.1) * 0.95, Math.sin(a + 0.1) * 0.9]], '#f4b63c'); }
      },
      body: function (ctx, r) {
        ctx.fillStyle = 'rgba(192,57,43,.92)'; ctx.fillRect(-r * 1.3, -r * 1.2, r * 2.6, r * 0.62); ctx.fillStyle = '#c0392b'; ctx.fillRect(-r * 1.3, r * 0.34, r * 2.6, r);
        ctx.strokeStyle = '#f4b63c'; ctx.lineWidth = lw(r) * 0.9; ctx.beginPath();
        for (var x = -5; x <= 5; x++) { ctx.moveTo(x * r * 0.24 + r * 0.12, r * 0.47); ctx.arc(x * r * 0.24, r * 0.47, r * 0.12, 0, Math.PI); } ctx.stroke();
      },
      front: function (ctx, r, t, o, fx, fy) {
        both(function (s) { shape(ctx, r, [[s * 0.3, -0.78], [s * 0.42, -1.25, s * 0.78, -1.3], [s * 0.62, -1.02, s * 0.6, -0.66]], '#fff1c9'); });
        if (o.back) return; ctx.strokeStyle = '#d98a1a'; ctx.lineWidth = lw(r); ctx.lineCap = 'round';
        both(function (s) { ctx.beginPath(); ctx.moveTo(fx + s * r * 0.2, fy + r * 0.26); ctx.quadraticCurveTo(fx + s * r * 0.7, fy + r * (0.2 + 0.06 * Math.sin(t * 5)), fx + s * r * 0.98, fy + r * 0.46); ctx.stroke(); });
      }
    },
    strawberry: {
      body: function (ctx, r, t, o) {
        ctx.fillStyle = '#e8525a'; ctx.fillRect(-r * 1.3, -r * 1.2, r * 2.6, r * 2.4); ellipse(ctx, (o.lookX || 0) * r * 0.16, (o.lookY || 0) * r * 0.1 + r * 0.1, r * 0.64, r * 0.46, o.back ? '#e8525a' : '#fbf1e1');
        ctx.fillStyle = '#fff1a8'; [[-0.75, -0.25], [-0.45, -0.6], [0, -0.55], [0.45, -0.62], [0.78, -0.22], [-0.85, 0.2], [0.86, 0.2], [-0.5, 0.52], [0, 0.62], [0.5, 0.52]].forEach(function (p) { ellipse(ctx, p[0] * r, p[1] * r, r * 0.045, r * 0.075, '#fff1a8'); });
      },
      front: function (ctx, r, t) { for (var i = -2; i <= 2; i++) { ctx.save(); ctx.translate(0, -r * 0.88); ctx.rotate(i * 0.62 + 0.04 * Math.sin(t * 3)); shape(ctx, r, [[-0.12, 0], [-0.2, 0.3, 0, 0.5], [0.2, 0.3, 0.12, 0]], '#5e9c4a'); ctx.restore(); } shape(ctx, r, [[-0.06, -0.86], [-0.02, -1.2], [0.1, -1.2], [0.07, -0.86]], '#457a35'); }
    },
    bee: {
      back: function (ctx, r, t) { var f = 0.8 + 0.2 * Math.sin(t * 24); both(function (s) { ellipse(ctx, s * r * 1.02, -r * 0.5, r * 0.5 * f, r * 0.3, 'rgba(226,244,255,.92)', INK, lw(r) * 0.8, s * -0.6); }); },
      body: function (ctx, r) { ctx.fillStyle = 'rgba(247,196,60,.85)'; ctx.fillRect(-r * 1.3, -r * 1.2, r * 2.6, r * 2.4); ctx.fillStyle = '#3a2a1c'; ctx.fillRect(-r * 1.3, -r * 0.72, r * 2.6, r * 0.2); ctx.fillRect(-r * 1.3, r * 0.36, r * 2.6, r * 0.18); },
      front: function (ctx, r, t) { ctx.strokeStyle = INK; ctx.lineWidth = lw(r); ctx.lineCap = 'round'; both(function (s) { var w = Math.sin(t * 6 + s) * r * 0.05; ctx.beginPath(); ctx.moveTo(s * r * 0.2, -r * 0.88); ctx.quadraticCurveTo(s * r * 0.3, -r * 1.25, s * r * 0.55 + w, -r * 1.3); ctx.stroke(); circle(ctx, s * r * 0.56 + w, -r * 1.3, r * 0.1, '#f7c43c', INK, lw(r) * 0.7); }); }
    },
    pirate: {
      body: function (ctx, r) { ctx.fillStyle = '#fff'; ctx.fillRect(-r * 1.3, r * 0.3, r * 2.6, r); ctx.fillStyle = '#2f5f8f'; for (var i = 0; i < 3; i++) ctx.fillRect(-r * 1.3, r * (0.33 + i * 0.16), r * 2.6, r * 0.07); },
      front: function (ctx, r, t, o, fx, fy) {
        shape(ctx, r, [[-0.92, -0.42], [-0.5, -0.8, 0, -0.78], [0.5, -0.8, 0.92, -0.42], [0, -0.7, -0.92, -0.42]], '#c0392b');
        shape(ctx, r, [[0.84, -0.46], [1.18, -0.62], [1.12, -0.34]], '#c0392b'); shape(ctx, r, [[0.84, -0.44], [1.16, -0.2], [0.98, -0.1]], '#a52d22');
        [-0.45, 0, 0.45].forEach(function (x) { circle(ctx, x * r, -r * 0.7, r * 0.05, '#fff'); });
        if (o.back) return; ctx.strokeStyle = INK; ctx.lineWidth = lw(r) * 0.8; ctx.beginPath(); ctx.moveTo(-r * 0.86, -r * 0.4); ctx.lineTo(fx + r * 0.5, fy + r * 0.02); ctx.stroke(); ellipse(ctx, fx + r * 0.32, fy - r * 0.04, r * 0.2, r * 0.19, INK);
      }
    },
    robot: {
      back: function (ctx, r) { both(function (s) { ctx.fillStyle = '#8796a3'; Art.rr(ctx, s * r * 1.05 - r * 0.14, -r * 0.16, r * 0.28, r * 0.36, r * 0.07); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw(r); ctx.stroke(); }); },
      body: function (ctx, r) { ctx.fillStyle = 'rgba(176,196,210,.9)'; ctx.fillRect(-r * 1.3, -r * 1.2, r * 2.6, r * 2.4); ctx.strokeStyle = 'rgba(61,36,22,.55)'; ctx.lineWidth = lw(r) * 0.7; ctx.beginPath(); ctx.moveTo(-r * 1.2, -r * 0.42); ctx.lineTo(r * 1.2, -r * 0.42); ctx.moveTo(-r * 1.2, r * 0.38); ctx.lineTo(r * 1.2, r * 0.38); ctx.stroke(); [-0.8, 0.8].forEach(function (x) { circle(ctx, x * r, -r * 0.55, r * 0.045, INK); circle(ctx, x * r * 0.95, r * 0.48, r * 0.045, INK); }); },
      front: function (ctx, r, t, o, fx, fy) {
        ctx.strokeStyle = INK; ctx.lineWidth = lw(r); ctx.beginPath(); ctx.moveTo(0, -r * 0.92); ctx.lineTo(0, -r * 1.24); ctx.stroke(); circle(ctx, 0, -r * 1.3, r * 0.12, Math.sin(t * 6) > 0 ? '#ff6a5a' : '#ffd34d', INK, lw(r) * 0.8);
        if (o.back) return; Art.rr(ctx, fx - r * 0.62, fy - r * 0.28, r * 1.24, r * 0.42, r * 0.12); ctx.fillStyle = '#26323b'; ctx.fill(); ctx.stroke();
        var blink = Math.sin(t * 1.3) > 0.985; both(function (s) { ctx.fillStyle = '#8ff0d8'; ctx.fillRect(fx + s * r * 0.32 - r * 0.11, fy - r * (blink ? 0.08 : 0.17), r * 0.22, r * (blink ? 0.05 : 0.2)); });
      }
    },
    yeti: {
      back: function (ctx, r, t) { ctx.beginPath(); for (var i = 0; i < 44; i++) { var a = i / 44 * TAU, q = i % 2 ? 1.0 : 1.2 + 0.02 * Math.sin(t * 4 + i); ctx.lineTo(Math.cos(a) * r * q * 1.02, Math.sin(a) * r * q * 0.86 - r * 0.12); } ctx.closePath(); ctx.fillStyle = '#e9f6ff'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw(r); ctx.lineJoin = 'round'; ctx.stroke(); },
      body: function (ctx, r, t, o) { ctx.fillStyle = '#e9f6ff'; ctx.fillRect(-r * 1.3, -r * 1.2, r * 2.6, r * 2.4); ellipse(ctx, (o.lookX || 0) * r * 0.16, (o.lookY || 0) * r * 0.1 + r * 0.06, r * 0.66, r * 0.46, o.back ? '#e9f6ff' : '#9fcfe8'); },
      front: function (ctx, r, t, o, fx, fy) { both(function (s) { shape(ctx, r, [[s * 0.46, -0.74], [s * 0.62, -1.2, s * 0.92, -1.12], [s * 0.76, -0.95, s * 0.74, -0.6]], '#c9b08a'); }); if (o.back) return; both(function (s) { shape(ctx, r, [[fx / r + s * 0.1 - 0.05, fy / r + 0.2], [fx / r + s * 0.1, fy / r + 0.34], [fx / r + s * 0.1 + 0.05, fy / r + 0.2]], '#fff', lw(r) * 0.5); }); }
    }
  };
})();
