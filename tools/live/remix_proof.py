"""Which levels can be finished under EVERY rule of the weekly remix? An autopilot (remix_proof.html) plays them in the real
engine, with the remix's own loadout (4 hearts, no perks), several times per rule.

    python tools/live/remix_proof.py [tries]     prints the list for Catalog.REMIX_LEVELS (key, rules.data_hash)

A level goes on the list when the autopilot won at least once under each rule. It is a clumsy player, so what it can
finish a person can too. Run it again after changing the engine, a rule or a level."""
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools" / "testing" / "mock"), str(ROOT)]
from client_code import Catalog as C, rules as R  # noqa: E402

import importlib.util  # noqa: E402
import types  # noqa: E402

pkg = types.ModuleType("srv")
pkg.__path__ = [str(ROOT / "server_code")]
sys.modules["srv"] = pkg
sys.modules["srv.Catalog"], sys.modules["srv.rules"] = C, R
L = importlib.import_module("srv.Levels")
tries = int(sys.argv[1]) if len(sys.argv) > 1 else 4
worlds = {t["key"]: t for t in L.TERRITORIES[:13]}
levels = [lv for lv in L.LEVELS if lv["territory"] in worlds and not lv["data"].get("bonus") and not R.totals(lv["data"])["kings"]
          and lv["data"]["w"] * lv["data"]["h"] <= 620]
out = pathlib.Path(tempfile.mkdtemp())
items = {k: v for k, v in C.ITEMS.items()}
steps = [{"waitFor": "window.autopilot"}, {"eval": "window.ITEMS = %s; 1" % json.dumps(items)}]
for lv in levels:
    jobs = [[r["key"], R.remix_data(lv["data"], r["key"])] for r in C.REMIX_RULES]
    steps.append({"eval": "(function(){var o={k:%s,r:{}};%s.forEach(function(j){var w=0,ts=[];for(var i=0;i<%d&&w<1;i++){var x=autopilot(j[1],{theme:%s,items:ITEMS,hearts:%d,rule:j[0]},150);if(x.won){w++;ts.push(x.time)}else ts.push(x.by)}o.r[j[0]]=[w,ts]});return JSON.stringify(o)})()"
                  % (json.dumps(lv["key"]), json.dumps(jobs), tries, json.dumps(worlds[lv["territory"]]["theme"]), C.REMIX["hearts"])})
(out / "s.json").write_text(json.dumps(steps), encoding="utf-8")
p = subprocess.run(["node", str(HERE / "drive.mjs"), (HERE / "remix_proof.html").as_uri(), str(out / "s.json"), str(out / "o")],
                   capture_output=True, text=True, encoding="utf-8", timeout=3000)
by = {lv["key"]: lv for lv in levels}
good = []
for line in p.stdout.splitlines():
    if line.startswith("[eval] ") and '\\"r\\"' in line:
        o = json.loads(json.loads(line[7:]))
        won = all(v[0] for v in o["r"].values())
        print("ok  " if won else "no  ", o["k"], {k: v[1][-1] for k, v in o["r"].items()})
        if won:
            good.append((o["k"], R.data_hash(by[o["k"]]["data"])))
    elif "ERROR" in line or "EXCEPTION" in line:
        print(line[:300])
print("\n%d of %d levels proven under all %d rules" % (len(good), len(levels), len(C.REMIX_RULES)))
print("REMIX_LEVELS: list = [\n    " + ",\n    ".join(json.dumps(list(x)).replace("[", "(").replace("]", ")") for x in good) + ",\n]")
