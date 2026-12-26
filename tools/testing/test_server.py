"""Server tests: the real server modules against the strict in-memory table mock.

    python -I tools/testing/test_server.py      # prints ALL OK at the end
"""
import datetime as dt
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="bbtest-"))
shutil.copytree(PROJECT / "server_code", tmp / "app")
for shared in ("Catalog.py", "rules.py"):  # client_code modules the server imports (one package in Anvil)
    shutil.copy(PROJECT / "client_code" / shared, tmp / "app" / shared)
(tmp / "app" / "__init__.py").write_text("")
sys.path[:0] = [str(HERE / "mock"), str(tmp)]

import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402
from app import Admin, Catalog as C, Game as G, Levels as L  # noqa: E402

FAILS = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def raises(fn, exc, msg):
    try:
        fn()
    except exc:
        ok(True, msg)
        return
    except Exception as e:
        ok(False, "%s (raised %r)" % (msg, e))
        return
    ok(False, msg + " (did not raise)")


TODAY = dt.datetime.now(dt.timezone.utc).date().isoformat()
now = dt.datetime.now(dt.timezone.utc)


def user(email, **kw):
    return T.users.add_row(email=email, signed_up=now, enabled=True, **kw)


def win(level_key, extra=None):
    """A perfect result for a level, built from its data (what a real playthrough reports)."""
    row = T.levels.get(key=level_key)
    tot = L.totals(row["data"])
    npcs = [e for e in row["data"]["ents"] if e["t"] == "npc"]
    r = {"time": 10.0, "picked": dict(tot["items"]), "errands": list(range(len(npcs))), "nests": tot["nests"],
         "kings": tot["kings"], "coins": tot["coins"], "pests": 4, "crates": tot["crates"], "damage": 0,
         "chopsticks": tot["chopsticks"] > 0, "postcard": tot["postcard"] > 0, "knobs": tot["knobs"], "bonuses": tot["bonuses"]}
    r.update(extra or {})
    return r


# ---- every built-in level passes its own checks
for lv in L.LEVELS:
    e, w = L.check(lv["data"])
    ok(not e and not w, "level %s checks clean %s %s" % (lv["key"], e, w))
ok(len(L.LEVELS) == 118 and len(L.TERRITORIES) == 16, "118 levels in 16 territories")
ok(all(len([l for l in L.LEVELS if l["territory"] == t["key"]]) == 10 for t in L.TERRITORIES[6:]), "worlds 7-16 have 10 levels each")
ok(len({l["key"] for l in L.LEVELS}) == 118, "level keys are unique")
used_pests = {e["k"] for lv in L.LEVELS for e in lv["data"]["ents"] if e["t"] in ("pest", "nest")}
ok(used_pests >= {"snail", "mould", "frog", "weevil", "spider", "wasp", "queen", "king"}, "every new pest appears in a level")
used_pk = {e["k"] for lv in L.LEVELS for e in lv["data"]["ents"] if e["t"] == "pickup"}
ok(used_pk >= C.BONUS_KEYS | C.KNOB_KEYS, "every bonus and both oven knobs appear in a level (%s)" % sorted(C.BONUS_KEYS | C.KNOB_KEYS - used_pk))
ok(all(sum(1 for lv in L.LEVELS if lv["territory"] == t["key"] and L.totals(lv["data"])["postcard"]) == 1 for t in L.TERRITORIES),
   "one postcard per territory")
ok(sum(1 for lv in L.LEVELS if lv["data"].get("bonus")) == 10, "ten bonus rounds")
import subprocess  # noqa: E402
gen = subprocess.run([sys.executable, "-I", str(PROJECT / "tools" / "gen_levels.py"), "--check"], capture_output=True, text=True)
ok(gen.returncode == 0, "LevelPack.py matches the generator (%s)" % gen.stdout.strip())
ok(len(C.ITEMS) >= 10, "at least 10 ingredient types (%d)" % len(C.ITEMS))

# ---- guests: state, seeding
anvil.users.CURRENT[0] = None
s = G.guest_state(None, TODAY)
ok(s["ok"] and len(s["journey"]) == 16, "guest state seeds 16 territories")
ok(s["status"]["unlocked"] == ["kitchen-1"], "only the first level is unlocked")
ok(all(t["postcard"] is None for t in s["journey"]), "postcards are hidden until found")
ok(s["daily_ready"], "daily box ready for a new player")
p = s["progress"]

r = G.guest_finish_level(p, "kitchen-2", win("kitchen-2"), TODAY)
ok(not r["ok"] and "unlocked" in r["error"], "locked level is refused")

bad = win("kitchen-1", {"picked": {"pork_belly": 1, "scallion": 2}})
r = G.guest_finish_level(p, "kitchen-1", bad, TODAY)
ok(not r["ok"] and "meat" in r["error"].lower(), "a win without enough meat is refused")

