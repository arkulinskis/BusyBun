"""Make the bun stickers and the portal covers from the game's own art (tools/stickers.html, headless Chrome).

    python tools/stickers.py      theme/assets/sticker-<name>.png (512, see-through), theme/assets/sticker-pack.zip
                                  (webp-512, discord-320), portal/covers/cover-*.png

Sizes: WhatsApp wants 512 x 512 and at most 100 KB, Telegram 512, Discord 320 x 320: this script fails if one is too big."""
import base64
import json
import pathlib
import subprocess
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS, COVERS = ROOT / "theme" / "assets", ROOT / "portal" / "covers"
tmp = pathlib.Path(tempfile.mkdtemp())


def ask(steps):
    f = tmp / "s.json"
    f.write_text(json.dumps([{"waitFor": "window.READY"}] + steps), encoding="utf-8")
    p = subprocess.run(["node", str(ROOT / "tools/live/drive.mjs"), (ROOT / "tools/stickers.html").as_uri(), str(f), str(tmp / "o")],
                       capture_output=True, text=True, encoding="utf-8", timeout=300)
    return [json.loads(x[7:]) for x in p.stdout.splitlines() if x.startswith("[eval] ")]


names = ask([{"eval": "Object.keys(OUT).join()"}])[0].split(",")
files = {}
sizes = json.loads(ask([{"eval": "JSON.stringify(Object.keys(OUT).map(function(k){return OUT[k].length}))"}])[0])
steps = []
for n, ln in zip(names, sizes):   # a reply is cut at 60,000 characters, so big pictures come in pieces
    steps += [{"eval": "OUT['%s'].substr(%d,50000)" % (n, i)} for i in range(0, ln, 50000)]
parts = iter(ask(steps))
for n, ln in zip(names, sizes):
    text = "".join(next(parts) for _ in range(0, ln, 50000))
    files[n] = base64.b64decode(text.split(",", 1)[1])
COVERS.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(ASSETS / "sticker-pack.zip", "w", zipfile.ZIP_STORED) as z:
    for n, data in files.items():
        if n.startswith("cover-"):
            (COVERS / n).write_bytes(data)
            continue
        if n.startswith("sticker-"):
            (ASSETS / n).write_bytes(data)
        else:
            z.writestr(n, data)
        limit = 100 if n.startswith("webp") else 500
        if len(data) > limit * 1000:
            raise SystemExit("%s is %d KB, more than %d" % (n, len(data) // 1000, limit))
        print("%-28s %4d KB" % (n, len(data) // 1000))
print("pack %d KB" % ((ASSETS / "sticker-pack.zip").stat().st_size // 1000))
