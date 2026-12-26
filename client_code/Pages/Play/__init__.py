from anvil import *
from anvil.js import window

from ._anvil_designer import PlayTemplate
from ... import Catalog as C
from ... import bun, extras, flows, router

BACK = {"dish": ("daily", "🍽️ Daily Dish"), "remix": ("remix", "🔀 Weekly remix"), "race": ("race", "🏁 The race"),
        "made": ("made", "🛠️ Back")}


class Play(PlayTemplate):
    """#play/<level>: the level running in the canvas engine (Components/Stage). The intro card first; pause, lose and
    results are dialog Forms; a win is scored on the device by the shared rules (bun.act) and synced.
    #play/first = the next level to play. A new player's first level, a retry and a level opened from its card on the map
    start at once, without another card.

    Other ways to play (self.kind), all without Grandma's help:
      #play/dish           today's Daily Dish (the twist's perks and hearts for everyone)
      #play/remix          the weekly remix (one funny rule, 4 hearts and no perks for everyone)
      #play/race/<token>   a friend's run as a see-through bun; the win also counts as a normal win if the level is open
      #play/made/<token>   a level somebody made; it gives no coins, stars, badges or board places

    Help: Grandma's (+1 heart, a shield) after two losses in a row; after three also calmer pests, or skipping the level.
    A win with help scores normally but stays off the leaderboard and can't be shared as a race."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.key = args[0] if args else None
        self.tok = args[1] if len(args) > 1 else None
        self.kind = self.key if self.key in BACK else "level"
        self.sp: dict = {}  # what the special kinds need: the dish, the remix, the race or the made level
        self.perks: list = []
        self.extra: dict = {}
        self.assist = self.calm = self.quick = False
        self._f = None
        self._pause_open = False
        self._live = True
        help_for, quick = bun.st.get("assist_for"), bun.st.get("quick")
        bun.st["assist_for"] = bun.st["quick"] = None
        if not (bun.ensure() and self.key):
            return
        self.quick = quick == self._address()
        if self.kind != "level":
            getattr(self, "_" + self.kind)()
            return
        if self.key == "first":
            self.key = bun.next_level() or (bun.all_levels()[0][1]["key"] if bun.all_levels() else None)
        self._f = bun.find_level(self.key) if self.key else None
        if self._f and not bun.is_unlocked(self.key):
            bun.toast("🔒 Finish the level before this one first.")
            self._f = None
        if self._f:
            self.perks = bun.st["status"].get("perks") or []
            if help_for and help_for[0] == self.key:
                self.assist, self.calm = True, help_for[1]
                self.extra = {"assist": True, "slow": C.CALM_PESTS if self.calm else 0}
            else:
                self.extra = {"record": True}
            clears, runs = bun.st["status"].get("clears"), (bun.st["progress"]["stats"] or {}).get("runs")
            if not clears and not runs:
                self.quick = True
            if self.quick and (clears or 0) < 3:
                self.extra["hint"] = [extras.how_to(), extras.goals_line(self._f[1]["data"])]

    def _address(self):
        return "/".join(x for x in (self.key, self.tok) if x)

    # ---- the special kinds: self.sp, self._f = (territory, level), perks and stage options
    def _dish(self):
        d = self.sp = bun.dish() or {}
        if d:
            self._f = (d["t"], d["l"])
            self.perks = d["twist"]["perks"]
            self.extra = {"hearts": d["twist"]["hearts"]} if d["twist"]["hearts"] else {}

    def _remix(self):
        rx = self.sp = extras.remix() or {}
        if rx:
            rule = rx["rule"]
            self._f = (rx["t"], dict(rx["l"], data=rx["data"]))
            self.extra = {"hearts": rx["hearts"], "rule": rule["key"], "badge": {"emoji": rule["emoji"], "text": rule["name"]}}

    def _race(self):
        r = self.sp = extras.race(self.tok)
        self._f = bun.find_level(r.get("level")) if r.get("ok") else None
        if self._f:
            self.perks = bun.st["status"].get("perks") or []
            lk = r.get("look") or {}
            self.extra = {"record": True, "ghost": {"run": r["run"], "name": r["name"], "hat": lk.get("hat") or "none",
                                                    "costume": lk.get("costume") or "none"}}

    def _made(self):
        r = self.sp = extras.made(self.tok)
        if r.get("ok"):
            lv = {"key": "made", "name": r["name"], "data": r["data"]}
            self._f = ({"key": "made", "name": "A level for you", "emoji": "🛠️", "theme": r["theme"], "levels": [lv]}, lv)

    def _label(self):
        rx = self.sp
        return {"level": None, "dish": None, "made": "🛠️ A level for you",
                "race": "🏁 Race against %s" % rx.get("name"),
                "remix": "🔀 Weekly remix #%s" % rx.get("no")}[self.kind]

    @handle("", "show")
    def form_show(self, **event_args):
        if not self._f:
            if self.sp.get("error"):
                bun.toast(self.sp["error"], "err")
            window.setTimeout(lambda: router.go(BACK[self.kind][0] if self.kind in ("dish", "remix") else "journey"), 0)
            return
        t, l = self._f
        bun.music(t.get("theme") or "menu")
        self.stage.mount(l["data"], t["theme"], self.perks, bun.st["progress"].get("hat"), self._event, self.extra)
        if self.kind == "made" and bun.online():
            window.setTimeout(lambda: bun._try("maker_played", self.tok, False), 0)
        if self.quick:
            self.stage.start()
            return
        from ...Dialogs.Start import Start
        note = None
        if self.kind == "remix":
            note = (self.sp["rule"]["emoji"], "%s: %s" % (self.sp["rule"]["name"], self.sp["rule"]["desc"]))
        elif self.kind == "race":
            note = ("🏁", "%s needed %s. Their see-through bun rolls along with you." % (self.sp["name"], bun.fmt_clock(self.sp["time"])))
        start = Start(t=t, l=l, label=self._label(), perks=None if self.kind in ("level", "race") else self.perks,
                      dish=self.sp if self.kind == "dish" else None, assist=self.assist, calm=self.calm, note=note,
                      back=None if self.kind == "level" else "Back")
        if flows.dialog(start, closable=False) == "go":
            self.stage.controls()  # the card may have changed them
            self.stage.start()
        else:
            self.back_to_map()

    def leave(self):
        self._live = False
        self.stage.destroy()

    def back_to_map(self, key=None):
        if self.kind != "level":
            router.go(BACK[self.kind][0], self.tok)
            return
        key = key or self.key
        bun.st["focus"] = key
        bun.st["world"] = bun.world_of_level(key) or bun.st["world"]
        router.go("journey")

    def _event(self, name, data):
        if not self._live:
            return
        if name == "pause":
            self.pause_menu()
        elif name == "win":
            getattr(self, "win_" + self.kind)(data)
        elif name == "lose":
            self.lose(info=data)

    def pause_menu(self):
        if self._pause_open:
            return
        self._pause_open = True
        self.stage.pause()
        from ...Dialogs.Pause import Pause
        t, l = self._f or ({}, {})
        r = flows.dialog(Pause(t=t, l=l, label=self._label(), on_controls=self.stage.controls,
                               quit_text=None if self.kind == "level" else "Stop playing"))
        self._pause_open = False
        if r == "restart":
            self._again(self.assist, self.calm)
        elif r == "quit":
            self.back_to_map()
        else:
            self.stage.resume()

    def _again(self, assist=False, calm=False):
        """Play the same thing again, at once; Grandma's help carries over when asked."""
        if assist and self.kind == "level":
            bun.st["assist_for"] = (self.key, bool(calm))
        bun.st["quick"] = self._address()
        router.show()

    def lose(self, message=None, info=None):
        from ...Dialogs.Lose import Lose
        offer = more = skip = False
        if info is not None and self.kind == "level":
            losses = bun.note_loss(self.key)
            helpful = bun.assist_on()
            offer = helpful and losses >= 2 and not self.assist
            more = helpful and losses >= C.HELP_AFTER and not self.calm
            skip = helpful and losses >= C.HELP_AFTER and not bun.level_rec(self.key)["stars"][0]
        r = flows.dialog(Lose(message=message, info=info, offer_help=offer, offer_more=more, can_skip=skip,
                              back=BACK[self.kind][1] if self.kind != "level" else None), closable=False)
        if r == "assist":
            self._again(True)
        elif r == "calm":
            self._again(True, True)
        elif r == "skip":
            self.skip()
        elif r == "retry":
            self._again(self.assist, self.calm)
        else:
            self.back_to_map()

    def skip(self):
        order = [l["key"] for _t, l in bun.all_levels()]
        r = bun.act("skip_level", self.key)
        i = order.index(self.key) + 1
        if r.get("ok") and i < len(order) and bun.is_unlocked(order[i]):
            bun.toast("⏭ On to the next one. The skipped level waits on the map.")
            bun.st["open"] = order[i]
            self.back_to_map(order[i])
        else:
            self.back_to_map()

    def _saved(self, r):
        """False (and a card to try again) when the result could not be scored."""
        if r and r.get("ok"):
            return True
        self.lose((r or {}).get("error") or "Your result could not be saved.")
        return False

    # ---- wins
    def win_level(self, data):
        result = data.get("result") or {}
        prev_rec = dict(bun.level_rec(self.key))
        r = bun.act("finish_level", self.key, result, assisted=self.assist)
        if not self._saved(r):
            return
        from ...Dialogs.Results import Results
        shown, a = False, "share"
        res = None
        while a == "share" and self._live:
            res = Results(key=self.key, report=r["report"], found=data.get("found"), total=data.get("totalItems"), prev=prev_rec,
                          assisted=self.assist, run=result.get("run"), quiet=shown)
            shown = True
            a = flows.dialog(res, closable=False)
            if a == "share":
                flows.share_run(self.key, result)
        if res is None or not self._live:
            return
        if a == "next" and res.next_key:
            bun.st["open"] = res.next_key
            self.back_to_map(res.next_key)
        elif a == "replay":
            self._again()  # a replay is solo: try it for the leaderboard
        elif a == "auth":
            self.back_to_map()
            flows.sign_in("signup")
        else:
            self.back_to_map()

    def win_dish(self, data):
        result = data.get("result") or {}
        r = bun.act("finish_dish", self.sp["level"], result)
        if not self._saved(r):
            return
        from ...Dialogs.DishResults import DishResults
        res = DishResults(dish=self.sp, report=r["report"], result=result, found=data.get("found"),
                          total=data.get("totalItems"))
        self._after(flows.dialog(res, closable=False))

    def win_remix(self, data):
        result = data.get("result") or {}
        r = bun.act("finish_remix", self.sp["level"], result)
        if not self._saved(r):
            return
        from ...Dialogs.RunEnd import RunEnd
        self._after(flows.dialog(RunEnd(kind="remix", sp=self.sp, report=r["report"], result=result), closable=False))

    def win_race(self, data):
        result = data.get("result") or {}
        rep = {"time": result.get("time")}
        key = self.sp["level"]
        if bun.is_unlocked(key):  # it is a normal win too
            r = bun.act("finish_level", key, result)
            if r.get("ok"):
                rep = r["report"]
        from ...Dialogs.RunEnd import RunEnd
        a = flows.dialog(RunEnd(kind="race", sp=self.sp, report=rep, result=result, tok=self.tok), closable=False)
        if a == "share":
            flows.share_run(key, result)
            a = None
        self._after(a)

    def win_made(self, data):
        result = data.get("result") or {}
        from ...Dialogs.RunEnd import RunEnd
        a = flows.dialog(RunEnd(kind="made", sp=self.sp, report={"time": result.get("time")}, result=result, tok=self.tok), closable=False)
        if a == "maker":
            router.go("maker")
            return
        self._after(a)

    def _after(self, a):
        if not self._live:
            return
        if a == "replay":
            self._again()
        elif a == "auth":
            self.back_to_map()
            flows.sign_in("signup")
        else:
            self.back_to_map()