cheat = win("kitchen-1", {"picked": {"pork_belly": 99, "scallion": 99, "wagyu": 5}, "coins": 9999, "pests": 9999})
r = G.guest_finish_level(p, "kitchen-1", cheat, TODAY)
ok(r["ok"], "kitchen-1 won")
rep = r["report"]
p = r["progress"]
ok(p["pantry"].get("pork_belly") == 3 and "wagyu" not in p["pantry"], "items capped at what the level holds")
ok(p["pantry"].get("scallion", 0) == 0 and p["pantry"].get("egg") == 1, "errand hands over scallions, gift egg arrives")
ok(rep["first_clear"] and rep["stars"] == [True, True, True], "three stars on a perfect run")
ok("kitchen-2" in rep["unlocked"], "kitchen-2 unlocks")
ok("first_bite" in rep["new_badges"] and "flawless" in rep["new_badges"], "first badges earned")
coins1 = p["coins"]
ok(coins1 == 3 + 150 + 5 + 30 + 20, "coins add up (got %d)" % coins1)

r = G.guest_finish_level(p, "kitchen-1", win("kitchen-1", {"time": 999}), TODAY)
ok(r["ok"] and not r["report"]["first_clear"] and r["report"]["new_stars"] == [], "replay: no first-clear bonus")
ok(r["progress"]["levels"]["kitchen-1"]["best"] == 10.0, "best time kept")
p = r["progress"]

# ---- daily box, market, hats, cooking
r = G.guest_claim_daily(p, TODAY)
ok(r["ok"] and sum(r["report"]["items"].values()) == 3, "daily box gives 3 items")
p = r["progress"]
r = G.guest_claim_daily(p, TODAY)
ok(not r["ok"], "daily box only once a day")

offers = G.market_offers(G._client_today(TODAY))
ok(len(offers) == C.MARKET_SIZE and offers == G.market_offers(G._client_today(TODAY)), "market is stable for the day")
p["coins"] = 500
r = G.guest_buy_market(p, offers[0]["id"], TODAY)
ok(r["ok"] and r["progress"]["pantry"].get(offers[0]["item"], 0) >= offers[0]["qty"], "market purchase lands in pantry")
r2 = G.guest_buy_market(r["progress"], offers[0]["id"], TODAY)
ok(not r2["ok"], "each offer once a day")
p = r["progress"]

r = G.guest_buy_hat(p, "toque", TODAY)
ok(r["ok"] and r["progress"]["hat"] == "toque", "bought and wearing the toque")
ok(not G.guest_buy_hat(r["progress"], "crown", TODAY)["ok"], "the crown can't be bought")
p = r["progress"]

p["pantry"].update({"pork_belly": 3, "scallion": 2, "garlic": 1})
r = G.guest_cook(p, "pork_bao", TODAY)
ok(r["ok"] and r["report"]["first"] and "hearty" in r["status"]["perks"], "cooking unlocks a perk")
ok("pork_belly" not in r["progress"]["pantry"], "ingredients used up")
ok(not G.guest_cook(r["progress"], "pork_bao", TODAY)["ok"], "can't cook without ingredients")
p = r["progress"]
p["pantry"].update({"pork_belly": 3, "scallion": 2, "garlic": 1})
c0 = p["coins"]
r = G.guest_cook(p, "pork_bao", TODAY)
ok(r["ok"] and r["progress"]["coins"] == c0 + C.RECIPE_SELL, "cooking again sells the bao")
p = r["progress"]

# ---- normalize drops junk from a browser
junk = {"coins": -5, "pantry": {"pork_belly": "7", "fake": 3}, "hats": ["toque", "fake", "toque"], "hat": "fake",
        "levels": {"kitchen-1": {"stars": [1, 0], "best": "x"}}, "stats": {"meat": "lots"}}
n = G.normalize(junk)
ok(n["coins"] == 0 and n["pantry"] == {"pork_belly": 7} and n["hats"] == ["none", "toque"] and n["hat"] == "none",
   "normalize cleans junk")
ok(n["levels"]["kitchen-1"]["stars"] == [True, False, False] and n["levels"]["kitchen-1"]["best"] is None, "normalize fixes levels")

# ---- full journey as a signed-in player
ana = user("ana@example.com")
anvil.users.CURRENT[0] = ana
s = G.get_state(TODAY)
ok(s["ok"] and s["me"]["name"] == "A busy bun" and not s["me"]["is_admin"], "signed-in state")
r = G.import_guest(p, TODAY)
ok(r["progress"]["levels"].get("kitchen-1"), "guest progress imported into an empty account")
ok(G.import_guest(G.new_progress(), TODAY)["progress"]["levels"].get("kitchen-1"), "import never overwrites real progress")

postcards = 0
for lv in L.LEVELS:
    r = G.finish_level(lv["key"], win(lv["key"]), TODAY)
    if not r["ok"]:
        ok(False, "finish %s: %s" % (lv["key"], r["error"]))
        break
    postcards += 1 if r["report"]["postcard"] else 0
