/* bb-maker.js: the level maker for players (Pages/Maker): the admin builder's idea in a small, touch-friendly form.
   BB.mountMaker(el, {theme, data, tiles, items, styles, pests, pickups, limits}, onChange) ->
       {json(), problems() (JSON list of plain sentences), theme(key), destroy()}
   One finger or the mouse paints; the two hands of the job are a tool (Draw, Rubber, Move) and a thing to draw.
   Neighbours pick from the food that is in the level and speak in set phrases; there is no free text here. The server
   checks everything again (Maker.tidy_level). */
(function () {
  'use strict';
  var BB = window.BB, Art = BB.Art, FLY = { fly: 1, gull: 1, wasp: 1 };
  var START = { w: 14, h: 10 };

  BB.mountMaker = function (el, o, onChange) {
    var esc = BB.esc, L = o.limits, theme = o.theme || 'kitchen', undo = [], tool = 'draw', brush = { b: 'tile', v: '#' }, group = 'room', sel = -1, z = 28, down = null, alive = true;
    var FOODS = ['pork_belly', 'chicken', 'shrimp', 'scallion', 'egg', 'mushroom', 'cabbage', 'garlic', 'honey', 'rice'].filter(function (k) { return o.items[k]; });
    Object.keys(o.items).forEach(function (k) { if (FOODS.length < 24 && FOODS.indexOf(k) < 0 && !o.items[k].gold && o.items[k].rarity !== 'legendary') FOODS.push(k); });
    var solid = {}; o.tiles.forEach(function (t) { if (t.solid) solid[t.ch] = 1; });

    function blank(w, h) {
      var t = []; for (var y = 0; y < h; y++) { var r = ''; for (var x = 0; x < w; x++) r += (!x || !y || x === w - 1 || y === h - 1) ? '#' : '.'; t.push(r); }
      return { w: w, h: h, tiles: t, ents: [{ t: 'start', x: 1, y: 1 }, { t: 'exit', x: w - 2, y: h - 2 }], goals: { meat: 0, errands: true, nests: false }, par: 40, intro: '' };
    }
    function good(q) { return q && q.tiles && q.tiles.length === q.h && q.tiles[0].length === q.w && Array.isArray(q.ents) && q.w <= L.w[1] && q.h <= L.h[1]; }
    var d = good(o.data) ? o.data : blank(START.w, START.h);

    function meat() { return d.ents.filter(function (e) { return e.t === 'item' && (o.items[e.k] || {}).cat === 'meat'; }).length; }
    function count(t) { return d.ents.filter(function (e) { return e.t === t; }).length; }
    function clean() {   // the goals follow what is in the level
      if (d.goals.all && meat()) d.goals.meat = meat(); else d.goals.meat = d.goals.all ? 0 : Math.min(d.goals.meat || 0, meat());
    }
    function out() { clean(); var c = JSON.parse(JSON.stringify(d)); delete c.goals.all; c.goals.errands = !!c.goals.errands; c.goals.nests = !!c.goals.nests; c.par = Math.max(20, Math.round((d.w + d.h) * 1.6 + d.ents.length * 1.5)); return c; }

    function problems() {
      var p = [], st = d.ents.filter(function (e) { return e.t === 'start'; })[0], ex = d.ents.filter(function (e) { return e.t === 'exit'; })[0];
      if (!st) return ['Put the bun somewhere.']; if (!ex) return ['Put the steamer somewhere.'];
      var seen = {}, todo = [[st.x, st.y]]; seen[st.x + ',' + st.y] = 1;
      while (todo.length) { var c = todo.pop(); [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (q) { var x = c[0] + q[0], y = c[1] + q[1], k = x + ',' + y; if (x < 0 || y < 0 || x >= d.w || y >= d.h || seen[k]) return; var ch = d.tiles[y][x]; if (!solid[ch] || ch === 'X') { seen[k] = 1; todo.push([x, y]); } }); }
      d.ents.forEach(function (e) { var on = solid[d.tiles[e.y][e.x]]; if (on && !(e.t === 'pest' && FLY[e.k])) p.push('Something stands inside a wall. Move it or rub the wall out.'); else if (e.t !== 'pest' && e.t !== 'pickup' && !seen[e.x + ',' + e.y]) p.push({ exit: "The bun can't get to the steamer. Open a way.", npc: "The bun can't get to a neighbour.", item: "The bun can't get to some of the food.", nest: "The bun can't get to a nest." }[e.t] || ''); });
      var have = {}, want = {}; d.ents.forEach(function (e) { if (e.t === 'item') have[e.k] = (have[e.k] || 0) + 1; else if (e.t === 'npc') want[e.wants] = (want[e.wants] || 0) + e.count; });
      Object.keys(want).forEach(function (k) { if (want[k] > (have[k] || 0)) p.push('A neighbour wants ' + want[k] + ' × ' + (o.items[k] || {}).name + '. Put ' + (want[k] - (have[k] || 0)) + ' more in.'); });
      if (!count('item')) p.push('Put some food in the level.');
      return p.filter(Boolean);
    }

    // ------------------------------------------------------------ the panel
    var GROUPS = [['room', '🧱 Room'], ['food', '🥬 Food'], ['pests', '🐜 Pests'], ['more', '🎁 Extras']];
    function things() {
      if (group === 'room') return o.tiles.map(function (t) { return { b: 'tile', v: t.ch, n: t.name.replace(/ \(.*\)/, '') }; });
      if (group === 'food') return FOODS.map(function (k) { return { b: 'item', v: k, n: o.items[k].name }; });
      if (group === 'pests') return o.pests.map(function (p) { return { b: 'pest', v: p.key, n: p.name }; }).concat(o.pests.slice(0, 5).map(function (p) { return { b: 'nest', v: p.key, n: p.name + ' nest' }; }));
      return [{ b: 'start', v: 'start', n: 'The bun' }, { b: 'exit', v: 'exit', n: 'Steamer' }].concat(o.styles.map(function (s) { return { b: 'npc', v: s.key, n: s.name }; }), o.pickups.map(function (p) { return { b: 'pickup', v: p.key, n: p.name.replace(/ \(.*\)/, '') }; }));
    }
    function draw1(c, e, cx, cy, s) {
      if (e.t === 'start') Art.drawBun(c, cx, cy, s * 0.32, { t: 0, hat: 'none' });
      else if (e.t === 'exit') Art.drawSteamer(c, cx, cy, s * 0.4, { open: false, t: 0, noLock: true });
      else if (e.t === 'item') Art.drawItem(c, o.items[e.k] || { emoji: '❔' }, cx, cy, s, 0, { still: true });
      else if (e.t === 'pickup') { if (e.k === 'coin') Art.drawCoin(c, cx, cy, s * 0.24, 0, true); else Art.drawPickup(c, e.k, cx, cy, s, 0); }
      else if (e.t === 'pest') Art.drawPest(c, e.k, cx, cy, s * 0.3, { t: 0, ang: -Math.PI / 2 + 0.0001, hp: 1, maxHp: 1 });
      else if (e.t === 'nest') { Art.drawNest(c, cx, cy, s * 0.4, { t: 0 }); Art.drawPest(c, e.k, cx + s * 0.26, cy - s * 0.24, s * 0.14, { t: 0, ang: -Math.PI / 2, hp: 1, maxHp: 1 }); }
      else if (e.t === 'npc') Art.drawNPC(c, e.style, cx, cy, s * 0.34, { t: 0 });
    }
    function icon(t) {
      var c = Art.canvas(44, 44), s = 44;
      if (t.b === 'tile') { var m = t.v === '#' ? ['###', '###', '...'] : [t.v + t.v + t.v, t.v + t.v + t.v, t.v + t.v + t.v]; c.ctx.translate(-s, -s); for (var y = 0; y < 3; y++) for (var x = 0; x < 3; x++) Art.drawTile(c.ctx, Art.theme(theme), m, x, y, x * s, y * s, s, 0.3); }
      else draw1(c.ctx, t.b === 'npc' ? { t: 'npc', style: t.v } : { t: t.b, k: t.v }, 22, 22, 44);
      c.el.setAttribute('aria-hidden', 'true'); return c.el;
    }
    el.innerHTML = '<div class="nd-bb-mtools"></div><div class="nd-bb-mcanvas"><canvas aria-label="Your level"></canvas></div><div class="nd-bb-mgroups" role="group" aria-label="What to draw"></div><div class="nd-bb-mpal" role="group" aria-label="Things"></div><div class="nd-bb-minsp"></div>';
    var bar = el.children[0], wrap = el.children[1], cv = wrap.firstChild, ctx = cv.getContext('2d'), gr = el.children[2], pal = el.children[3], insp = el.children[4];
    function b(a, t, on, off) { return '<button type="button" class="bb-btn small ' + (on ? '' : 'cream') + '" data-a="' + a + '"' + (on != null ? ' aria-pressed="' + !!on + '"' : '') + (off ? ' disabled' : '') + '>' + t + '</button>'; }
    function panels() {
      bar.innerHTML = b('draw', '✏️ Draw', tool === 'draw') + b('rub', '🧽 Rubber', tool === 'rub') + b('move', '✋ Move', tool === 'move') + b('undo', '↶ Undo', null, !undo.length) + b('smaller', '− Smaller', null, d.w <= L.w[0] && d.h <= L.h[0]) + b('bigger', '+ Bigger', null, d.w >= L.w[1] && d.h >= L.h[1]) + b('clear', '🗑 Start over');
      gr.innerHTML = GROUPS.map(function (g) { return b('g:' + g[0], g[1], group === g[0]); }).join('');
      pal.innerHTML = '';
      things().forEach(function (t) {
        var x = document.createElement('button'); x.type = 'button'; x.className = 'nd-bb-mthing' + (tool === 'draw' && brush.b === t.b && brush.v === t.v ? ' on' : ''); x.setAttribute('aria-pressed', String(brush.b === t.b && brush.v === t.v));
        x.appendChild(icon(t)); x.insertAdjacentHTML('beforeend', '<span>' + esc(t.n) + '</span>'); x.onclick = function () { brush = { b: t.b, v: t.v }; tool = 'draw'; sel = -1; panels(); }; pal.appendChild(x);
      });
      goals();
    }
    function goals() {
      var e = d.ents[sel], h = '';
      if (e && e.t === 'npc') {
        var foods = {}; d.ents.forEach(function (q) { if (q.t === 'item') foods[q.k] = 1; }); foods[e.wants] = 1;
        h = '<p class="nd-bb-wants"><b>' + esc(o.styles.filter(function (s) { return s.key === e.style; })[0].name) + ' wants</b> <select data-s="wants" aria-label="What the neighbour wants">' + Object.keys(foods).map(function (k) { return '<option value="' + k + '"' + (k === e.wants ? ' selected' : '') + '>' + esc(o.items[k].emoji + ' ' + o.items[k].name) + '</option>'; }).join('') + '</select> × <select data-s="count" aria-label="How many">' + [1, 2, 3, 4, 5].map(function (n) { return '<option' + (n === e.count ? ' selected' : '') + '>' + n + '</option>'; }).join('') + '</select></p>';
      }
      function c(k, t, on) { return '<label class="nd-bb-check"><input type="checkbox" data-c="' + k + '"' + (on ? ' checked' : '') + '> ' + t + '</label>'; }
      insp.innerHTML = h + '<div class="nd-bb-goals"><b>To win:</b> ' + (meat() ? c('all', 'collect all the meat', d.goals.all) : '') + (count('npc') ? c('errands', 'help every neighbour', d.goals.errands) : '') + (count('nest') ? c('nests', 'smash every nest', d.goals.nests) : '') + '<span>hop into the steamer.</span></div>';
    }
    el.onclick = function (ev) {
      var q = ev.target.closest('[data-a]'); if (!q) return; var a = q.dataset.a;
      if (a === 'draw' || a === 'rub' || a === 'move') { tool = a; sel = -1; }
      else if (a === 'undo') { if (undo.length) { d = JSON.parse(undo.pop()); sel = -1; done(); } }
      else if (a === 'bigger' || a === 'smaller') { snap(); var g = a === 'bigger' ? 1 : -1; resize(Math.max(L.w[0], Math.min(L.w[1], d.w + 2 * g)), Math.max(L.h[0], Math.min(L.h[1], d.h + g))); done(); }
      else if (a === 'clear') { snap(); d = blank(START.w, START.h); sel = -1; done(); BB.toast('A clean kitchen. Undo brings the old one back.'); }
      else if (a.slice(0, 2) === 'g:') { group = a.slice(2); var th = things(), had = th.some(function (q) { return q.b === brush.b && q.v === brush.v; }); if (!had) { var f = th[group === 'more' ? 2 : 0]; brush = { b: f.b, v: f.v }; } tool = 'draw'; }  // a group opens with its first thing in the hand
      panels(); render();
    };
    insp.onchange = function (ev) {
      var t = ev.target; snap();
      if (t.dataset.c) d.goals[t.dataset.c] = t.checked;
      else if (t.dataset.s && d.ents[sel]) d.ents[sel][t.dataset.s] = t.dataset.s === 'count' ? +t.value : t.value;
      done(); goals(); render();
    };

    // ------------------------------------------------------------ editing
    function snap() { undo.push(JSON.stringify(d)); if (undo.length > 60) undo.shift(); }
    function done() { clean(); if (alive) onChange(); }
    function resize(w, h) {
      var x, y, t = [];
      for (y = 0; y < h; y++) { var r = ''; for (x = 0; x < w; x++) { var edge = !x || !y || x === w - 1 || y === h - 1, old = d.tiles[y] && d.tiles[y][x]; r += edge ? '#' : old && x < d.w - 1 && y < d.h - 1 ? old : '.'; } t.push(r); }
      d.ents.forEach(function (e) { if (e.t === 'start' || e.t === 'exit') { e.x = Math.min(e.x, w - 2); e.y = Math.min(e.y, h - 2); t[e.y] = t[e.y].slice(0, e.x) + '.' + t[e.y].slice(e.x + 1); } });
      d.ents = d.ents.filter(function (e, i) { return e.x < w - 1 && e.y < h - 1 && !d.ents.some(function (q, j) { return j < i && q.x === e.x && q.y === e.y; }); }); d.w = w; d.h = h; d.tiles = t; sel = -1;
    }
    function at(x, y) { for (var i = 0; i < d.ents.length; i++) if (d.ents[i].x === x && d.ents[i].y === y) return i; return -1; }
    function put(x, y, ch) { d.tiles[y] = d.tiles[y].slice(0, x) + ch + d.tiles[y].slice(x + 1); }
    var FULL = { item: 'items', pest: 'pests', nest: 'nests', npc: 'npcs', pickup: 'pickups' };
    function paint(x, y) {
      var i = at(x, y), e = d.ents[i], fixed = e && (e.t === 'start' || e.t === 'exit');
      if (tool === 'rub') { if (e && !fixed) d.ents.splice(i, 1); else if (!e && x && y && x < d.w - 1 && y < d.h - 1) put(x, y, '.'); return; }
      if (brush.b === 'tile') { if (e && solid[brush.v]) { if (fixed) return; d.ents.splice(i, 1); } if ((!x || !y || x === d.w - 1 || y === d.h - 1) && !solid[brush.v]) return; put(x, y, brush.v); return; }
      if (fixed || !x || !y || x === d.w - 1 || y === d.h - 1) return;
      if (brush.b === 'start' || brush.b === 'exit') { if (e) d.ents.splice(i, 1); d.ents.forEach(function (q) { if (q.t === brush.b) { q.x = x; q.y = y; } }); if (solid[d.tiles[y][x]]) put(x, y, '.'); return; }
      var lim = L[FULL[brush.b]], same = e && e.t === brush.b ? 1 : 0;
      if (count(brush.b) - same >= lim) { if (down && !down.told) { down.told = 1; BB.toast('That is the most that fits: ' + lim + '.'); } return; }
      if (e) d.ents.splice(i, 1);
      if (solid[d.tiles[y][x]] && !(brush.b === 'pest' && FLY[brush.v])) put(x, y, '.');
      var n = { t: brush.b, x: x, y: y };
      if (brush.b === 'npc') {
        var c = {}; d.ents.forEach(function (q) { if (q.t === 'item') c[q.k] = (c[q.k] || 0) + 1; });
        var k = Object.keys(c).sort(function (a, b2) { return c[b2] - c[a]; })[0] || FOODS[0];
        n.style = brush.v; n.name = o.styles.filter(function (s) { return s.key === brush.v; })[0].name; n.wants = k; n.count = Math.min(5, Math.max(1, Math.ceil((c[k] || 1) / 2))); n.gift = null; n.gift_count = 0; n.say = ''; n.thanks = '';
      } else { n.k = brush.v; if (brush.b === 'nest') { n.r = 3; d.goals.nests = true; } }
      d.ents.push(n); if (n.t === 'npc') { sel = d.ents.length - 1; d.goals.errands = true; }
      if (n.t === 'item' && o.items[n.k].cat === 'meat' && d.goals.all == null) d.goals.all = true;
    }
    function cell(ev) { var r = cv.getBoundingClientRect(), x = Math.floor((ev.clientX - r.left) / r.width * d.w), y = Math.floor((ev.clientY - r.top) / r.height * d.h); return x >= 0 && y >= 0 && x < d.w && y < d.h ? { x: x, y: y } : null; }
    cv.addEventListener('pointerdown', function (ev) {
      var c = cell(ev); if (!c || down) return; ev.preventDefault(); try { cv.setPointerCapture(ev.pointerId); } catch (e) {}
      var i = at(c.x, c.y);
      if (tool === 'draw' && i >= 0 && d.ents[i].t === 'npc' && brush.b !== 'tile' && !(brush.b === 'npc' && brush.v !== d.ents[i].style)) { sel = i; goals(); render(); return; }
      snap(); down = { id: ev.pointerId, x: c.x, y: c.y, i: i };
      if (tool === 'move') { sel = i; down.i = i; } else paint(c.x, c.y);
      render();
    });
    cv.addEventListener('pointermove', function (ev) {
      if (!down || ev.pointerId !== down.id) return; var c = cell(ev); if (!c || (c.x === down.x && c.y === down.y)) return;
      var x0 = down.x, y0 = down.y, n = Math.max(Math.abs(c.x - x0), Math.abs(c.y - y0)); down.x = c.x; down.y = c.y;
      if (tool === 'move') { var e = d.ents[down.i]; if (e && at(c.x, c.y) < 0 && c.x && c.y && c.x < d.w - 1 && c.y < d.h - 1) { e.x = c.x; e.y = c.y; } }
      else if (tool === 'rub' || brush.b === 'tile' || brush.b === 'item' || brush.b === 'pickup') for (var k = 1; k <= n; k++) paint(Math.round(x0 + (c.x - x0) * k / n), Math.round(y0 + (c.y - y0) * k / n));
      render();
    });
    function up(ev) { if (!down || ev.pointerId !== down.id) return; down = null; if (undo.length && undo[undo.length - 1] === JSON.stringify(d)) undo.pop(); done(); panels(); render(); }
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);

    function render() {
      if (!alive) return;
      z = Math.max(12, Math.min(46, Math.floor(Math.min(wrap.clientWidth / d.w, Math.max(260, window.innerHeight * 0.58) / d.h))));
      var r = Math.min(2, window.devicePixelRatio || 1), th = Art.theme(theme); cv.width = d.w * z * r; cv.height = d.h * z * r; cv.style.width = d.w * z + 'px'; cv.style.height = d.h * z + 'px';
      ctx.setTransform(r, 0, 0, r, 0, 0); ctx.fillStyle = th.bg; ctx.fillRect(0, 0, d.w * z, d.h * z);
      for (var y = 0; y < d.h; y++) for (var x = 0; x < d.w; x++) Art.drawTile(ctx, th, d.tiles, x, y, x * z, y * z, z + 0.5, 0.3);
      ctx.strokeStyle = 'rgba(61,36,22,.16)'; ctx.lineWidth = 1; ctx.beginPath();
      for (x = 1; x < d.w; x++) { ctx.moveTo(x * z + 0.5, 0); ctx.lineTo(x * z + 0.5, d.h * z); } for (y = 1; y < d.h; y++) { ctx.moveTo(0, y * z + 0.5); ctx.lineTo(d.w * z, y * z + 0.5); } ctx.stroke();
      d.ents.forEach(function (e, i) {
        draw1(ctx, e, (e.x + 0.5) * z, (e.y + 0.5) * z, z);
        if (e.t === 'npc') { ctx.font = '700 ' + Math.max(11, z * 0.34) + 'px Fredoka, sans-serif'; ctx.textAlign = 'center'; ctx.lineWidth = 3; ctx.strokeStyle = '#3d2416'; ctx.fillStyle = '#fff'; var t = ((o.items[e.wants] || {}).emoji || '?') + '×' + e.count; ctx.strokeText(t, (e.x + 0.5) * z, e.y * z + 1); ctx.fillText(t, (e.x + 0.5) * z, e.y * z + 1); }
        if (i === sel) { ctx.strokeStyle = '#3d2416'; ctx.lineWidth = 3; ctx.setLineDash([5, 3]); ctx.strokeRect(e.x * z + 1.5, e.y * z + 1.5, z - 3, z - 3); ctx.setLineDash([]); }
      });
    }
    window.addEventListener('resize', render); panels(); render();
    return {
      json: function () { return JSON.stringify(out()); }, problems: function () { return JSON.stringify(problems()); },
      theme: function (k) { theme = k; panels(); render(); },
      destroy: function () { alive = false; window.removeEventListener('resize', render); el.innerHTML = ''; }
    };
  };
})();
