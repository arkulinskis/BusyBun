from anvil import *
from anvil.js import window

from ._anvil_designer import RaceTemplate
from ... import bun, extras, router, state


class Race(RaceTemplate):
    """#race/<token>: a friend's run, ready to race. #race: how it works and the links you shared (send again, delete)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.tok = args[0] if args else None
        ok = bun.ensure()
        bun.music("menu")
        r = self.r = extras.race(self.tok) if ok and self.tok else {}
        self._f = bun.find_level(r.get("level")) if r.get("ok") else None
        self.race_part.visible = bool(self._f)
        self.gone_box.visible = bool(self.tok) and not self._f
        self.how_part.visible = not self.tok
        dn = self.dom_nodes
        if self.gone_box.visible:
            dn["gone"].textContent = r.get("error") or "This race doesn't exist any more."
        if self._f:
            t, l = self._f
            dn["title"].textContent = "Can you beat %s?" % r["name"]
            dn["where"].textContent = "%s %s: %s" % (t["emoji"], t["name"], l["name"])
            dn["time"].textContent = bun.fmt_clock(r["time"])
            dn["facts"].textContent = "Works until %s.%s" % (r["ends"], " Raced %d time%s, beaten %d." % (
                r["raced"], "" if r["raced"] == 1 else "s", r["beaten"]) if r["raced"] else "")
            self.goals_panel.items = [{"e": e, "t": x} for e, x in bun.goals(l["data"], bun.level_info(l["data"]))]
            lk = r.get("look") or {}
            self.pv.show(lk.get("hat"), 120, {"costume": lk.get("costume") or "none"})

    @handle("", "show")
    def form_show(self, **event_args):
        if self._f:
            self.thumb.show(self._f[1]["data"], self._f[0]["theme"], max(200, min(460, int(window.innerWidth) - 64)))
        self.draw_mine()

    def draw_mine(self):
        self.mine_part.visible = False
        if not bun.online() or not (extras.keys("runs") or not bun.st["guest"]):
            return
        r = bun.call("run_mine", extras.keys("runs"))
        rows = [x for x in (r or {}).get("runs") or [] if bun.find_level(x["level"])]
        self.mine_panel.items = [dict(x, host=self) for x in rows]
        self.mine_part.visible = bool(rows)

    def delete_run(self, tok):
        if not confirm("Delete this link? The race stops working for everybody who has it.",
                       buttons=[("Keep it", False), ("Delete", True)], role="app-dialog"):
            return
        r = bun.call("run_delete", tok, extras.keys("runs").get(tok))
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or "That didn't work.", "error")
            return
        extras.drop_key("runs", tok)
        bun.toast("Link deleted.")
        self.draw_mine()

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        router.go("play", "race", self.tok)

    @handle("journey_button", "click")
    def journey_button_click(self, **event_args):
        router.go("journey")