ok(r["ok"], "won every level in order")
st = r["status"]
ok(len(st["cleared"]) == 16 and st["stars"] == 354, "all territories liberated, 354 stars")
ok(st["clears"] == 118 and st["levels_max"] == 118, "118 levels cleared")
ok(postcards == 16 and all(t["postcard"] for t in G.get_state(TODAY)["journey"]), "16 postcards found and readable")
ok(r["report"]["liberated"] == "dragon", "last win liberates the Dragon's Kitchen")
bd = r["progress"]["badges"]
ok(all(b in bd for b in ("traveller", "century", "constellation", "chopstick_master", "hive_breaker", "snacker", "oven_mitts")),
   "the new badges are earned (%s)" % sorted(set(b["key"] for b in C.BADGES) - set(bd)))
b = r["progress"]["badges"]
for k in ("liberator", "star_chef", "pen_pal", "king_slayer", "legend_hunter", "speedy"):
    ok(k in b, "badge " + k)
ok(st["chopsticks"] == st["chopsticks_max"] and st["chopsticks_max"] >= 15, "golden chopsticks counted (%d)" % st["chopsticks_max"])
board = G.leaderboard("kitchen-1")
ok(board["total"] == 1 and board["top"][0]["you"], "leaderboard has ana")
ok(T.levels.get(key="kitchen-1")["clears"] >= 1, "clears counted")

# Every recipe can be cooked from what the journey gives (plus replays).
prog = r["progress"]
for rec in C.RECIPES:
    for k in rec["needs"]:
        ok(any(k in L.totals(lv["data"])["items"] or any(e.get("gift") == k for e in lv["data"]["ents"]) for lv in L.LEVELS),
           "recipe %s: %s is findable" % (rec["key"], k))

ok(G.set_name("  Bun   Master ", TODAY)["me"]["name"] == "Bun Master", "name cleaned")
ok(not G.set_name("x", TODAY)["ok"], "short name refused")

# ---- admin
raises(lambda: Admin.admin_state(), anvil.server.PermissionDenied, "non-admins can't open the editor")
boss = user("admin@example.com")
anvil.users.CURRENT[0] = boss
ok(Admin.admin_whoami()["is_admin"], "the owner's email is an admin")
a = Admin.admin_state()
ok(len(a["territories"]) == 16 and sum(len(t["levels"]) for t in a["territories"]) == 118, "admin sees everything")
d = L.from_ascii(["##########", "#@..0...E#", "#........#", "#........#", "#........#", "##########"], legend={"0": "beef"},
                 goals={"meat": 1, "errands": False, "nests": False}, par=20)
r = Admin.save_level({"territory": "kitchen", "name": "Tiny Test", "data": d, "published": True})
key = r["saved"]
ok(r["ok"] and not r["errors"], "new level saved")
kl = [l for l in r["territories"][0]["levels"]]
ok(kl[-1]["key"] == key and kl[-1]["published"], "appended to the kitchen, published")
d2 = dict(d, ents=[e for e in d["ents"] if e["t"] != "exit"])
r = Admin.save_level({"key": key, "territory": "kitchen", "name": "Tiny Test", "data": d2, "published": True})
lvl = [l for l in r["territories"][0]["levels"] if l["key"] == key][0]
ok(r["errors"] and not lvl["published"] and r["note"], "a broken level is kept as a draft")
r = Admin.move_level(key, -1)
ok(r["territories"][0]["levels"][-2]["key"] == key, "level moved up")
r = Admin.save_level({"key": key, "territory": "market", "name": "Moved", "data": d, "published": True})
ok(any(l["key"] == key for l in r["territories"][1]["levels"]), "level moved to another territory")
anvil.users.CURRENT[0] = ana
s = G.get_state(TODAY)
ok(key in [l["key"] for l in s["journey"][1]["levels"]], "players see the new level")
anvil.users.CURRENT[0] = boss
r = Admin.save_territory({"name": "Noodle Bar", "emoji": "🍜", "theme": "market", "pest": "fly", "blurb": "Slurp."})
nk = r["territories"][-1]["key"]
ok(r["territories"][-1]["name"] == "Noodle Bar", "territory added")
r = Admin.delete_territory("kitchen")
ok(r["ok"] is False, "can't delete a territory with levels")
r = Admin.delete_territory(nk)
ok(all(t["key"] != nk for t in r["territories"]), "empty territory deleted")
row = T.levels.get(key="kitchen-1")
row["data"] = d
Admin.restore_level("kitchen-1")
ok(T.levels.get(key="kitchen-1")["data"]["w"] == 22, "built-in level restored")
r = Admin.delete_level(key)
ok(all(l["key"] != key for t in r["territories"] for l in t["levels"]), "level deleted")
T.levels.get(key="spice-2").delete()
ok(Admin.restore_defaults()["note"].startswith("Restored 1"), "deleted built-in level restored")
pl = Admin.list_players()
ok(pl["ok"] and any(x["email"] == "ana@example.com" and x["stars"] == 354 for x in pl["players"]), "players list")
ok(Admin.set_admin("ana@example.com", True)["ok"] and T.users.get(email="ana@example.com")["is_admin"], "made ana an admin")
ok(not Admin.set_admin("admin@example.com", False)["ok"], "can't remove own admin")
cd = Admin.clean_data({"w": 10, "h": 3, "tiles": ["#@#", "zz"], "ents": [{"t": "evil", "x": 1, "y": 1},
                                                                          {"t": "npc", "x": 1, "y": 1, "style": "x"}]})
