from anvil import *

from ._anvil_designer import RunEndTemplate
from ... import bun, extras, state


class RunEnd(RunEndTemplate):
    """The end card of a race (kind="race"), the weekly remix ("remix") or a level somebody made ("made"): the time, how it
    compares, what it earned, Share, once more. Closes with "replay", "share", "auth", "maker" or "back"."""

    def __init__(self, kind="race", sp=None, report=None, result=None, tok=None, **properties):
        super().__init__(**properties)
        self.kind, self.sp, self.rep, self.result, self.tok = kind, sp or {}, report or {}, result or {}, tok
        dn, t = self.dom_nodes, float(self.rep.get("time") or 0)
        dn["time"].textContent = "⏱ " + bun.fmt_clock(t)
        self.guestbar.visible = kind == "remix" and bun.st["guest"]
        self.maker_button.visible = kind == "made"
        self.share_button.visible = kind != "made"
        coins = self.rep.get("coins") or 0
        dn["coins"].textContent = "+%d 🪙" % coins if coins else ""
        if kind == "race":
            other, who = float(self.sp["time"]), self.sp["name"]
            gap = abs(other - t)
            won = t < other
            dn["title"].textContent = ("You beat %s!" % who) if won else "%s was faster" % who if gap > 0.05 else "A dead heat!"
            dn["text"].textContent = "%.1f seconds %s." % (gap, "in front" if won else "behind. Once more?")
            self.share_button.text = "🏁 Send your run back"
            self.share_button.visible = bool(self.result.get("run"))
        elif kind == "remix":
            dn["title"].textContent = "Remixed! " + self.sp["rule"]["emoji"]
            dn["text"].textContent = ("This week's reward is yours." if self.rep.get("first") else
                                      "New best this week!" if self.rep.get("new_best") else
                                      "Your best this week is still %s." % bun.fmt_clock(self.rep.get("best")))
            self.share_button.text = "📤 Share"
        else:
            other = float(self.sp.get("time") or 0)
            dn["title"].textContent = "You did it!"
            dn["text"].textContent = "The maker needed %s." % bun.fmt_clock(other) + (" You were faster!" if t < other else "")
        self.board_panel.visible = False
        bun.sfx("win")

    @handle("", "show")
    def form_show(self, **event_args):
        state.focus(self.replay_button)
        if not bun.online():
            return
        if self.kind == "race":
            bun._try("run_raced", self.tok, float(self.rep.get("time") or 0))
        elif self.kind == "made":
            bun._try("maker_played", self.tok, True)
        elif self.kind == "remix" and not bun.st["guest"]:
            ok, r = bun._try("remix_submit", self.sp["week"], self.result)
            if ok and r and r.get("ok"):
                from ...Pages.Daily import board_lines
                self.board_panel.items, self.board_panel.visible = board_lines(r, False)[:6], True
            elif ok and r:
                self.dom_nodes["text"].textContent = r.get("error") or ""

    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        if self.kind == "race":
            self.raise_event("x-close-alert", value="share")
            return
        bun.share("Busy Bun weekly remix #%s 🥟\n%s %s\n⏱ %s\n%s" % (
            self.sp["no"], self.sp["rule"]["emoji"], self.sp["rule"]["name"], bun.fmt_clock(self.rep.get("time")), extras.link("remix")))

    @handle("replay_button", "click")
    def replay_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="replay")

    @handle("maker_button", "click")
    def maker_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="maker")

    @handle("auth_button", "click")
    def auth_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="auth")

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="back")
