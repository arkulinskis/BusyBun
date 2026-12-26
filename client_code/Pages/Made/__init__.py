from anvil import *
from anvil.js import window

from ._anvil_designer import MadeTemplate
from ... import bun, extras, router


class Made(MadeTemplate):
    """#made/<token>: a level somebody made and sent you. Playing it is just for fun: no coins, stars or boards."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.tok = args[0] if args else None
        bun.ensure()
        bun.music("menu")
        r = self.r = extras.made(self.tok)
        ok = bool(r.get("ok"))
        self.level_part.visible, self.gone_box.visible = ok, not ok
        dn = self.dom_nodes
        if not ok:
            dn["gone"].textContent = r.get("error") or "This level isn't there any more."
            return
        dn["title"].textContent = r["name"]
        dn["time"].textContent = "The maker finished it in %s." % bun.fmt_clock(r["time"])
        dn["plays"].textContent = "Won %d time%s so far." % (r["wins"], "" if r["wins"] == 1 else "s") if r["wins"] else "Nobody else has won it yet."
        self.goals_panel.items = [{"e": e, "t": x} for e, x in bun.goals(r["data"], bun.level_info(r["data"]))]

    @handle("", "show")
    def form_show(self, **event_args):
        if self.r.get("ok"):
            self.thumb.show(self.r["data"], self.r["theme"], max(200, min(460, int(window.innerWidth) - 64)))

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        router.go("play", "made", self.tok)

    @handle("maker_button", "click")
    def maker_button_click(self, **event_args):
        router.go("maker")

    @handle("gone_button", "click")
    def gone_button_click(self, **event_args):
        router.go("maker")

    @handle("report_button", "click")
    def report_button_click(self, **event_args):
        if not confirm("Is something about this level not nice, for example its name? We will look at it.",
                       title="Report this level", buttons=[("Never mind", False), ("Report it", True)], role="app-dialog"):
            return
        r = bun.call("maker_report", self.tok)
        if r and r.get("ok"):
            self.report_button.enabled, self.report_button.text = False, "Reported. Thank you."
