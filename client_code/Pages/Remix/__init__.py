from anvil import *
from anvil.js import window

from ._anvil_designer import RemixTemplate
from ... import bun, extras, flows, router
from ..Daily import board_lines


class Remix(RemixTemplate):
    """#remix: this week's old level with one funny rule, the same for everyone from Monday to Sunday, and its board."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        ok = bun.ensure()
        bun.music("menu")
        rx = self.rx = extras.remix() if ok else None
        self.empty_box.visible, self.remix_part.visible = rx is None, rx is not None
        if rx is None:
            return
        dn, rule = self.dom_nodes, rx["rule"]
        dn["title"].textContent = "Weekly remix #%d" % rx["no"]
        dn["rule_em"].textContent, dn["rule_name"].textContent, dn["rule_desc"].textContent = rule["emoji"], rule["name"], rule["desc"]
        dn["where"].textContent = "%s %s" % (rx["t"]["emoji"], rx["t"]["name"])
        dn["lvname"].textContent = rx["l"]["name"]
        left = extras.days_left(rx["week"])
        dn["left"].textContent = "A new remix comes on Monday (%d day%s)." % (left, "" if left == 1 else "s")
        best = extras.remix_best()
        dn["best"].textContent = ("Your best this week: " + bun.fmt_clock(best["time"]) if best
                                  else "First win this week: +60 🪙. Everybody plays with 4 hearts and no perks.")
        self.goals_panel.items = [{"e": e, "t": t} for e, t in bun.goals(rx["data"], bun.level_info(rx["data"]))]
        self.guestbar.visible = bun.st["guest"]
        self.board_panel.items = [{"rank": None, "name": "Loading this week's board…"}]

    @handle("", "show")
    def form_show(self, **event_args):
        if not self.rx:
            return
        self.thumb.show(self.rx["data"], self.rx["t"]["theme"], max(200, min(460, int(window.innerWidth) - 64)))
        b = extras.remix_board(self.rx["week"])
        self.board_panel.items = [dict(r, name=r["name"].replace("today", "this week")) if r.get("rank") is None else r
                                  for r in board_lines(b, bun.st["guest"])]

    @handle("play_button", "click")
    def play_button_click(self, **event_args):
        router.go("play", "remix")

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        flows.sign_in("signup")
