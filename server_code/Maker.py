# Maker — Server Module. The level maker for players: short levels shared by a link. Table made_levels.
#
# Children play this, so: no gallery and no search (a level opens only with its link), no free text except the level's name
# (filtered, and rude ones can be reported), neighbours speak from set phrases, no messages and no names of accounts. A level is
# shared only after its maker finished it: the recording of that run is checked here (Runs.check_run). Shared levels give no
# coins, badges or leaderboard places. The maker can delete a level; two reports hide it until an admin has looked.
import secrets

import anvil.server
import anvil.users
from anvil.tables import app_tables

from . import Admin as A
from . import Catalog as C
from . import Game as G
from . import Levels as L
from . import Runs
from . import rules as R

HIDE_AT = 2  # reports that hide a level until an admin has looked


def tidy_level(data):
    """The level, cut down to what the maker allows, or a ValueError with the reason (words a child understands)."""
    d = A.clean_data(data)
    m = C.MAKER
    if not (m["w"][0] <= d["w"] <= m["w"][1] and m["h"][0] <= d["h"] <= m["h"][1]):
        raise ValueError("Levels can be %d to %d tiles wide and %d to %d tiles high." % (m["w"] + m["h"]))
    count: dict = {}
    names = {s["key"]: s["name"] for s in C.NPC_STYLES}
    for e in d["ents"]:
        count[e["t"]] = count.get(e["t"], 0) + 1
        if e["t"] == "npc":   # set phrases only: the engine asks for the ingredient in its own words
            e.update(name=names[e["style"]], say="", thanks="", gift=None, gift_count=0, count=min(5, e["count"]))
        if e["t"] in ("pest", "nest") and (e["k"] in C.BOSSES or e["k"] not in C.PEST_KEYS):
            raise ValueError("Bosses only live in Grandma's own levels.")
        if e["t"] == "pickup" and e["k"] not in C.MAKER_PICKUPS:
            raise ValueError("Golden chopsticks and postcards only live in Grandma's own levels.")
    for kind, key, word in (("item", "items", "ingredients"), ("pest", "pests", "pests"), ("nest", "nests", "nests"),
                            ("npc", "npcs", "neighbours"), ("pickup", "pickups", "bonuses")):
        if count.get(kind, 0) > m[key]:
            raise ValueError("That's a lot of %s. At most %d fit in one level." % (word, m[key]))
    d["intro"] = ""
    d.pop("bonus", None)
    errors, _w = L.check(d)
    if errors:
        raise ValueError(errors[0])
    return d


def _open(tok):
    row = app_tables.made_levels.get(token=str(tok or "")[:20])
    return row if row is not None and row["status"] == "live" else None


def _out(row):
    return {"token": row["token"], "name": row["name"], "time": row["time"], "plays": int(row["plays"] or 0),
            "wins": int(row["wins"] or 0), "status": row["status"], "created": G._iso(row["created"])}


@anvil.server.callable
def maker_share(name, data, theme, result, look=None):
    """Share a level after its maker's own winning run (result["run"], result["time"]). Returns {"token", "key"}."""
    title = Runs.clean_name(name, 30)
    if title is None:
        return {"ok": False, "error": "Please pick another name for your level: 2 to 30 letters, no links or numbers to call."}
    result = result if isinstance(result, dict) else {}
    try:
        d = tidy_level(data)
        R.check_goals({"data": d}, result)
        time = float(result.get("time") or 0)
    except (ValueError, TypeError, R.GameError) as e:
        return {"ok": False, "error": str(e)}
    wrong = Runs.check_run(d, result.get("run"), time)
    if wrong is None and time < L.min_time(d):
        wrong = "That time doesn't look possible."
    if wrong:
        return {"ok": False, "error": "Finish your level once yourself, then share it. " + wrong}
    if Runs.too_many("maker_shares", 10):
        return {"ok": False, "error": "That's a lot of levels for one hour. Try again a little later."}
    u, key, tok, now = anvil.users.get_user(), secrets.token_hex(12), Runs.token(), G._now()
    if u is not None and len([r for r in app_tables.made_levels.search(user=u)]) >= C.MAKER["live"]:
        return {"ok": False, "error": "You have %d levels out already. Delete one to share a new one." % C.MAKER["live"]}
    app_tables.made_levels.add_row(
        token=tok, user=u, owner=Runs.hashed(key), name=title, data=d, theme=theme if theme in C.THEME_KEYS else "kitchen",
        time=round(time, 2), run=str(result.get("run")), look=Runs.look_of(None, look), created=now, status="live",
        reports=0.0, plays=0.0, wins=0.0)
    return {"ok": True, "token": tok, "key": key, "name": title}


