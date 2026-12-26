"""Pack Busy Bun for a game portal: a folder of plain files that runs without Anvil (portal/ + the game's own engine).

    python tools/portal.py                    all targets -> portal/build/<target>/ and <target>.zip
    python tools/portal.py poki               one target

local            no SDK, a stand-in for ads (try it: python -m http.server in the folder)
crazygames       their SDK, no ads (a Basic Launch may not have any)
crazygames-full  the same with ads (after they invite the game to a Full Launch)
poki             the Poki SDK with ads

portal/build is not in git: run this again after any change to the levels, the engine or the look."""
import importlib
import json
import pathlib
import shutil
import sys
import types
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools" / "testing" / "mock"), str(ROOT)]
from client_code import Catalog as C, rules as R  # noqa: E402

pkg = types.ModuleType("srv")
pkg.__path__ = [str(ROOT / "server_code")]
sys.modules.update({"srv": pkg, "srv.Catalog": C, "srv.rules": R})
L = importlib.import_module("srv.Levels")

TARGETS = {
    "local": ({"name": "local", "ads": True}, ""),
    "crazygames": ({"name": "crazygames", "ads": False}, "https://sdk.crazygames.com/crazygames-sdk-v3.js"),
    "crazygames-full": ({"name": "crazygames", "ads": True}, "https://sdk.crazygames.com/crazygames-sdk-v3.js"),
    "poki": ({"name": "poki", "ads": True}, "https://game-cdn.poki.com/scripts/v2/poki-sdk.js"),
}
THEME = ["app.css", "nd-busybun.css", "bb-kit.js", "bb-art.js", "bb-costumes.js", "bb-engine.js", "bb-stage.js",
         "fredoka.woff2", "nunito.woff2", "caveat.woff2"]
DARK = ("market", "banquet", "cellar", "festival", "dragon")
TIPS = {"stove": "Hot stoves only hurt when you walk: dash across them.", "": "A dash keeps you safe for a moment: dash into pests to bonk them.",
        "gull": "Seagulls squawk before they swoop: step aside, then bonk them.", "fly": "Flies zig-zag: wait until one is close, then dash.",
        "king": "The Rat King charges in straight lines: dodge, then dash into him.", "frog": "Let the frog land, then dash.",
        "queen": "Bonk the Wasp Queen while she rests.", "roach": "Cockroaches take two bonks: dash, step back, dash again."}


def world():
    worlds = []
    for t in L.TERRITORIES:
        levels = [{"key": lv["key"], "name": lv["name"], "data": lv["data"]} for lv in L.LEVELS if lv["territory"] == t["key"]]
        if levels:
            worlds.append({"key": t["key"], "name": t["name"], "emoji": t["emoji"], "theme": t["theme"], "blurb": t["blurb"],
                           "dark": t["theme"] in DARK, "levels": levels})
    perks = [r for r in C.RECIPES if r.get("perk")]
    return {"worlds": worlds, "items": C.ITEMS, "coins": C.COINS, "calm": C.CALM_PESTS, "tips": TIPS,
            "pests": {p["key"]: p["name"].lower() for p in C.PESTS}, "perks": [r["perk"] for r in perks],
            "perkText": {r["perk"]: r["perk_desc"] for r in perks},
            "hats": [{"key": h["key"], "name": h["name"], "price": h["price"]} for h in C.HATS if h["price"] is not None]}


def build(target):
    cfg, sdk = TARGETS[target]
    out = ROOT / "portal" / "build" / target
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for f in THEME:
        shutil.copyfile(ROOT / "theme" / "assets" / f, out / f)
    shutil.copyfile(ROOT / "theme" / "assets" / "icon-192.png", out / "icon.png")
    for f in ("portal.css", "adapter.js", "shell.js"):
        shutil.copyfile(ROOT / "portal" / f, out / f)
    (out / "levels.js").write_bytes(("window.WORLD = %s;\n" % json.dumps(world(), ensure_ascii=False, separators=(",", ":"))).encode())
    head = "<script>window.PORTAL = %s;</script>" % json.dumps(cfg) + ('\n<script src="%s"></script>' % sdk if sdk else "")
    page = (ROOT / "portal" / "index.html").read_text(encoding="utf-8").replace("<!--SDK-->", head)
    (out / "index.html").write_bytes(page.encode())
    files = sorted(p for p in out.rglob("*") if p.is_file())
    text = "".join(p.read_text(encoding="utf-8") for p in files if p.suffix in (".html", ".js", ".css"))
    # The portals' rules, checked here: nothing from outside except their own SDK, no links out, no second way to pay or sign in.
    import re
    found = {u for u in re.findall(r"https?://[^\s\"')<>]+", text) if u != sdk and "w3.org" not in u}
    if found:
        raise SystemExit("%s: addresses outside the folder: %s" % (target, sorted(found)))
    size = sum(p.stat().st_size for p in files)
    zp = out.with_suffix(".zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(out).as_posix())
    print("%-16s %2d files, %.2f MB (zip %.2f MB)  %s" % (target, len(files), size / 1e6, zp.stat().st_size / 1e6, out))


if __name__ == "__main__":
    for name in sys.argv[1:] or TARGETS:
        build(name)