ok(len(cd["tiles"]) == 3 and all(len(t) == 10 for t in cd["tiles"]) and cd["ents"][0]["style"] == "dumpling",
   "clean_data pads tiles and drops unknown entities")

# ---- version 2 levels: hearts, and the upgrade of unedited live levels
ok(sum(1 for lv in L.LEVELS[:18] for e in lv["data"]["ents"] if e["t"] == "pickup" and e["k"] == "heart") == 24, "24 hearts placed in the first 18 levels")
for lv in L.LEVELS:
    e2, w2 = L.check(lv["data"])
    ok(not e2 and not w2, "v2 level %s still checks clean" % lv["key"])
r1, r2 = T.levels.get(key="market-1"), T.levels.get(key="market-2")
r1["data"] = [x for x in L.LEVELS if x["key"] == "market-1"][0]["v1"]                  # as shipped in version 1
r2["data"] = dict([x for x in L.LEVELS if x["key"] == "market-2"][0]["v1"], par=99)    # edited by the admin
ok(G.upgrade_builtins() == 1, "one unedited level upgraded")
ok(any(e.get("k") == "heart" for e in T.levels.get(key="market-1")["data"]["ents"] if e["t"] == "pickup"), "it now has a heart")
ok(T.levels.get(key="market-2")["data"]["par"] == 99, "the edited level was left alone")
ok(G.upgrade_builtins() == 0, "upgrading twice does nothing")

# ---- feedback
anvil.users.CURRENT[0] = None
ok(not G.submit_feedback("bug", "hi")["ok"], "too-short feedback refused")
ok(G.submit_feedback("bug", "The roach hurt me while I was dashing!", "", {"level": "dimsum-1", "screen": "play", "junk": None})["ok"],
   "guest sends a bug report")
bo = user("bo@example.com", display_name="Bo")
anvil.users.CURRENT[0] = bo
ok(G.submit_feedback("idea", "More hats please, maybe a dragon hat.", None, {"x": 1})["ok"], "player sends an idea")
for i in range(10):
    last = G.submit_feedback("other", "spam message %d" % i)
ok(not last["ok"], "rate limit kicks in")
raises(lambda: Admin.list_feedback(), anvil.server.PermissionDenied, "players can't read feedback")
anvil.users.CURRENT[0] = boss
fb = Admin.list_feedback()
ok(fb["ok"] and fb["counts"]["new"] >= 2, "admin sees the feedback")
bug = [x for x in fb["items"] if x["kind"] == "bug"][0]
ok(bug["name"] == "Guest" and bug["context"].get("level") == "dimsum-1" and "junk" not in bug["context"], "guest report with its game info")
idea = [x for x in fb["items"] if x["kind"] == "idea"][0]
ok(idea["email"] == "bo@example.com" and idea["name"] == "Bo", "player name and email filled in")
r = Admin.set_feedback_status(bug["id"], "done", "new")
ok(all(x["id"] != bug["id"] for x in r["items"]) and r["counts"]["done"] == 1, "marked done, filtered out of New")
r = Admin.delete_feedback(idea["id"])
ok(all(x["id"] != idea["id"] for x in r["items"]), "feedback deleted")
ok("feedback_new" in Admin.admin_state()["stats"], "admin state counts new feedback")

# ---- worlds 7-16 reach an app that was seeded with only the first 6 territories
new_keys = [t["key"] for t in L.TERRITORIES[6:]]
for row in list(T.levels.search()):
    if row["territory"] is not None and row["territory"]["key"] in new_keys:
        row.delete()
for row in list(T.territories.search()):
    if row["key"] in new_keys:
        row.delete()
T.levels.get(key="spice-3").delete()  # an admin deleted an old built-in on purpose
ok(len(T.territories.search()) == 6, "simulated an older install with 6 territories")
G._UPGRADED[0] = False
G.ensure_seeded()
ok(len(T.territories.search()) == 16 and len(T.levels.search(territory=T.territories.get(key="dragon"))) == 10,
   "the new worlds and their levels are added on the next load")
ok(T.levels.get(key="spice-3") is None, "a deliberately deleted old level stays deleted")
ok(T.territories.get(key="noodle")["position"] == 6.0, "new worlds come after the first six")
G._UPGRADED[0] = False
G.ensure_seeded()
ok(len(T.levels.search()) == 117, "seeding twice adds nothing")