@anvil.server.callable
def maker_get(tok):
    row = _open(tok)
    if row is None and G.is_admin(anvil.users.get_user()):  # an admin can look at a hidden level before deciding
        row = app_tables.made_levels.get(token=str(tok or "")[:20])
    if row is None:
        return {"ok": False, "error": "This level isn't there any more. Its maker may have taken it down."}
    out = _out(row)
    out.update(ok=True, data=row["data"], theme=row["theme"], run=row["run"], look=row["look"] or {})
    return out


@anvil.server.callable
def maker_played(tok, won=False):
    row = _open(tok)
    if row is None or Runs.too_many("maker_plays", 120):
        return {"ok": False, "error": "This level isn't there any more."}
    row["plays"] = float((row["plays"] or 0) + 1)
    if won:
        row["wins"] = float((row["wins"] or 0) + 1)
    return {"ok": True}


@anvil.server.callable
def maker_report(tok):
    """Something is wrong with a level (its name, usually). One report per visit counts; HIDE_AT of them hide it."""
    row = _open(tok)
    if row is None:
        return {"ok": True, "hidden": True}
    ses = getattr(anvil.server, "session")
    seen = ses.get("reported") or []
    if row["token"] not in seen:
        ses["reported"] = (seen + [row["token"]])[-50:]
        row["reports"] = float((row["reports"] or 0) + 1)
        if row["reports"] >= HIDE_AT:
            row["status"] = "hidden"
    return {"ok": True, "hidden": row["status"] != "live"}


@anvil.server.callable
def maker_mine(keys=None):
    u, out = anvil.users.get_user(), {}
    rows = list(app_tables.made_levels.search(user=u)) if u is not None else []
    for tok, key in list((keys if isinstance(keys, dict) else {}).items())[:40]:
        row = app_tables.made_levels.get(token=str(tok)[:20])
        if row is not None and Runs.mine(row, None, key):
            rows.append(row)
    for row in rows:
        out[row["token"]] = _out(row)
    return {"ok": True, "levels": sorted(out.values(), key=lambda x: x["created"] or "", reverse=True)}


@anvil.server.callable
def maker_delete(tok, key=None):
    row = app_tables.made_levels.get(token=str(tok or "")[:20])
    if row is None:
        return {"ok": True}
    if not Runs.mine(row, anvil.users.get_user(), key):
        return {"ok": False, "error": "Only the maker can delete this level."}
    row.delete()
    return {"ok": True}


# ---------------------------------------------------------------- admin: reported levels first
@anvil.server.callable
def admin_made_levels():
    A._admin()
    rows = [dict(_out(r), reports=int(r["reports"] or 0)) for r in app_tables.made_levels.search()]
    return sorted(rows, key=lambda x: (x["status"] != "hidden", -x["reports"], x["created"] or ""))[:200]


@anvil.server.callable
def admin_made_set(tok, action):
    """"keep" puts a reported level back (and clears its reports), "hide" takes it down, "delete" removes it."""
    A._admin()
    row = app_tables.made_levels.get(token=str(tok or "")[:20])
    if row is not None:
        if action == "delete":
            row.delete()
        elif action in ("keep", "hide"):
            row.update(status="live" if action == "keep" else "hidden", reports=0.0 if action == "keep" else row["reports"])
    return admin_made_levels()
