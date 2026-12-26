from anvil import *

from ._anvil_designer import CostumeCardTemplate
from ... import bun, state


class CostumeCard(CostumeCardTemplate):
    """Shop → one costume, shown on the player's own bun with their hat, before anybody buys anything."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, dn = self.item["c"], self.dom_nodes
        dn["box"].className = "nd-bb-cos" + (" on" if self.item["on"] else "")
        self.pv.show(bun.st["progress"].get("hat"), 128, {"costume": c["key"]})
        dn["name"].textContent, dn["desc"].textContent = c["name"], c["desc"]
        b = self.wear_button
        if self.item["on"]:
            b.text, b.enabled, b.role = "Wearing", False, ["bb-btn", "small", "cream"]
        elif self.item["open"] or c["key"] == "none":
            b.text, b.role = "Wear", ["bb-btn", "small", "green"]
        else:
            b.text, b.role = "Play Pass", ["bb-btn", "small"]
        state.set_control_attr(b, "aria-label", "%s: %s" % (c["name"], b.text))

    @handle("wear_button", "click")
    def wear_button_click(self, **event_args):
        self.item["host"].wear_costume(self.item["c"]["key"])
