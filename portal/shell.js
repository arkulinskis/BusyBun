/* shell.js: Busy Bun without a server, for game portals. The map, the hat stand, the cards and the small rules (stars, coins,
   unlocking, Grandma's help) around the same engine as busybun.com. window.WORLD (levels.js) is written by tools/portal.py.
   A new player starts inside level 1. Everything is saved through BB.Portal (the portal's save, else this browser). */
(function () {
  'use strict';
  var BB = window.BB, Art = BB.Art, P = BB.Portal, W = window.WORLD, KEY = 'busybun.save.v1';
  var app = document.getElementById('app'), esc = BB.esc, stage = null, save = null, shown = null;
  var LEVELS = []; W.worlds.forEach(function (w, wi) { w.levels.forEach(function (l, i) { LEVELS.push({ l: l, w: w, wi: wi, i: i, n: LEVELS.length }); }); });
  function em(e) { return '<span class="bb-emoji" aria-hidden="true">' + e + '</span>'; }
  function btn(a, text, cls) { return '<button type="button" class="bb-btn ' + (cls || '') + '" data-a="' + a + '">' + text + '</button>'; }

  // ---------------------------------------------------------------- the save
  function fresh() { return { v: 1, levels: {}, coins: 0, hats: ['none'], hat: 'none', skips: [], fails: {} }; }
  function load() {
    var s = null; try { s = JSON.parse(P.load(KEY) || 'null'); } catch (e) { s = null; }
    var f = fresh(); if (s && typeof s === 'object') Object.keys(f).forEach(function (k) { if (s[k] != null && typeof s[k] === typeof f[k] && Array.isArray(s[k]) === Array.isArray(f[k])) f[k] = s[k]; });
    return f;
  }
  function keep() { P.save(KEY, JSON.stringify(save)); }
  function rec(k) { return save.levels[k] || { stars: [0, 0, 0], best: null }; }
  function won(k) { return !!rec(k).stars[0]; }
  function open(n) { return n === 0 || won(LEVELS[n].l.key) || won(LEVELS[n - 1].l.key) || save.skips.indexOf(LEVELS[n - 1].l.key) >= 0; }
  function free(w) { return w.levels.every(function (l) { return won(l.key); }); }
  function perks() { return W.perks.filter(function (p, i) { return W.worlds[i] && free(W.worlds[i]); }); }   // a freed world = a dish from Grandma = a perk
  function starsOf(k) { return rec(k).stars.filter(Boolean).length; }
  function next() { for (var i = 0; i < LEVELS.length; i++) if (open(i) && !won(LEVELS[i].l.key) && save.skips.indexOf(LEVELS[i].l.key) < 0) return i; return Math.min(LEVELS.length - 1, 0); }

  // ---------------------------------------------------------------- cards (menus over the game or the map)
  function card(html, acts, esckey) {
    if (shown) shown.close();
    var m = shown = BB.modal('<div class="pt-c">' + html + '</div>', { noClose: true });
    function key(e) { if (e.key === 'Escape' && esckey) { e.preventDefault(); e.stopImmediatePropagation(); pick(esckey); } }
    function pick(a) { if (!acts[a]) return; if (acts[a](m.el) !== 'stay') close(); }
    function close() { if (shown === m) shown = null; window.removeEventListener('keydown', key, true); shut(); }
    var shut = m.close; m.close = close;
    window.addEventListener('keydown', key, true);
    m.el.addEventListener('click', function (e) { var a = e.target.closest('[data-a]'); if (a && !a.disabled) { BB.Sound.play('click'); pick(a.dataset.a); } });
    var f = m.el.querySelector('.bb-btn'); if (f) f.focus({ preventScroll: true });
    return m;
  }

  // ---------------------------------------------------------------- playing
  function goals(d) {
    var g = d.goals || {}, out = [], ents = d.ents, n = function (t) { return ents.filter(function (e) { return e.t === t; }).length; };
    if (g.meat) out.push('collect ' + g.meat + ' meat'); if (g.errands && n('npc')) out.push('help ' + ents.filter(function (e) { return e.t === 'npc'; }).map(function (e) { return e.name; }).join(' and '));
    if (g.nests && n('nest')) out.push('smash ' + n('nest') + ' nest' + (n('nest') > 1 ? 's' : ''));
    if (ents.some(function (e) { return e.t === 'pest' && (e.k === 'king' || e.k === 'queen'); })) out.push('beat the boss');
    out.push('hop into the steamer');
    var s = out.join(', ').replace(/, ([^,]*)$/, ' and $1'); return s.charAt(0).toUpperCase() + s.slice(1) + '.';
  }
  function howTo() {
    var c = BB.controls();
    return !BB.isTouch() ? 'Arrow keys or WASD to roll. Space to dash.' : c.mode === 'thumb' ? 'Drag anywhere to roll. Tap or flick to dash.' : 'Drag on the ' + (c.hand === 'left' ? 'right' : 'left') + ' side to roll. Tap DASH to bonk pests.';
  }
  function play(n, how) {
    how = how || {}; leave();
    var L = LEVELS[n], ps = perks(), opts = { level: L.l.data, theme: L.w.theme, items: W.items, perks: ps, hat: save.hat, hint: n === 0 ? [howTo(), goals(L.l.data)] : ['Level ' + (L.i + 1) + ': ' + L.l.name, goals(L.l.data)] };
    if (how.help) opts.assist = true; if (how.calm) opts.slow = W.calm; if (how.heart) opts.hearts = (ps.indexOf('hearty') >= 0 ? 4 : 3) + 1;
    app.innerHTML = '<div class="g-playpage"><div class="g-stage"></div></div>';
    stage = BB.mountStage(app.querySelector('.g-stage'), opts, function (name, text) {
      var d = JSON.parse(text || '{}');
      if (name === 'pause') pause(n, how); else if (name === 'lose') lost(n, d); else if (name === 'win') win(n, d);
    });
    BB.Sound.startMusic(L.w.theme); stage.start();
  }
  function leave() { if (stage) { stage.destroy(); stage = null; } }
  function sounds(root) {
    var on = function (a, t) { var b = root.querySelector('[data-a="' + a + '"]'); if (b) b.innerHTML = t; };
    on('sfx', BB.Sound.sfxOn ? '🔊 Sounds on' : '🔇 Sounds off'); on('music', BB.Sound.musicOn ? '🎵 Music on' : '🎵 Music off');
    var c = BB.controls(); on('thumb', c.mode === 'thumb' ? '👍 One thumb' : '🙌 Two thumbs'); on('hand', c.hand === 'left' ? '🫲 Left-handed' : '🫱 Right-handed');
  }
  var SWITCH = {
    sfx: function (r) { BB.Sound.setSfx(!BB.Sound.sfxOn); sounds(r); return 'stay'; }, music: function (r) { BB.Sound.setMusic(!BB.Sound.musicOn); sounds(r); return 'stay'; },
    thumb: function (r) { var c = BB.controls(); BB.setControls(c.mode === 'thumb' ? 'two' : 'thumb', c.hand); sounds(r); return 'stay'; },
    hand: function (r) { var c = BB.controls(); BB.setControls(c.mode, c.hand === 'left' ? 'right' : 'left'); sounds(r); return 'stay'; }
  };
  function switches() { return '<div class="pt-row">' + btn('sfx', '', 'small cream') + btn('music', '', 'small cream') + (BB.isTouch() ? btn('thumb', '', 'small cream') + btn('hand', '', 'small cream') : '') + '</div>'; }
  function pause(n, how) {
    if (shown || !stage) return;
    stage.pause(); var c0 = JSON.stringify(BB.controls());
    var m = card('<h2>Paused</h2><p>' + esc(LEVELS[n].l.name) + '</p><p>' + esc(goals(LEVELS[n].l.data)) + '</p><div class="pt-stack">' + btn('go', '▶ Resume', 'red') + btn('again', '↻ Restart') + btn('map', '🗺️ Map', 'cream') + '</div>' + switches(), Object.assign({
      go: function () { if (JSON.stringify(BB.controls()) !== c0) stage.controls(); stage.resume(); }, again: function () { play(n, how); }, map: function () { map(LEVELS[n].wi); }
    }, SWITCH), 'go'); sounds(m.el);
  }
  function between(then) { P['break']().then(then); }   // only on the way from one played level to the next

  function lost(n, d) {
    var k = LEVELS[n].l.key, f = save.fails[k] = (save.fails[k] || 0) + 1; keep(); BB.Sound.play('fail');
    var who = d.by === 'stove' ? 'A hot stove got you.' : (/^[aeiou]/.test(W.pests[d.by] || '') ? 'An ' : 'A ') + (W.pests[d.by] || 'pest') + ' got you.', help = f >= 3;
    // Trying again is always there, first and as big as the optional ad. Grandma's help and skipping are free.
    var main = P.canReward ? '<div class="pt-pair">' + btn('again', '↻ Try again', 'red') + btn('ad', '🎬 Watch an ad for 1 extra heart (optional)', 'cream') + '</div>' : '<div class="pt-stack">' + btn('again', '↻ Try again', 'red') + '</div>';
    card('<h2>Squished!</h2><p>' + esc(who) + ' Every bun gets back up.</p><p>💡 ' + esc(W.tips[d.by] || W.tips['']) + '</p>' + main + '<div class="pt-row">' + (f >= 2 ? btn('help', "🧓 Grandma's help: +1 heart and a shield", 'small jade') : '') +
      (help ? btn('calm', '🐌 Calmer pests', 'small jade') + (won(k) ? '' : btn('skip', '⏭ Skip this level', 'small cream')) : '') + btn('map', '🗺️ Map', 'small cream') + '</div>', {
      again: function () { play(n); }, help: function () { play(n, { help: true }); }, calm: function () { play(n, { calm: true, help: true }); },
      skip: function () { save.skips.push(k); keep(); if (LEVELS[n + 1]) play(n + 1); else map(); }, map: function () { map(LEVELS[n].wi); },
      ad: function () { P.reward().then(function (ok) { if (!ok) BB.toast('No ad this time, no problem.'); play(n, ok ? { heart: true } : {}); }); }
    });
  }

  function win(n, d) {
    var L = LEVELS[n], k = L.l.key, r = d.result, old = rec(k), C = W.coins, was = free(L.w), hearts = perks();
    var got = [1, d.found >= d.totalItems ? 1 : 0, r.time <= L.l.data.par ? 1 : 0], first = !old.stars[0], fresh = got.filter(function (s, i) { return s && !old.stars[i]; }).length;
    var coins = (r.coins || 0) + Math.min(150, r.pests || 0) * C.pest * (hearts.indexOf('lucky') >= 0 ? 2 : 1) + (r.crates || 0) * C.crate + (r.errands || []).length * C.errand + (r.nests || 0) * C.nest + (r.kings || 0) * C.boss + fresh * C.star + (first ? C.first_clear : 0);
    if (hearts.indexOf('rich') >= 0) coins += Math.floor(coins / 2);
    var best = old.best == null || r.time < old.best;
    save.levels[k] = { stars: got.map(function (s, i) { return s || old.stars[i] ? 1 : 0; }), best: best ? Math.round(r.time * 100) / 100 : old.best };
    save.coins += coins; delete save.fails[k]; save.skips = save.skips.filter(function (x) { return x !== k; }); keep(); BB.Sound.play('win');
    var line = '';
    if (!was && free(L.w)) {
      P.happy(); BB.Sound.play('clear');
      var p = W.perks[L.wi]; line = '<p class="g-banner free">🏮 ' + esc(L.w.name) + ' is free!' + (p ? ' Grandma cooked you a treat: ' + esc(W.perkText[p]) : '') + '</p>';
    }
    var more = n + 1 < LEVELS.length && open(n + 1);
    var m = card('<div class="g-res"><h2>' + (first ? 'Order up! 🥟' : 'Delicious! 🥟') + '</h2><div class="g-stars">' + ['Finished!', 'All ingredients (' + d.found + '/' + d.totalItems + ')', 'Under ' + BB.fmtTime(L.l.data.par)].map(function (t) { return '<div class="g-star"><div class="s" aria-hidden="true">★</div><small>' + t + '</small></div>'; }).join('') + '</div><p>⏱ ' + BB.fmtTime(r.time) + (best && !first ? ' New best!' : ' · Best ' + BB.fmtTime(save.levels[k].best)) + '</p><div class="coins">+' + coins + ' 🪙</div>' + line + '</div><div class="pt-row">' + (more ? btn('next', 'Next level ▶', 'big red') : '') + btn('again', '↻ Replay') + btn('map', '🗺️ Map', 'cream') + '</div>', {
      next: function () { between(function () { play(n + 1); }); }, again: function () { play(n); }, map: function () { map(LEVELS[Math.min(n + 1, LEVELS.length - 1)].wi); }
    });
    m.el.querySelectorAll('.g-star').forEach(function (s, i) { if (got[i]) setTimeout(function () { s.classList.add('on'); BB.Sound.play('star'); }, 300 + i * 320); });
  }

  // ---------------------------------------------------------------- the map and the hat stand
  function map(wi) {
    leave(); BB.Sound.startMusic('menu');
    var nx = next(), sum = LEVELS.reduce(function (a, x) { return a + starsOf(x.l.key); }, 0); if (wi == null) wi = LEVELS[nx].wi;
    var w = W.worlds[wi];
    app.innerHTML = '<div class="pt-map"><div class="pt-in"><header class="pt-top"><h1>Busy Bun</h1><span class="bb-pill">' + em('🪙') + save.coins + '</span><span class="bb-pill">' + em('⭐') + sum + '/' + LEVELS.length * 3 + '</span>' + btn('hats', '🎩 Hats', 'small') + btn('set', '⚙️ Settings', 'small cream') + '</header>' +
      '<div class="g-continue"><div class="pv"></div><div class="tx"><small>Next up</small><b>' + esc(LEVELS[nx].l.name) + '</b><span class="w">' + em(LEVELS[nx].w.emoji) + ' ' + esc(LEVELS[nx].w.name) + '</span></div>' + btn('play', '▶ Play', 'red') + '</div>' +
      '<div class="g-worlds pt-worlds">' + W.worlds.map(function (x, i) {
        var done = x.levels.filter(function (l) { return won(l.key); }).length, first = LEVELS.filter(function (q) { return q.wi === i; })[0].n;
        return '<button type="button" class="g-world th-' + x.theme + (x.dark ? ' dark' : '') + (i === wi ? ' sel' : '') + (done === x.levels.length ? ' free' : '') + (open(first) ? '' : ' locked') + '" data-w="' + i + '"><span class="n">' + (i + 1) + '</span><span class="em bb-emoji">' + x.emoji + '</span><b>' + esc(x.name) + '</b><small>' + done + '/' + x.levels.length + '</small></button>';
      }).join('') + '</div>' +
      '<section class="g-terr th-' + w.theme + '"><div class="g-terr-head"><div class="em bb-emoji">' + w.emoji + '</div><div class="tx"><h2>' + esc(w.name) + '</h2><p>' + esc(w.blurb) + '</p></div></div><div class="g-road"><svg preserveAspectRatio="none" aria-hidden="true"></svg>' +
      LEVELS.filter(function (x) { return x.wi === wi; }).map(function (x) {
        var k = x.l.key, s = starsOf(k), o = open(x.n);
        return '<div class="g-node ' + (!o ? 'locked' : s === 3 ? 'perfect' : won(k) ? 'done' : '') + (x.n === nx ? ' next' : '') + '"><button type="button" data-l="' + x.n + '"' + (o ? '' : ' disabled') + ' aria-label="Level ' + (x.i + 1) + ': ' + esc(x.l.name) + '">' + (o ? x.i + 1 : '🔒') + '</button><div class="nm">' + esc(x.l.name) + '</div><div class="st">' + [0, 1, 2].map(function (i) { return rec(k).stars[i] ? '<span class="on">★</span>' : '<span>☆</span>'; }).join('') + '</div></div>';
      }).join('') + '</div></section></div></div>';
    app.querySelector('.g-continue .pv').appendChild(Art.bunPortrait(68, save.hat, {}));
    BB.layoutRoad(app.querySelector('.g-road'));
    app.onclick = function (e) {
      var t = e.target.closest('[data-w],[data-l],[data-a]'); if (!t || t.disabled || stage) return;
      if (t.dataset.w) map(+t.dataset.w); else if (t.dataset.l) play(+t.dataset.l); else if (t.dataset.a === 'play') play(nx); else if (t.dataset.a === 'hats') hats(); else if (t.dataset.a === 'set') settings();
    };
  }
  function settings() {
    var m = card('<h2>Settings</h2>' + switches() + '<p>' + esc(howTo()) + '</p><p>Bonk pests with a dash, fill your bun, help the neighbours and hop into the steamer.</p><p class="bb-muted">Your game is saved for this browser. Busy Bun collects nothing about you.</p><div class="pt-stack">' + btn('ok', 'Done', 'red') + '</div>', Object.assign({ ok: function () {} }, SWITCH), 'ok');
    sounds(m.el);
  }
  function hats() {
    var m = card('<h2>Hat stand</h2><p>' + em('🪙') + ' ' + save.coins + '</p><div class="g-grid">' + W.hats.map(function (h) {
      var own = save.hats.indexOf(h.key) >= 0, on = save.hat === h.key;
      return '<div class="g-it g-hat still' + (on ? ' wearing' : '') + '"><div class="pv" data-pv="' + h.key + '"></div><b>' + esc(h.name) + '</b><div class="g-it-act"><button type="button" class="bb-btn small ' + (own ? 'green' : '') + '" data-a="hat" data-h="' + h.key + '"' + (on || (!own && save.coins < h.price) ? ' disabled' : '') + '>' + (on ? 'Wearing' : own ? 'Wear' : h.price + ' 🪙') + '</button></div></div>';
    }).join('') + '</div><div class="pt-stack">' + btn('ok', 'Done', 'red') + '</div>', { ok: function () { map(); } }, 'ok');
    m.el.querySelectorAll('[data-pv]').forEach(function (d) { d.appendChild(Art.bunPortrait(84, d.dataset.pv, {})); });
    m.el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-h]'); if (!b || b.disabled) return;
      var h = W.hats.filter(function (x) { return x.key === b.dataset.h; })[0];
      if (save.hats.indexOf(h.key) < 0) { if (save.coins < h.price) return; save.coins -= h.price; save.hats.push(h.key); BB.Sound.play('unlock'); }
      save.hat = h.key; keep(); hats();
    });
  }

  // ---------------------------------------------------------------- start
  // The page never scrolls under the arrow keys or the space bar.
  window.addEventListener('keydown', function (e) { if (/^(Arrow|Page| |Home|End)/.test(e.key) && !e.target.closest('button, .pt-map, .bb-modal')) e.preventDefault(); });
  window.addEventListener('resize', function () { var r = app.querySelector('.g-road'); if (r) BB.layoutRoad(r); });
  document.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  P.ready.then(function () {
    save = load();
    document.getElementById('load').hidden = true; app.hidden = false; P.loaded();
    if (Object.keys(save.levels).length) map(); else play(0);
  });
})();
