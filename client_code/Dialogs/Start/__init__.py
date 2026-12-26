from anvil import *
from anvil.js import window

from ._anvil_designer import StartTemplate
from ... import bun, extras, state


class Start(StartTemplate):
    """The card before a level starts: goals, the controls for this device, the perks you've learned.
    Daily Dish: the dish number, the twist and the twist's perks instead of yours (perks=, dish=).
    Grandma's help (assist=True): a note that this run has an extra heart and a shield (calm=True: slower pests too).
    label / note=(emoji, text) / back = other ways to play (a race, the weekly remix, a made level).
    Closes with "go" or "map"."""

    def __init__(self, t=None, l=None, label=None, perks=None, dish=None, assist=False, calm=False, note=None, back=None,
                 **properties):
        super().__init__(**properties)
        t, l = t or {}, l or {}
        data, dn = l["data"], self.dom_nodes
        info = bun.level_info(data)
        dn["where"].textContent = label or "%s %s · %s" % (t["emoji"], t["name"], bun.level_label(t, l))
        self.note_box.visible = bool(dish) or bool(assist) or bool(note)
        if back:
            self.map_button.text = back
        if note:
            dn["note_em"].textContent, dn["note_text"].textContent = note
        if dish:
            tw = dish["twist"]
            dn["where"].textContent = "🍽️ Daily Dish #%d · %s" % (dish["no"], dish["tier"])
            dn["note_em"].textContent = tw["emoji"]
            dn["note_text"].textContent = "%s: %s" % (tw["name"], tw["desc"])
            self.map_button.text = "Back to the dish"
        elif assist:
            dn["note_em"].textContent = "🧓"
            dn["note_text"].textContent = ("Calmer pests, +1 ❤️ and a steam shield." if calm else "Grandma's help: +1 ❤️ and a steam shield.") + (
                " Winning with help opens the next level but stays off the leaderboard.")
        dn["name"].textContent = l["name"]
        dn["intro"].textContent = data.get("intro") or ""
        dn["intro"].hidden = not data.get("intro")
        self.goals_panel.items = [{"e": e, "t": txt} for e, txt in bun.goals(data, info)]
        touch = bool(window.BB.isTouch())
        if touch:  # level 1 explains the keys; the line below explains the finger
            dn["intro"].textContent = str(dn["intro"].textContent).replace("Use the arrow keys or WASD to roll around. ", "")
        self.keys_help.visible, self.touch_help.visible = not touch, touch
        self._controls()
        chips = []
        for p in (perks if perks is not None else (bun.st["status"].get("perks") or [])):
            r = next((x for x in bun.st["catalog"]["recipes"] if x.get("perk") == p), None)
            if r:
                chips.append({"e": r["emoji"], "t": r["perk_name"]})
        if perks is not None and not chips:
            chips.append({"e": "🥟", "t": "No perks today"})
        self.perks_panel.items = chips

    @handle("", "show")
    def form_show(self, **event_args):
        state.focus(self.go_button)

    def _controls(self):
        self.mode_button.text, self.hand_button.text = extras.control_labels()
        self.dom_nodes["touch_text"].textContent = extras.how_to()

    @handle("mode_button", "click")
    def mode_button_click(self, **event_args):
        extras.toggle_mode()
        self._controls()

    @handle("hand_button", "click")
    def hand_button_click(self, **event_args):
        extras.toggle_hand()
        self._controls()

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="go")

    @handle("map_button", "click")
    def map_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="map")