# ---- bonuses, knobs and coin bags are capped by what a level holds
bag_lv = next(lv for lv in L.LEVELS if any(e["t"] == "pickup" and e["k"] == "bag" for e in lv["data"]["ents"]))
tb = L.totals(bag_lv["data"])
ok(tb["coins"] >= C.BAG_COINS and tb["bonuses"] >= 1, "a coin bag counts as 5 coins and a bonus")
ok(L.totals(next(lv for lv in L.LEVELS if lv["key"] == "dragon-10")["data"])["kings"] == 2, "the final level has two bosses")
q = G.new_progress()
q["levels"] = {lv["key"]: {"stars": [True, False, False], "best": None, "chop": False, "clears": 1} for lv in L.LEVELS}
jr = G.journey()
q2, rep = G.apply_finish(G.normalize(q), G._level_row(bag_lv["key"], jr), jr, win(bag_lv["key"], {"knobs": 999, "bonuses": 999}), dt.date.today())
ok(q2["stats"]["bonuses"] == tb["bonuses"] and q2["stats"]["knobs"] <= 3 * tb["knobs"], "bonus and knob stats are capped")
raises(lambda: G.apply_finish(G.normalize(q), G._level_row("dragon-10", jr), jr, win("dragon-10", {"kings": 1}), dt.date.today()),
       G.GameError, "both bosses must be beaten")

# ---- offline play and additive sync (the browser runs the shared rules, then sends rules.diff to sync)
from app import rules as R  # noqa: E402

jr = G.journey()
order = [lv["key"] for t in jr for lv in t["levels"]]
D = dt.date.today()


def play(prog, keys):
    """Win levels on the device (as the browser does, offline or not); returns progress and the finishes list."""
    fin = []
    for k in keys:
        prog, rep = R.apply_finish(prog, R.level_of(k, jr), jr, win(k), D)
        fin.append({"level": k, "time": rep["time"]})
    return prog, fin


dev = user("dev@example.com")
anvil.users.CURRENT[0] = dev
base = G.get_state(TODAY)["progress"]
# Phone, online: 10 levels, synced.
phone, fin = play(R.normalize(base), order[:10])
r = G.sync(R.diff(base, phone), "sync-1", fin, TODAY)
ok(r["ok"] and r["report"]["applied"] and r["status"]["clears"] == 10, "phone online: 10 levels synced")
base = phone = r["progress"]
coins_10 = base["coins"]
# Phone goes offline and plays levels 11-20 on the device only.
phone, fin_off = play(R.normalize(phone), order[10:20])
# Computer, online: 15 more levels (11-25) straight on the server.
for k in order[10:25]:
    rr = G.finish_level(k, win(k), TODAY)
    if not rr["ok"]:
        ok(False, "computer finish %s: %s" % (k, rr["error"]))
pc = G.get_state(TODAY)["progress"]
ok(R.status(pc, jr)["clears"] == 25, "computer: 25 levels on the account")
# Phone back online: its offline play is added on top.
d = R.diff(base, phone)
r = G.sync(d, "sync-2", fin_off, TODAY)
acc = r["progress"]
ok(r["status"]["clears"] == 25, "after the phone syncs: 25 levels done (5 further than the phone had)")
ok(all(acc["levels"][k]["clears"] == 2 for k in order[10:20]), "levels 11-20 count as played twice")
ok(all(acc["levels"][k]["clears"] == 1 for k in order[:10] + order[20:25]), "the other levels played once")
ok(acc["stats"]["runs"] == 35, "35 runs in total (10 + 10 + 15): %d" % acc["stats"]["runs"])
ok(acc["coins"] == pc["coins"] + (phone["coins"] - coins_10), "coins earned offline are added")
again = G.sync(d, "sync-2", fin_off, TODAY)
ok(not again["report"]["applied"] and again["progress"]["stats"]["runs"] == 35, "a retried sync is not added twice")
ok(G.sync(R.diff(acc, acc), "sync-3", [], TODAY)["progress"]["stats"]["runs"] == 35, "an empty sync changes nothing")
ok(G.leaderboard(order[12])["total"] >= 1, "levels won offline reach the leaderboard")

# A guest's progress on the device, added to the account when the player says yes.
guest, _ = play(R.new_progress(), order[:3])
local = R.add_progress(R.normalize(acc), guest)
r = G.sync(R.diff(acc, local), "sync-guest", [], TODAY)
ok(r["progress"]["levels"][order[0]]["clears"] == 2 and r["progress"]["stats"]["runs"] == 38, "guest progress added on top")

