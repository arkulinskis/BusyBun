/* adapter.js: BB.Portal for game portals. One small interface, the same as the do-nothing one in bb-stage.js:
     start() stop()   the bun is being played / isn't (pause, menus, results); never sent twice in a row, and the first
                      start waits for the player's first key, click or touch
     happy()          a happy moment (a world set free); CrazyGames only
     break()          a natural pause between two levels: resolves when the game may go on, ad or no ad
     reward()         the player asked for an optional ad: resolves true only when it was watched to the end
     save(k, text) load(k)   the player's save
   window.PORTAL = {name: 'local' | 'crazygames' | 'poki', ads: true/false} is written by tools/portal.py. */
(function () {
  'use strict';
  var BB = window.BB, cfg = window.PORTAL || { name: 'local', ads: true }, S = BB.Sound;
  var sdk = null, sent = false, want = false, touched = false, busy = false, adMute = false, siteMute = false;

  // ---- sound: muted while an ad plays, or when the portal's own sound switch is off
  function volume() { if (S.master) S.master.gain.value = adMute || siteMute ? 0 : 0.5; }
  var init = S.init; S.init = function () { var c = init(); volume(); return c; };

  // ---- a laptop with a touch screen is still a laptop: fingers only count when they are the main pointer
  var coarse = !!(window.matchMedia && matchMedia('(pointer: coarse)').matches), device = '';
  BB.isTouch = function () { return device ? device !== 'desktop' : coarse; };

  function quiet(fn) { try { return fn(); } catch (e) { console.warn('portal: ' + e); } }
  function tell() {
    if (!sdk || busy || !touched || sent === want) return;
    sent = want; quiet(function () { if (want) sdk.start(); else sdk.stop(); });
  }
  ['pointerdown', 'keydown', 'touchstart'].forEach(function (n) { window.addEventListener(n, function () { if (!touched) { touched = true; tell(); } }, { capture: true, passive: true }); });

  function ad(kind) {   // nothing under the ad gets a click or a key until it is over
    if (!sdk || !cfg.ads || busy) return Promise.resolve(false);
    busy = true;
    var wall = document.createElement('div'); wall.className = 'pt-break'; document.body.appendChild(wall);
    function key(e) { e.stopPropagation(); e.preventDefault(); }
    window.addEventListener('keydown', key, true); adMute = true; volume();
    var hold = new Promise(function (r) { setTimeout(function () { r(false); }, 90000); });  // an ad that never answers can't lock the game
    return Promise.race([hold, Promise.resolve(quiet(function () { return sdk[kind](); })).catch(function () { return false; })]).then(function (ok) {
      window.removeEventListener('keydown', key, true); wall.remove(); adMute = false; busy = false; volume(); tell(); return ok === true;
    });
  }

  var P = BB.Portal = {
    name: cfg.name, canReward: false,
    start: function () { want = true; tell(); },
    stop: function () { want = false; tell(); },
    happy: function () { if (sdk && sdk.happy) quiet(sdk.happy); },
    'break': function () { return ad('mid').then(function () {}); },
    reward: function () { return ad('reward'); },
    save: function (k, v) { return quiet(function () { if (sdk && sdk.save) sdk.save(k, v); else localStorage.setItem(k, v); return true; }) || false; },
    load: function (k) { var v = quiet(function () { return sdk && sdk.load ? sdk.load(k) : localStorage.getItem(k); }); return v == null ? null : v; },
    loaded: function () { if (sdk && sdk.loaded) quiet(sdk.loaded); },
    ready: null
  };

  function soon(p, ms) { return Promise.race([p, new Promise(function (r, no) { setTimeout(function () { no(new Error('no answer')); }, ms); })]); }
  var KINDS = {
    crazygames: function () {
      var C = window.CrazyGames && window.CrazyGames.SDK;
      if (!C) return Promise.reject(new Error('the SDK is not here'));
      return soon(C.init(), 4000).then(function () {
        if (C.environment === 'disabled') throw new Error('not on CrazyGames');
        quiet(function () { device = (C.user.systemInfo.device || {}).type || ''; });
        quiet(function () { siteMute = !!C.game.settings.muteAudio; C.game.addSettingsChangeListener(function (s) { siteMute = !!s.muteAudio; volume(); }); });
        quiet(function () { C.game.loadingStart(); });
        function show(kind) { return new Promise(function (r) { C.ad.requestAd(kind, { adStarted: function () { adMute = true; volume(); }, adFinished: function () { r(true); }, adError: function () { r(false); } }); }); }
        return { start: function () { C.game.gameplayStart(); }, stop: function () { C.game.gameplayStop(); }, happy: function () { C.game.happytime(); },
          loaded: function () { C.game.loadingStop(); }, mid: function () { return show('midgame'); }, reward: function () { return show('rewarded'); },
          save: function (k, v) { C.data.setItem(k, v); }, load: function (k) { return C.data.getItem(k); } };
      });
    },
    poki: function () {
      var K = window.PokiSDK;
      if (!K) return Promise.reject(new Error('the SDK is not here'));
      return soon(K.init(), 4000).then(function () {
        return { start: function () { K.gameplayStart(); }, stop: function () { K.gameplayStop(); }, loaded: function () { K.gameLoadingFinished(); },
          mid: function () { return K.commercialBreak(); }, reward: function () { return K.rewardedBreak().then(function (ok) { return ok === true; }); } };
      });
    },
    // The stand-in: a black card instead of an ad, and a list of every call (window.PORTAL_LOG) to check the rules with.
    local: function () {
      var log = window.PORTAL_LOG = [];
      function show(text) { return new Promise(function (r) { var d = document.createElement('div'); d.className = 'pt-stand'; d.textContent = text; document.body.appendChild(d); setTimeout(function () { d.remove(); r(true); }, 900); }); }
      return Promise.resolve({ start: function () { log.push('start'); }, stop: function () { log.push('stop'); }, happy: function () { log.push('happy'); }, loaded: function () { log.push('loaded'); },
        mid: function () { log.push('break'); return show('Stand-in for an ad'); }, reward: function () { log.push('reward'); return show('Stand-in for a rewarded ad'); } });
    }
  };
  // Without the portal (ad blocker, a copy on a disk, a slow network) the game simply plays, with no ads and no reward button.
  P.ready = (KINDS[cfg.name] || KINDS.local)().then(function (s) { sdk = s; P.canReward = !!cfg.ads; }, function (e) { console.warn('portal: ' + e.message); });
})();
