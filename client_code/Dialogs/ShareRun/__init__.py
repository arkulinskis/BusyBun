from anvil import *

from ._anvil_designer import ShareRunTemplate
from ... import bun, extras, state


class ShareRun(ShareRunTemplate):
    """Race a friend: turn the run that was just won into a link. The name is what the player types here, or "A friend"."""

    def __init__(self, key=None, result=None, **properties):
        super().__init__(**properties)
        self.key, self.result = key, result or {}
        t, l = bun.find_level(key)
        self.level = l["name"]
        self.dom_nodes["what"].textContent = "%s in %s" % (l["name"], bun.fmt_clock(self.result.get("time")))
        self.name_box.text = extras.nick()
        state.set_control_attr(self.name_box, "maxlength", "20")
        state.set_control_attr(self.name_box, "autocomplete", "off")
        self.done_part.visible = False
        self.tok = None

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        name = (self.name_box.text or "").strip()
        r = bun.call("run_share", self.key, self.result.get("time"), self.result.get("run"), name, extras.look())
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or "That didn't work.", "error")
            return
        extras.set_nick(name)
        extras.add_key("runs", r["token"], r["key"])
        self.tok = r["token"]
        self.dom_nodes["link"].textContent = extras.link("race", self.tok)
        self.dom_nodes["ends"].textContent = "The link works until %s. You can delete it any time under Settings, Links you shared." % r["ends"]
        self.make_part.visible, self.done_part.visible = False, True

    def _text(self):
        return "Race my bun on \"%s\"! I needed %s. 🥟🏁\n%s" % (
            self.level, bun.fmt_clock(self.result.get("time")), extras.link("race", self.tok))

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        bun.share(self._text())

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        bun.share(self._text(), sheet=False)

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    def close_click(self, event):
        self.raise_event("x-close-alert", value=None)