# The daily box, spending, cleaning.
acc = r["progress"]
yday = D - dt.timedelta(days=1)
dev_off = R.normalize(acc)
dev_off["daily"] = {"last": None, "streak": 0}
base_off = R.normalize(dev_off)
dev_off, _rep = R.apply_daily(dev_off, jr, yday)
srv = R.normalize(acc)
srv["daily"] = {"last": None, "streak": 0}
srv, _rep = R.apply_daily(srv, jr, D)
m = R.merge(srv, R.diff(base_off, dev_off))
ok(m["daily"]["last"] == D.isoformat(), "a box opened offline yesterday doesn't move today's box back")
ok(m["stats"]["dailies"] == srv["stats"]["dailies"] + 1, "both boxes count")
ok(R.daily_items(D) == R.daily_items(D) and R.market_offers(D) == R.market_offers(D), "daily box and market are the same everywhere")
spent = R.normalize(acc)
spent["coins"] = 0
ok(R.merge(R.normalize(acc), R.diff(acc, spent))["coins"] == 0, "coins spent offline come off (never below zero)")
bad = R.clean_delta({"coins": 10 ** 9, "levels": {"nope": {"clears": 5}}, "pantry": {"unknown": 3}}, set(order))
ok(bad["coins"] == 10 ** 6 and not bad["levels"] and not bad["pantry"], "deltas from the browser are cleaned and capped")
ok(R.is_empty(R.diff(acc, acc)), "no change, no delta")
w = G.get_world(TODAY)
ok(w["ok"] and len(w["journey"]) == len(jr) and w["journey"][0]["_postcard"], "get_world gives the journey for offline play")
ok(__import__("json").loads(G._world_text()) == w["journey"], "the web address serves the same journey")
real_journey = G.journey
G.journey = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("the levels were read one by one again"))
ok(G.get_world(TODAY)["journey"] == w["journey"], "the second player gets the ready-made journey")
G.journey = real_journey
G.app_tables.levels.get(key="kitchen-1")["name"] = "Changed"
ok(G.get_world(TODAY)["journey"][0]["levels"][0]["name"] != "Changed", "(the copy really is what is served)")
G.world_changed()
ok(G.get_world(TODAY)["journey"][0]["levels"][0]["name"] == "Changed", "an admin's change drops the copy")
G.app_tables.levels.get(key="kitchen-1")["name"] = w["journey"][0]["levels"][0]["name"]
G.world_changed()

# ---- New Dawn: names, streak saver, skips, costumes, remix, friend runs, the level maker, save codes
import math  # noqa: E402
from app import Lifetime, Maker, Runs  # noqa: E402
anvil.users.CURRENT[0] = None
ok(G.public_name(T.users.add_row(email="lea.martin@example.com", display_name="lea.martin")) == "A busy bun"
   and G.public_name(user("x1@example.com", display_name="Kiki")) == "Kiki", "names never come from an email address")
d0 = dt.date(2026, 12, 1)
bx = R.new_progress()
for i in range(3):
    bx, rep = R.apply_daily(bx, jr, d0 + dt.timedelta(days=i))
bx, rep = R.apply_daily(bx, jr, d0 + dt.timedelta(days=4))
ok(rep["streak"] == 4 and rep["saved"] and bx["daily"]["savers"] == 0, "a streak saver covers one missed box")
again, rep = R.apply_daily(R.normalize(bx), jr, d0 + dt.timedelta(days=6))
ok(rep["streak"] == 1 and not rep["saved"], "without a saver a missed day starts again")
for i in (5, 6, 7):
    bx, rep = R.apply_daily(bx, jr, d0 + dt.timedelta(days=i))
ok(rep["streak"] == 7 and bx["daily"]["savers"] == 1, "the 7th box in a row brings a new saver")
old = R.normalize({"daily": {"last": "2026-12-03", "streak": 5}, "coins": 7})
ok(old["daily"]["streak"] == 5 and old["coins"] == 7 and old["costume"] == "none" and old["skips"] == [] and old["remix"]["weeks"] == [],
   "an old save keeps everything and gets the new fields")
bare = R.clean_delta({"daily": {"last": "2026-12-04", "streak": 6}})
ok("savers" not in bare["daily"] and R.merge(old, bare)["daily"] == {"last": "2026-12-04", "streak": 6, "savers": 1}, "a page from before the saver still syncs")

w1 = [lv["key"] for lv in jr[0]["levels"]]
w2 = jr[1]["levels"][0]["key"]
sk = R.new_progress()
before = R.status(sk, jr)["unlocked"]
sk, _r = R.apply_skip(sk, w1[0], jr)
ok(before == [w1[0]] and R.status(sk, jr)["unlocked"] == w1[:2] and not R.status(sk, jr)["clears"], "a skip opens the next level and clears nothing")
raises(lambda: R.apply_skip(R.new_progress(), w1[2], jr), R.GameError, "only an open level can be skipped")
sk, _r = R.apply_skip(sk, w1[1], jr)
sk, _r = R.apply_skip(sk, w1[2], jr)
ok(w2 in R.status(sk, jr)["unlocked"] and not R.status(sk, jr)["cleared"], "skipping a world's last level opens the next world, not cleared")
sk, _r = play(sk, w1)
ok(R.status(sk, jr)["cleared"] == [jr[0]["key"]], "skipped levels can be won later")
dl = R.clean_delta(R.diff(R.new_progress(), sk), {k: 3.0 for k in order})
ok(R.merge(R.new_progress(), dl)["skips"] == w1 and not R.is_empty({"skips": ["a"]}), "skips travel through diff, clean and merge")

