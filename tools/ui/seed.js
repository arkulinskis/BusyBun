/* For screenshots of member pages (ND check): a fresh account that has already played. Its game is put in this browser's
   store before signing up, the way offline play is, so the first sync adds it to the account. Resolves to window.SEED. */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 40000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  try {
    await until(() => window.UI_READY && window.BBStore, 'the app');
    const mail = 'shots' + Date.now() + Math.random().toString(36).slice(2, 6) + '@example.com';
    const levels = {};
    ['kitchen', 'market', 'dimsum'].forEach((w, k) => [1, 2, 3].forEach((n) => { if (k < 2 || n < 3) levels[w + '-' + n] = { stars: [true, n !== 2, k === 0], best: 31.4 + n * 6 + k * 9, chop: false, clears: 2 }; }));
    window.BBStore.set('acct:u:' + mail, JSON.stringify({ progress: { v: 1, coins: 240, levels: levels, hats: ['none', 'party'], hat: 'party', pantry: { egg: 3, scallion: 4 }, seen: { egg: 3, scallion: 4 }, stats: { runs: 14, pests: 40 } } }));
    location.hash = '#auth';
    await until(() => $('.g-auth input[type=email]') && $$('.g-auth input').length >= 3, 'sign-up');
    const inputs = $$('.g-auth input').filter((i) => i.offsetParent && /text|email|password/.test(i.type));
    type(inputs.find((i) => i.type === 'text'), 'Captain Dumpling');
    type(inputs.find((i) => i.type === 'email'), mail);
    type(inputs.find((i) => i.type === 'password'), 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.g-auth input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.g-auth .anvil-role-block button').find((b) => b.offsetParent && /Create/.test(b.textContent)).click();
    await until(() => !$('.g-auth') && /^#journey/.test(location.hash) && window.UI_READY && /Captain/.test(document.body.textContent), 'the journey after sign-up', 60000);
    await sleep(800);
    window.SEED = { home: location.hash };
    return window.SEED;
  } catch (e) {
    return { error: String((e && e.message) || e) + ' | ' + location.hash + ' | ' + (($('.g-auth .anvil-role-bb-err') || {}).textContent || '') };
  }
})();
