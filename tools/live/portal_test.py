"""Plays the portal builds in headless Chrome: python tools/live/portal_test.py [outdir]
The local build against the stand-in, and the CrazyGames and Poki builds against small copies of their SDKs' calls (written
from the public docs; this is not the real portal). Checks: straight into level 1, no request leaves the folder, start/stop
never twice in a row, silence and a locked game during an ad, the reward heart, saving, and playing on with a blocked SDK."""
import functools
import http.server
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()).resolve()
subprocess.run([sys.executable, str(ROOT / "tools" / "portal.py")], check=True)
BUILD = ROOT / "portal" / "build"
STUBS = {
    "crazygames-full": """window.LOG=[];(function(){var d={};function l(x){return function(){LOG.push(x)}}
window.CrazyGames={SDK:{init:function(){return Promise.resolve()},environment:'crazygames',user:{systemInfo:{device:{type:'desktop'}}},
game:{settings:{muteAudio:false},addSettingsChangeListener:function(f){window.CGS=f},gameplayStart:l('start'),gameplayStop:l('stop'),happytime:l('happy'),loadingStart:l('loading'),loadingStop:l('loaded')},
ad:{requestAd:function(k,c){LOG.push(k);setTimeout(function(){c.adStarted();LOG.push('gain'+BB.Sound.master.gain.value);setTimeout(c.adFinished,300)},50)}},
data:{getItem:function(k){return k in d?d[k]:null},setItem:function(k,v){d[k]=v;LOG.saved=1}}}}})();""",
    "poki": """window.LOG=[];window.PokiSDK={init:function(){return Promise.resolve()},gameLoadingFinished:function(){LOG.push('loaded')},gameplayStart:function(){LOG.push('start')},gameplayStop:function(){LOG.push('stop')},
commercialBreak:function(){LOG.push('midgame');return new Promise(function(r){setTimeout(function(){LOG.push('gain'+BB.Sound.master.gain.value);r()},300)})},rewardedBreak:function(){LOG.push('rewarded');return new Promise(function(r){setTimeout(function(){r(true)},300)})}};""",
}
for name, js in STUBS.items():
    page = BUILD / name / "index.html"
    (OUT / name).mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copytree(BUILD / name, OUT / name, dirs_exist_ok=True)
    (OUT / name / "stub.js").write_text(js, encoding="utf-8")
    (OUT / name / "index.html").write_text(re.sub(r'src="https://[^"]+"', 'src="stub.js"', page.read_text(encoding="utf-8")), encoding="utf-8")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(folder):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d/" % s.server_port


bad = []


def drive(name, folder, steps, env=None):
    import os
    f = OUT / (name + ".json")
    f.write_text(json.dumps(steps), encoding="utf-8")
    p = subprocess.run(["node", str(ROOT / "tools/live/drive.mjs"), serve(folder), str(f), str(OUT / ("o-" + name))], capture_output=True,
                       text=True, encoding="utf-8", timeout=300, env=dict(os.environ, **(env or {})))
    got = [json.loads(x[7:]) for x in p.stdout.splitlines() if x.startswith("[eval] ")]
    for x in p.stdout.splitlines():
        if "EXCEPTION" in x or "TIMEOUT" in x or "[console.error" in x:
            bad.append("%s: %s" % (name, x[:300]))
    return got


def ok(cond, text):
    print(("ok   " if cond else "FAIL ") + text)
    if not cond:
        bad.append(text)


HOOK = "(function(){var G=BB.Game;BB.Game=function(c,o){var g=G(c,o);window.__o=o;window.__g=g;return g};return 1})()"
KEYS = "['keydown','keyup'].forEach(function(t){document.body.dispatchEvent(new KeyboardEvent(t,{code:'ArrowRight',key:'ArrowRight',bubbles:true}))});1"
CLICK = "document.querySelector('[data-a=\"%s\"]').click();1"
WIN = "__o.onEvent('win',{result:{time:%s,picked:{},errands:[0],nests:0,kings:0,coins:9,pests:0,crates:0,damage:0},found:6,totalItems:6});1"
LOSE = "__o.onEvent('lose',{by:'ant'});1"
PLAYING = {"waitFor": "document.querySelector('.g-hearts')&&document.getElementById('load').hidden"}
OUTSIDE = "performance.getEntriesByType('resource').filter(function(r){return r.name.indexOf(location.origin)!==0}).length"