anvil.secrets.SECRETS["stripe_secret_key"] = "sk_test_abc123"
cam = user("cam@example.com", display_name="Kiki")
anvil.users.CURRENT[0] = cam
raises(lambda: R.apply_costume(R.new_progress(), "panda", False), R.GameError, "a costume needs the Play Pass on the device")
cs, _r = R.apply_costume(R.new_progress(), "panda", True)
dl = R.diff(R.new_progress(), cs)
ok(R.merge(R.new_progress(), R.clean_delta(dl))["costume"] == "panda" and R.clean_delta({"costume": "hack"})["costume"] is None, "a costume travels through diff, clean and merge")
r = G.sync(dl, "cos-1", [], TODAY)
ok(r["progress"]["costume"] == "none", "the server takes an unpaid costume off")
pay = T.lifetime_purchases.add_row(user=cam, email="cam@example.com", status="granted")
r = G.sync(dl, "cos-2", [], TODAY)
ok(r["progress"]["costume"] == "panda" and Runs.look_of(None, {"costume": "bee"})["costume"] == "bee", "with the Play Pass it stays")
pay["status"] = "refunded"
ok(G.get_state(TODAY)["progress"]["costume"] == "none" and Runs.look_of(None, {"costume": "bee"})["costume"] == "none", "after a refund it goes")
del anvil.secrets.SECRETS["stripe_secret_key"]

D1 = dt.date(2026, 12, 26)
if C.REMIX_LEVELS:
    rx = R.remix_of(D1, jr)
    ok(rx["week"] == "2026-12-21" and rx["no"] == 1 and rx == R.remix_of(dt.date(2026, 12, 21), jr), "one remix from Monday to Sunday")
    rules_seen = [R.remix_of(D1 + dt.timedelta(days=7 * i), jr)["rule"]["key"] for i in range(12)]
    ok(all(a != b for a, b in zip(rules_seen, rules_seen[1:])) and len(set(rules_seen)) == len(C.REMIX_RULES), "the rules take turns")
    proven = dict(C.REMIX_LEVELS)
    ok(len(proven) >= 20 and all(R.data_hash(lv["data"]) == proven[lv["key"]] for lv in L.LEVELS if lv["key"] in proven), "the proven levels are the shipped ones")
    ok(all(not L.check(R.remix_data(lv["data"], "mirror"))[0] for lv in L.LEVELS if lv["key"] in proven), "a mirrored level still passes the checks")
    rl = R.level_of(rx["level"], jr)
    rp, rep = R.apply_remix(R.new_progress(), rl, jr, dict(win(rx["level"]), time=60.0), D1)
    rp, rep2 = R.apply_remix(rp, rl, jr, dict(win(rx["level"]), time=50.0), D1)
    ok(rep["coins"] == 60 and rep2["coins"] == 0 and rp["remix"]["best"]["time"] == 50.0 and not R.status(rp, jr)["clears"], "a remix pays once a week and clears nothing")
    dl = R.clean_delta(R.diff(R.new_progress(), rp))
    ok(R.merge(R.new_progress(), dl)["remix"] == rp["remix"], "the remix travels through diff, clean and merge")
    tw = R.week_of(dt.datetime.now(dt.timezone.utc).date())
    rk = R.remix_of(tw, jr)["level"]
    rr = Runs.remix_submit(tw.isoformat(), dict(win(rk), time=300.0, hearts=4))
    ok(rr["ok"] and rr["you"]["name"] == "Kiki" and rr["total"] == 1, "a remix time goes on the week's board %s" % rr)
    ok(not Runs.remix_submit(tw.isoformat(), dict(win(rk), time=3.1))["ok"], "an impossible remix time doesn't")
else:
    ok(False, "REMIX_LEVELS is empty: run tools/live/remix_proof.mjs")


def walk(points, speed=4.0):
    """A recorded run along straight lines between points (what the engine's recorder writes)."""
    pts, cur = [points[0]], points[0]
    for q in points[1:]:
        n = max(1, int(math.ceil(math.hypot(q[0] - cur[0], q[1] - cur[1]) / (speed / 10))))
        pts += [(cur[0] + (q[0] - cur[0]) * i / n, cur[1] + (q[1] - cur[1]) * i / n) for i in range(1, n + 1)]
        cur = q
    ints = [(round(x * 16), round(y * 16)) for x, y in pts]
    return "%d,%d;" % ints[0] + "".join(chr(79 + b[0] - a[0]) + chr(79 + b[1] - a[1]) for a, b in zip(ints, ints[1:])), (len(pts) - 1) / 10.0


mk = {"w": 14, "h": 8, "tiles": ["#" * 14] + ["#" + "." * 12 + "#"] * 6 + ["#" * 14], "goals": {"meat": 1, "errands": False, "nests": False}, "par": 30,
      "ents": [{"t": "start", "x": 1, "y": 1}, {"t": "exit", "x": 12, "y": 6}, {"t": "item", "k": sorted(C.MEATS)[0], "x": 6, "y": 1},
               {"t": "npc", "style": "tofu", "name": "call 555", "wants": sorted(C.MEATS)[0], "count": 1, "say": "hello stranger", "x": 3, "y": 5}]}
