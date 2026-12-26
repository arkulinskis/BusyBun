import json

from anvil import *
from anvil.js import window

from ._anvil_designer import MakerTemplate
from ... import Catalog as C
from ... import bun, extras, flows, state
from ... import rules as R

THEMES = ("kitchen", "market", "dimsum", "garden", "harbour", "noodle", "bakery", "orchard", "frost", "festival")


class Maker(MakerTemplate):
    """#maker: draw a small level (bb-maker.js, the player's version of the admin builder), finish it once yourself, then
    share it by link. Drafts stay in this browser. Shared levels: made_levels table (server_code/Maker.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._api = None
        self._proof: dict = {}  # {"hash": the level that was finished, "result": the run}
        self._playing = False
        self._ok = bun.ensure()
        bun.music("menu")
        names = {t["key"]: t["name"] for t in C.THEMES}
        self.theme_pick.items = [(names[k], k) for k in THEMES]
        state.set_control_attr(self.name_box, "maxlength", "30")
        state.set_control_attr(self.name_box, "autocomplete", "off")
        self.stage_box.visible = False
        self.done_part.visible = False

    @handle("", "show")
    def form_show(self, **event_args):
        if self._api is not None or not self._ok:
            return
        draft = bun.get("bb.maker", {}) or {}
        self.name_box.text = draft.get("name") or ""
        self.theme_pick.selected_value = draft.get("theme") if draft.get("theme") in THEMES else "kitchen"
        m = C.MAKER
        opts = {"theme": self.theme_pick.selected_value, "data": draft.get("data"), "tiles": C.TILES,
                "items": {i["key"]: i for i in bun.st["catalog"]["items"]}, "styles": C.NPC_STYLES,
                "pests": [{"key": p["key"], "name": p["name"]} for p in C.PESTS if p["key"] not in C.BOSSES],
                "pickups": [p for p in C.PICKUPS if p["key"] in C.MAKER_PICKUPS],
                "limits": {k: list(v) if isinstance(v, tuple) else v for k, v in m.items()}}
        self._api = window.BB.mountMaker(self.dom_nodes["editor"], bun.js(opts), self._changed)
        self._check()
        self.draw_mine()

    def leave(self):
        self._stop()
        if self._api is not None:
            self._keep()
            self._api.destroy()
            self._api = None

    def data(self):
        return json.loads(self._api.json()) if self._api is not None else {}

    def _keep(self):
        bun.put("bb.maker", {"name": self.name_box.text or "", "theme": self.theme_pick.selected_value, "data": self.data()})

    def _changed(self, *args):
        self.done_part.visible = False
        self._keep()
        self._check()

    def _check(self):
        """What is still missing, in words, and whether the level that is there now was finished."""
        if self._api is None:
            return
        problems = json.loads(self._api.problems())
        proven = self._proof.get("hash") == R.data_hash(self.data())
        self.test_button.enabled = not problems
        self.share_button.enabled = proven
        self.dom_nodes["todo"].textContent = (problems[0] if problems else "✅ You finished it. Give it a name and share it!" if proven
                                              else "Looks playable! Finish it once yourself, then you can share it.")

    @handle("theme_pick", "change")
    def theme_pick_change(self, **event_args):
        if self._api is not None:
            self._api.theme(self.theme_pick.selected_value)
            self._keep()

    @handle("name_box", "change")
    def name_box_change(self, **event_args):
        self._keep()

    # ---- the maker's own run
    @handle("test_button", "click")
    def test_button_click(self, **event_args):
        d = self.data()
        self._playing = True
        self.stage_box.visible = True
        self._tested = d
        self.stage.mount(d, self.theme_pick.selected_value, [], bun.st["progress"].get("hat"), self._event, {"record": True})
        bun.music(self.theme_pick.selected_value)
        self.stage.start()

    def _stop(self):
        if self._playing:
            self._playing = False
            self.stage.destroy()
            self.stage_box.visible = False
            bun.music("menu")

    def _event(self, name, data):
        if not self._playing:
            return
        if name == "pause":
            self.stage.pause()
            if confirm("Go on, or back to building?", title="Paused", buttons=[("▶ Go on", True), ("🛠️ Back to building", False)],
                       dismissible=False, role="app-dialog"):
                self.stage.resume()
            else:
                self._stop()
        elif name == "win":
            self._proof = {"hash": R.data_hash(self._tested), "result": data.get("result") or {}}
            self._stop()
            bun.sfx("win")
            bun.toast("🥟 You finished your own level in %s!" % bun.fmt_clock(self._proof["result"].get("time")), "gold")
            self._check()
        elif name == "lose":
            again = confirm("Your pests got you! Try again, or make it a bit easier?", title="Squished!",
                            buttons=[("↻ Try again", True), ("🛠️ Back to building", False)], dismissible=False, role="app-dialog")
            self._stop()
            if again:
                self.test_button_click()

    # ---- sharing
    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        if not bun.online():
            state.toast("Sharing a level needs the internet.", "error")
            return
        if not (self.name_box.text or "").strip():
            state.toast("Give your level a name first.", "error")
            state.focus(self.name_box)
            return
        result = self._proof["result"]
        d = self.data()
        r = bun.call("maker_share", self.name_box.text, d, self.theme_pick.selected_value, result, extras.look())
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or "That didn't work.", "error")
            return
        extras.add_key("made", r["token"], r["key"])
        self._send = (r["name"], extras.link("made", r["token"]))
        self.dom_nodes["link"].textContent = self._send[1]
        self.done_part.visible = True
        self.draw_mine()

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        bun.share("I made a Busy Bun level: \"%s\" 🥟🛠️\n%s" % self._send)

    def draw_mine(self):
        self.mine_part.visible = False
        if not bun.online() or not (extras.keys("made") or not bun.st["guest"]):
            return
        r = bun.call("maker_mine", extras.keys("made"))
        rows = (r or {}).get("levels") or []
        self.mine_panel.items = [dict(x, host=self) for x in rows]
        self.mine_part.visible = bool(rows)

    def delete_level(self, tok):
        if not confirm("Delete this level? Its link stops working for everybody.", buttons=[("Keep it", False), ("Delete", True)], role="app-dialog"):
            return
        r = bun.call("maker_delete", tok, extras.keys("made").get(tok))
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or "That didn't work.", "error")
            return
        extras.drop_key("made", tok)
        self.done_part.visible = False
        self.draw_mine()
