from anvil import *

from ._anvil_designer import SaveCodeTemplate
from ... import bun, rules, state


class SaveCode(SaveCodeTemplate):
    """Guests: put the game under a code, or open one from another device. Opening replaces the guest game here, after
    asking. Closes with "opened" or None."""

    def __init__(self, **properties):
        super().__init__(**properties)
        state.set_control_attr(self.code_box, "autocapitalize", "none")
        state.set_control_attr(self.code_box, "autocomplete", "off")
        self.out_part.visible = False

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        r = bun.call("save_code_make", bun.st["progress"])
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or "That didn't work.", "error")
            return
        self._code = r["code"]
        self.dom_nodes["code"].textContent = r["code"]
        self.dom_nodes["ends"].textContent = "It holds your game as it is now and works until %s." % r["ends"]
        self.out_part.visible, self.make_button.visible = True, False

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        bun.share("My Busy Bun save code: " + self._code)

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        r = bun.call("save_code_open", self.code_box.text or "")
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or "That didn't work.", "error")
            return
        new = rules.normalize(r["progress"])
        n = len([1 for v in new["levels"].values() if v["stars"][0]])
        here = len([1 for v in bun.st["progress"]["levels"].values() if v["stars"][0]])
        if here and not confirm("The code holds a game with %d won levels. It replaces the game on this device (%d won levels)." % (n, here),
                                buttons=[("Keep this game", False), ("Replace it", True)], role="app-dialog"):
            return
        bun.replace_guest(new)
        bun.toast("🔑 Welcome back! Your game is here.", "gold")
        self.raise_event("x-close-alert", value="opened")

    @handle("code_box", "pressed_enter")
    def code_box_pressed_enter(self, **event_args):
        self.open_button_click()

    def close_click(self, event):
        self.raise_event("x-close-alert", value=None)