def round_trip(log):
    return [PLAYING, {"eval": HOOK}, {"wait": 500}, {"eval": "%s.join()" % log}, {"eval": KEYS}, {"wait": 200}, {"eval": "%s.join()" % log},
            {"eval": "window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape',key:'Escape'}));1"}, {"wait": 300}, {"shot": "pause"}, {"eval": CLICK % "again"}, {"wait": 300},
            {"eval": LOSE}, {"wait": 300}, {"shot": "lose"}, {"eval": "!!document.querySelector('[data-a=ad]')"}, {"eval": "document.querySelector('[data-a=ad]')?(document.querySelector('[data-a=ad]').click(),1):(document.querySelector('[data-a=again]').click(),0)"}, {"wait": 1600},
            {"eval": "document.querySelectorAll('.g-hearts span').length"}, {"eval": WIN % 20}, {"wait": 1600}, {"shot": "win"}, {"eval": CLICK % "next"}, {"wait": 60}, {"eval": "!!document.querySelector('.pt-break')"}, {"wait": 1700},
            {"eval": "%s.join()" % log}, {"eval": "window.__g.debug().player.x>0"}, {"eval": OUTSIDE}]


g = drive("local", BUILD / "local", round_trip("PORTAL_LOG") + [{"eval": "BB.Portal.load('busybun.save.v1')"}, {"eval": "location.reload();1"}, {"wait": 1500}, {"waitFor": "document.querySelector('.pt-map')"},
                                                              {"shot": "map"}, {"eval": CLICK % "hats"}, {"wait": 300}, {"shot": "hats"}])
print(g)
ok(g[1] == "loaded", "nothing says 'playing' before the first key: " + str(g[1]))
ok(g[3] == "loaded,start", "the first key starts it")
ok(g[7] is True and g[9] == 4, "the optional ad gives one extra heart (3 -> %s)" % g[9])
ok(g[12] is True, "the game is covered during a break")
seq = [x for x in g[13].split(",") if x in ("start", "stop")]
ok(all(a != b for a, b in zip(seq, seq[1:])), "start and stop never twice in a row: " + g[13])
ok(g[15] == 0, "no request leaves the folder")
ok('"kitchen-1"' in (g[16] or ""), "the win is saved, and a returning player starts on the map")
for name in STUBS:
    g = drive(name, OUT / name, round_trip("LOG"))
    print(name, g[13])
    ok("rewarded" in g[13] and "midgame" in g[13] and "gain0" in g[13] and g[9] == 4, name + ": ad between levels in silence, reward heart")
    seq = [x for x in g[13].split(",") if x in ("start", "stop")]
    ok(all(a != b for a, b in zip(seq, seq[1:])), name + ": start and stop never twice in a row")
g = drive("blocked", BUILD / "crazygames-full", [PLAYING, {"eval": HOOK}, {"wait": 4500}, {"eval": KEYS}, {"eval": "window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape',key:'Escape'}));1"}, {"wait": 300}, {"eval": CLICK % "again"}, {"wait": 300}, {"eval": LOSE}, {"wait": 200}, {"eval": "[!!document.querySelector('[data-a=again]'),!!document.querySelector('[data-a=ad]')].join()"}],
          {"CHROME_ARGS": "--proxy-server=127.0.0.1:9 --proxy-bypass-list=127.0.0.1"})
bad[:] = [b for b in bad if not b.startswith("blocked: [log")]
ok(g[-1] == "true,false", "SDK blocked: the game plays on, with no ad button")
g = drive("phone", BUILD / "local", [PLAYING, {"wait": 900}, {"shot": "level"}, {"eval": "BB.setControls('thumb','right');1"}, {"eval": "document.querySelector('[data-a=pause]').click();1"}, {"wait": 200}, {"shot": "pause"}], {"MOBILE": "360,640"})
drive("small", BUILD / "local", [PLAYING, {"wait": 600}, {"shot": "level"}], {"WINDOW": "800,450"})
print("shots in", OUT)
print("ALL OK" if not bad else "PROBLEMS:\n" + "\n".join(bad))
sys.exit(bool(bad))
