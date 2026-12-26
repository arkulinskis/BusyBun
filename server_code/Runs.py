# Runs — Server Module. Friend times: a player's run on a level, shared by a link and raced as a see-through bun.
#
# Table friend_runs. A run is positions only (bb-engine.js BB.Run: 10 points a second, about 1 KB a minute), the time, the
# look of the bun, and a name the player typed or "A friend": never an email address, never anything else about a person.
# Links stop working after RUN_DAYS days, and the player can delete them at any time. Also here: check_run() (did a bun
# really take this path?), the name filter and the save code for guests (table save_codes).
import datetime as dt
import hashlib
import re
import secrets

import anvil.server
import anvil.users
from anvil.tables import app_tables

from . import Catalog as C
from . import Game as G
from . import Levels as L
from . import Lifetime
from . import rules as R

RUN_DAYS = 30
CODE_DAYS = 180
PER_HOUR = 20      # shares per visit and hour
PER_PLAYER = 20    # live links per player
STEP_MAX = 1.75    # tiles in a tenth of a second: a dash is 1.25, plus a belt
SECOND_MAX = 12.5  # tiles in any whole second: dash + tea + star anise + belt
ABC = "abcdefghjkmnpqrstuvwxyz23456789"  # no 0/o, 1/l/i: links and codes people can read out


# ---------------------------------------------------------------- small helpers
def token(n=9):
    return "".join(secrets.choice(ABC) for _ in range(n))


def hashed(key):
    return hashlib.sha256(str(key or "").encode()).hexdigest()


def aware(v):
    return v if v is None or v.tzinfo else v.replace(tzinfo=dt.timezone.utc)


def too_many(bucket, limit=PER_HOUR):
    """At most `limit` of these per visit and hour (a visit = the browser's server session)."""
    now = G._now()
    ses = getattr(anvil.server, "session")
    recent = [t for t in (ses.get(bucket) or []) if (now - dt.datetime.fromisoformat(t)).total_seconds() < 3600]
    if len(recent) >= limit:
        return True
    ses[bucket] = recent + [now.isoformat()]
    return False


# Words that never make a good name in a children's game (English and French), matched after undoing 1 = i, 3 = e, $ = s.
BAD = ("fuck shit bitch cunt dick cock penis vagina pussy porn sex nude naked rape nazi hitler nigg fag retard whore slut "
       "bastard asshole kill die suicide drug cocaine weed terror bomb gun putain merde salope connard encul pute bite "
       "chatte nique batard couille zizi negre tuer").split()
WHOLE = {"sex", "die", "gun", "ass", "bite", "weed", "kill", "bomb", "dick", "cock", "fag", "tuer", "pute", "rape", "drug"}
LEET = str.maketrans({"1": "i", "!": "i", "3": "e", "4": "a", "@": "a", "5": "s", "$": "s", "0": "o", "7": "t"})


def clean_name(text, limit=20):
    """A name other people may see, or None: letters and spaces, a few signs, no links, handles or phone numbers, no
    rude words. It can't say where somebody lives or how to reach them."""
    name = re.sub(r"\s+", " ", str(text or "")).strip()
    if not 2 <= len(name) <= limit or not re.match(r"^[^\W\d_](?:[^\W_]|[ '\-!?&])*$", name):
        return None
    if len(re.findall(r"\d", name)) > 2 or re.search(r"(?i)https?|www|\bcom\b|\bdot\b|gmail|insta|snap|tiktok|discord", name):
        return None
    flat = name.lower().translate(LEET)
    words = re.findall(r"[^\W\d_]+", flat)
    glued = "".join(words)
    if any((b in words) if b in WHOLE else (b in glued) for b in BAD):
        return None
    return name


