from anvil import *

from ._anvil_designer import MadeLinkTemplate
from ... import bun, extras, router


class MadeLink(MadeLinkTemplate):
    """Make a level → one level you shared: played and won how often; send again, open, delete."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, dn = self.item, self.dom_nodes
        dn["name"].textContent = i["name"]
        dn["facts"].textContent = "Your time %s. Played %d, won %d.%s" % (
            bun.fmt_clock(i["time"]), i["plays"], i["wins"], "" if i["status"] == "live" else " Taken down while we look at a report.")
        self.send_button.visible = i["status"] == "live"

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        bun.share("I made a Busy Bun level: \"%s\" 🥟🛠️\n%s" % (self.item["name"], extras.link("made", self.item["token"])))

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        router.go("made", self.item["token"])

    @handle("del_button", "click")
    def del_button_click(self, **event_args):
        self.item["host"].delete_level(self.item["token"])
