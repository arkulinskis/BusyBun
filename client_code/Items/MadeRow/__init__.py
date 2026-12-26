from anvil import *

from ._anvil_designer import MadeRowTemplate
from ... import state


class MadeRow(MadeRowTemplate):
    """Admin → Made levels: name, reports, status; open, put back, hide, delete."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, dn = self.item, self.dom_nodes
        dn["name"].textContent = i["name"]
        dn["facts"].textContent = "%s, %d report%s, played %d, %s" % (
            "hidden" if i["status"] != "live" else "live", i["reports"], "" if i["reports"] == 1 else "s", i["plays"], (i["created"] or "")[:10])
        state.set_attr(self.open_link, "href", "#made/" + i["token"])
        self.open_link.visible = i["status"] == "live"
        self.keep_button.visible = i["status"] != "live" or i["reports"] > 0
        self.hide_button.visible = i["status"] == "live"

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        self.item["host"].made_set(self.item["token"], "keep")

    @handle("hide_button", "click")
    def hide_button_click(self, **event_args):
        self.item["host"].made_set(self.item["token"], "hide")

    @handle("del_button", "click")
    def del_button_click(self, **event_args):
        if confirm('Delete "%s" for good?' % self.item["name"], buttons=[("Keep it", False), ("Delete", True)], role="app-dialog"):
            self.item["host"].made_set(self.item["token"], "delete")
