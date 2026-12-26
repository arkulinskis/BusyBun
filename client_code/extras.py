"""The game's extras on the page side: friend races, the weekly remix, levels players made, touch controls.

    extras.nick()                       the name typed for shared links ("" = "A friend"); set_nick(text)
    extras.keys("runs" | "made")        {token: key} of links made in this browser (the key can delete them)
    extras.link("race", token)          the full address to send
    extras.race(token) / made(token)    a shared run / level from the server (kept for this visit), or {"ok": False}
    extras.remix()                      this week's remix with its level (t, l, data), or None
    extras.how_to()                     one line: how to move and dash with the controls chosen here
    extras.toggle_mode() / toggle_hand()  one or two thumbs, right- or left-handed (this browser only)

Nothing here sends a name on its own: what is shared is what the player typed, or "A friend".
"""
from anvil.js import window

from . import bun, router
from . import rules as R

_c: dict = {"race": {}, "made": {}}


def nick():
    return str(bun.get("bb.nick", "") or "")


def set_nick(text):
    bun.put("bb.nick", str(text or "").strip()[:20])


def keys(kind):
    got = bun.get("bb." + kind, {})
    return got if isinstance(got, dict) else {}


def add_key(kind, tok, key):
    bun.put("bb." + kind, dict(list(keys(kind).items())[-39:] + [(tok, key)]))


def drop_key(kind, tok):
    bun.put("bb." + kind, {t: k for t, k in keys(kind).items() if t != tok})
    _c["race" if kind == "runs" else "made"].pop(tok, None)


def link(page, tok=None):
    return str(window.location.origin) + "/" + router.href(page, tok)


def look():
    p = bun.st["progress"] or {}
    return {"hat": p.get("hat") or "none", "costume": bun.costume()}


def _fetch(kind, fn, tok):
    tok = str(tok or "")
    if tok not in _c[kind]:
        r = bun.call(fn, tok)
        if not r or not r.get("ok"):
            return r or {"ok": False, "error": "That link doesn't work."}
        _c[kind][tok] = r
    return _c[kind][tok]


def race(tok):
    return _fetch("race", "run_get", tok)


def made(tok):
    return _fetch("made", "maker_get", tok)


# ---------------------------------------------------------------- the weekly remix
def remix():
    if not bun.st["journey"]:
        return None
    rx = R.remix_of(R.day(bun.today()) or R.day("2026-12-26"), bun.st["journey"])
    f = bun.find_level(rx["level"]) if rx else None
    if not rx or not f:
        return None
    rx["t"], rx["l"] = f
    rx["data"] = R.remix_data(f[1]["data"], rx["rule"]["key"])
    return rx


def remix_best():
    """This player's best time on this week's remix, or None."""
    b = ((bun.st["progress"] or {}).get("remix") or {}).get("best")
    rx = remix()
    return b if b and rx and b.get("day") == rx["week"] else None


def remix_board(week):
    if bun.online():
        ok, b = bun._try("remix_board", week)
        if ok and b:
            return b
    return {"top": [], "you": None, "total": 0, "offline": True}


def days_left(week):
    d, now = R.day(week), R.day(bun.today())
    return max(1, 7 - (now - d).days) if d and now else 7


# ---------------------------------------------------------------- controls
def controls():
    c = window.BB.controls()
    return str(c.mode), str(c.hand)


def toggle_mode():
    m, h = controls()
    window.BB.setControls("two" if m == "thumb" else "thumb", h)


def toggle_hand():
    m, h = controls()
    window.BB.setControls(m, "right" if h == "left" else "left")


def control_labels():
    m, h = controls()
    return ("👍 One thumb" if m == "thumb" else "🙌 Two thumbs"), ("🫲 Left-handed" if h == "left" else "🫱 Right-handed")


def how_to():
    if not window.BB.isTouch():
        return "Arrow keys or WASD to roll. Space to dash."
    m, h = controls()
    if m == "thumb":
        return "Drag anywhere to roll. Tap or flick to dash."
    return "Drag on the %s side to roll. Tap DASH to bonk pests." % ("right" if h == "left" else "left")


def goals_line(data):
    bits = [t for e, t in bun.goals(data, bun.level_info(data)) if e not in ("🎛️", "⏲️")]
    bits = [b[0].lower() + b[1:] for b in bits]
    text = bits[0] if len(bits) == 1 else ", ".join(bits[:-1]) + " and " + bits[-1]
    return text[0].upper() + text[1:] + "."