good, secs = walk([(1.5, 1.5), (6.5, 1.5), (12.3, 1.6), (12.4, 6.3)])
res = {"time": secs, "picked": {sorted(C.MEATS)[0]: 1}, "run": good}
ok(Runs.check_run(mk, good, secs) is None, "a real path passes (%s)" % Runs.check_run(mk, good, secs))
ok(Runs.check_run(mk, good, secs - 2) and Runs.check_run(mk, walk([(1.5, 1.5), (12.4, 6.3)], 40)[0], 0.3)
   and Runs.check_run(mk, walk([(1.5, 1.5), (1.5, -1.0), (12.4, 6.3)])[0], 5) and Runs.check_run(mk, "junk", 5), "a wrong time, a jump, a wall and junk don't")
r = Maker.maker_share("Bao's first maze", mk, "garden", res)
ok(r["ok"] and len(r["token"]) == 9, "a finished level can be shared (%s)" % r.get("error"))
g1 = Maker.maker_get(r["token"])
npc = [e for e in g1["data"]["ents"] if e["t"] == "npc"][0]
ok(npc["name"] == "Tofu" and npc["say"] == "" and "cam" not in str(g1).lower(), "neighbours use set names, and nothing says who made it")
ok(not Maker.maker_share("Bao's first maze", mk, "garden", dict(res, run=""))["ok"], "no proof, no link")
ok(not Maker.maker_share("call 5551234567", mk, "garden", res)["ok"] and not Maker.maker_share("sh1t level", mk, "garden", res)["ok"]
   and Runs.clean_name("a@b.com") is None and Runs.clean_name("www site com") is None and Runs.clean_name("Essex Bun") == "Essex Bun", "names are filtered")
big = dict(mk, ents=mk["ents"] + [{"t": "pest", "k": "ant", "x": 2 + i % 9, "y": 3 + i // 9} for i in range(15)])
ok("pests" in Maker.maker_share("Too many", big, "garden", res)["error"], "content limits")
coins = G._load(cam)["coins"]
Maker.maker_played(r["token"], True)
ok(G._load(cam)["coins"] == coins and Maker.maker_get(r["token"])["wins"] == 1, "playing a shared level pays nothing")
anvil.users.CURRENT[0] = None
ok(not Maker.maker_delete(r["token"], "nope")["ok"] and Maker.maker_get(r["token"])["ok"], "a stranger can't delete it")
Maker.maker_report(r["token"]); Maker.maker_report(r["token"])
ok(Maker.maker_get(r["token"])["ok"], "one visitor counts as one report")
anvil.server.session = type(anvil.server.session)()  # another visitor
ok(Maker.maker_report(r["token"])["hidden"] and not Maker.maker_get(r["token"])["ok"], "a second visitor's report hides it")
raises(Maker.admin_made_levels, Exception, "only admins see the reported levels")
anvil.users.CURRENT[0] = user("boss2@example.com", is_admin=True)
ok(Maker.admin_made_levels()[0]["status"] == "hidden" and Maker.admin_made_set(r["token"], "keep")[0]["status"] == "live", "an admin can put it back")
anvil.users.CURRENT[0] = None
ok(Maker.maker_delete(r["token"], r["key"])["ok"] and not Maker.maker_get(r["token"])["ok"], "the maker's key deletes it")

lvrow = T.levels.add_row(key="t-run", territory=T.territories.search()[0], name="Run", data=mk, published=True, updated=now, builtin=False, clears=0, position=99.0)
f = Runs.run_share("t-run", secs, good, "", {"hat": "party", "costume": "none"})
got = Runs.run_get(f["token"])
ok(f["ok"] and got["name"] == "A friend" and got["run"] == good and set(got) == {"ok", "level", "name", "time", "run", "look", "ends", "raced", "beaten"}, "a friend's run by link, no other data")
ok(not Runs.run_share("t-run", secs, good, "me@x.com")["ok"] and not Runs.run_share("t-run", 3.2, good)["ok"], "no email as a name, no impossible time")
ok(Runs.run_mine({f["token"]: f["key"]})["runs"][0]["token"] == f["token"] and not Runs.run_mine({f["token"]: "x"})["runs"], "only the key's holder sees it in the list")
T.friend_runs.get(token=f["token"])["ends"] = now - dt.timedelta(days=1)
ok(not Runs.run_get(f["token"])["ok"], "a run ends after its date")
f = Runs.run_share("t-run", secs, good, "Bo")
ok(len(T.friend_runs.rows) == 1 and Runs.run_delete(f["token"], f["key"])["ok"] and not T.friend_runs.rows, "old runs are tidied away, and a run can be deleted")
code = Runs.save_code_make(acc)
opened = Runs.save_code_open(code["code"].upper())
ok(code["ok"] and opened["progress"]["levels"] == R.normalize(acc)["levels"] and not Runs.save_code_open("aaaaa-aaaaa")["ok"], "a save code brings a guest's game back")
lvrow.delete()

print("\nALL OK" if not FAILS else "\n%d FAILED" % len(FAILS))
sys.exit(1 if FAILS else 0)