def look_of(p, look=None):
    """How the bun looks in a shared run: a hat the player owns and, with the Play Pass, a costume."""
    look = look if isinstance(look, dict) else {}
    hat, cos = look.get("hat"), look.get("costume")
    return {"hat": hat if hat in C.HAT_BY_KEY else "none",
            "costume": cos if cos in C.COSTUME_BY_KEY and Lifetime.unlocked(anvil.users.get_user()) else "none"}


# ---------------------------------------------------------------- did a bun really take this path?
def decode(run):
    """[(x, y), ...] in tiles, ten a second; [] when it isn't a run."""
    m = re.match(r"^(-?\d{1,5}),(-?\d{1,5});", str(run or ""))
    if not m or len(run) > 12100:
        return []
    x, y = int(m.group(1)), int(m.group(2))
    pts, body = [(x / 16.0, y / 16.0)], run[m.end():]
    if len(body) % 2 or any(not 39 <= ord(c) <= 119 for c in body):
        return []
    for i in range(0, len(body), 2):
        x += ord(body[i]) - 79
        y += ord(body[i + 1]) - 79
        pts.append((x / 16.0, y / 16.0))
    return pts


def check_run(data, run, time):
    """None when the path is a believable run of this level, otherwise what is wrong with it. Checked: it starts at the
    start and ends at the steamer, never goes through walls, never moves faster than a dashing bun, passes every neighbour
    and nest the goals ask for, and lasts as long as the time says (a Sand Timer may stop the clock for a while)."""
    pts = decode(run)
    if len(pts) < 10:
        return "The recording is empty."
    try:
        time = float(time)
    except Exception:
        return "The time is missing."
    w, h, tiles, ents = data["w"], data["h"], data["tiles"], data.get("ents") or []
    at = {t: next(((e["x"] + 0.5, e["y"] + 0.5) for e in ents if e.get("t") == t), None) for t in ("start", "exit")}
    if not at["start"] or not at["exit"]:
        return "The level has no start or steamer."

    def dist(a, b):
        return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
    if dist(pts[0], at["start"]) > 0.6 or dist(pts[-1], at["exit"]) > 2.3:
        return "The run doesn't go from the start to the steamer."
    walls = {"#", "T", "P", "~"}
    for i, (x, y) in enumerate(pts):
        tx, ty = int(x // 1), int(y // 1)
        if not (0 <= tx < w and 0 <= ty < h) or tiles[ty][tx] in walls:
            return "The run goes through a wall."
        if i and dist(pts[i - 1], (x, y)) > STEP_MAX:
            return "The run is faster than any bun."
        if i >= 10 and dist(pts[i - 10], (x, y)) > SECOND_MAX:
            return "The run is faster than any bun."
    clocks = sum(1 for e in ents if e.get("t") == "pickup" and e.get("k") == "clock")
    lasted = (len(pts) - 1) / 10.0
    if not lasted - 16.5 * clocks - 0.4 <= time <= lasted + 0.4:
        return "The time doesn't match the run."
    goals = data.get("goals") or {}
    for e in ents:
        if (e.get("t") == "npc" and goals.get("errands")) or (e.get("t") == "nest" and goals.get("nests")):
            c = (e["x"] + 0.5, e["y"] + 0.5)
            if min(dist(c, q) for q in pts) > 2.2:
                return "The run doesn't meet the goals."
    return None


# ---------------------------------------------------------------- friend times
def _live(tok):
    row = app_tables.friend_runs.get(token=str(tok or "")[:20])
    return row if row is not None and aware(row["ends"]) > G._now() else None


def _tidy():
    """Remove what has run out (called when somebody shares, so no background job is needed)."""
    now = G._now()
    for table in (app_tables.friend_runs, app_tables.save_codes):
        for row in list(table.search())[:400]:
            if aware(row["ends"]) <= now:
                row.delete()


def mine(row, u, key):
    return (u is not None and row["user"] == u) or bool(key and secrets.compare_digest(row["owner"] or "", hashed(key)))


@anvil.server.callable
def run_share(level_key, time, run, name="", look=None):
    """Make a link to this run. Returns {"token", "key", "name", "ends"}; the key (kept in the browser) can delete it."""
    row = app_tables.levels.get(key=str(level_key or "")[:80])
    if row is None or not row["published"]:
        return {"ok": False, "error": "That level doesn't exist any more."}
    who = "A friend"
    if str(name or "").strip():
        who = clean_name(name)
        if who is None:
            return {"ok": False, "error": "Please pick another name: 2 to 20 letters, no links or numbers to call."}
    wrong = check_run(row["data"], run, time)
    if wrong is None and float(time) < L.min_time(row["data"]):
        wrong = "That time doesn't look possible."
    if wrong:
        return {"ok": False, "error": "This run can't be shared. " + wrong}
    if too_many("run_shares"):
        return {"ok": False, "error": "That's a lot of links for one hour. Try again a little later."}
    _tidy()
    u, key, now = anvil.users.get_user(), secrets.token_hex(12), G._now()
    if u is not None:
        old = sorted(app_tables.friend_runs.search(user=u), key=lambda x: G._iso(x["created"]) or "")
        for extra in old[:max(0, len(old) - PER_PLAYER + 1)]:
            extra.delete()
    tok = token()
    ends = now + dt.timedelta(days=RUN_DAYS)
    app_tables.friend_runs.add_row(token=tok, user=u, owner=hashed(key), level=row["key"], name=who, time=round(float(time), 2),
                                   run=str(run), look=look_of(None, look), created=now, ends=ends, raced=0.0, beaten=0.0)
    return {"ok": True, "token": tok, "key": key, "name": who, "ends": ends.date().isoformat()}


@anvil.server.callable
def run_get(tok):
    """A shared run for whoever has the link."""
    row = _live(tok)
    if row is None:
        return {"ok": False, "error": "This race has ended, or its owner took it down. Ask your friend for a new link."}
    return {"ok": True, "level": row["level"], "name": row["name"] or "A friend", "time": row["time"], "run": row["run"],
            "look": row["look"] or {}, "ends": aware(row["ends"]).date().isoformat(),
            "raced": int(row["raced"] or 0), "beaten": int(row["beaten"] or 0)}


@anvil.server.callable
def run_raced(tok, time=None):
    """Somebody finished the race: count it (two numbers, nobody's name)."""
    row = _live(tok)
    if row is None or too_many("run_raced", 60):
        return {"ok": False, "error": "This race has ended."}
    row["raced"] = float((row["raced"] or 0) + 1)
    if isinstance(time, (int, float)) and time < row["time"]:
        row["beaten"] = float((row["beaten"] or 0) + 1)
    return {"ok": True, "raced": int(row["raced"]), "beaten": int(row["beaten"] or 0)}


@anvil.server.callable
def run_mine(keys=None):
    """This player's live links: the account's, plus the ones this browser holds the key for ({token: key})."""
    u, now, out = anvil.users.get_user(), G._now(), {}
    rows = list(app_tables.friend_runs.search(user=u)) if u is not None else []
    for tok, key in list((keys if isinstance(keys, dict) else {}).items())[:40]:
        row = app_tables.friend_runs.get(token=str(tok)[:20])
        if row is not None and mine(row, None, key):
            rows.append(row)
    for row in rows:
        if aware(row["ends"]) > now:
            out[row["token"]] = {"token": row["token"], "level": row["level"], "time": row["time"], "name": row["name"],
                                 "ends": aware(row["ends"]).date().isoformat(), "raced": int(row["raced"] or 0),
                                 "beaten": int(row["beaten"] or 0)}
    return {"ok": True, "runs": sorted(out.values(), key=lambda x: x["ends"], reverse=True)}


@anvil.server.callable
def run_delete(tok, key=None):
    row = app_tables.friend_runs.get(token=str(tok or "")[:20])
    if row is None:
        return {"ok": True}
    if not mine(row, anvil.users.get_user(), key):
        return {"ok": False, "error": "Only the bun who shared it can delete it."}
    row.delete()
    return {"ok": True}


# ---------------------------------------------------------------- the weekly remix board (rows in dish_runs, day "w<Monday>")
@anvil.server.callable
def remix_submit(week, result):
    """Put a signed-in player's remix win on the week's board (their best time counts). Same checks as the Daily Dish."""
    u = anvil.users.get_user()
    if u is None:
        raise anvil.server.PermissionDenied("Please sign in to put your time on the board.")
    d = R.day(week)
    now = G._now().date()
    if d is None or d != R.week_of(d) or not -1 <= (now - d).days <= 7:
        return {"ok": False, "error": "That remix is over. A new one is waiting!"}
    G.ensure_seeded()
    jr = G.journey()
    rx = R.remix_of(d, jr)
    if not rx:
        return {"ok": False, "error": "There is no remix this week."}
    data = R.remix_data(R.level_of(rx["level"], jr)["data"], rx["rule"]["key"])
    result = result if isinstance(result, dict) else {}
    try:
        R.check_goals({"data": data}, result)
        t = float(result.get("time") or 0)
    except R.GameError as e:
        return {"ok": False, "error": str(e)}
    except Exception:
        return {"ok": False, "error": "That result doesn't look right."}
    floor = L.min_time(data, []) * (0.4 if rx["rule"]["key"] == "zoom" else 1)
    if not max(3.0, floor) <= t <= 24 * 3600.0:
        return {"ok": False, "error": "That time doesn't look possible, so it stays off the board."}
    key, hearts = "w" + rx["week"], float(max(1, min(rx["hearts"], R._int(result.get("hearts"), 1, 9))))
    row = app_tables.dish_runs.get(day=key, user=u)
    if row is None:
        app_tables.dish_runs.add_row(day=key, user=u, name=G.public_name(u), time=round(t, 2), hearts=hearts, at=G._now())
    elif t < (row["time"] or 10 ** 9):
        row.update(time=round(t, 2), hearts=hearts, name=G.public_name(u), at=G._now())
    return remix_board(rx["week"])


@anvil.server.callable
def remix_board(week):
    from . import Dish
    d = R.day(week)
    if d is None:
        return {"ok": False, "error": "Which week?"}
    out = Dish._board("w" + d.isoformat(), anvil.users.get_user())
    out["ok"] = True
    return out


# ---------------------------------------------------------------- a save code for guests
@anvil.server.callable
def save_code_make(progress):
    """Keep a guest's progress under a code they can type on another device (or after a browser forgot it)."""
    p = R.normalize(progress)
    if R.is_empty(R.diff(R.new_progress(), p)):
        return {"ok": False, "error": "There is nothing to save yet. Finish a level first."}
    if too_many("save_codes", 8):
        return {"ok": False, "error": "You made a lot of codes this hour. The last one still works."}
    _tidy()
    code, now = token(10), G._now()
    p["costume"] = "none"   # costumes belong to an account
    ends = now + dt.timedelta(days=CODE_DAYS)
    app_tables.save_codes.add_row(code=code, progress=p, created=now, ends=ends)
    return {"ok": True, "code": "-".join((code[:5], code[5:])), "ends": ends.date().isoformat()}


@anvil.server.callable
def save_code_open(code):
    if too_many("save_tries", 15):
        return {"ok": False, "error": "Too many tries. Please wait an hour."}
    code = re.sub(r"[^a-z0-9]", "", str(code or "").lower())[:20]
    row = app_tables.save_codes.get(code=code) if len(code) == 10 else None
    if row is None or aware(row["ends"]) <= G._now():
        return {"ok": False, "error": "That code isn't right, or it has run out. Check the letters and try again."}
    return {"ok": True, "progress": R.normalize(row["progress"])}
