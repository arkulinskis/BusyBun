from anvil import *

from ._anvil_designer import RunLinkTemplate
from ... import bun, extras


class RunLink(RunLinkTemplate):
    """Race → one link you shared: level, time, how often it was raced; send again, delete."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, dn = self.item, self.dom_nodes
        t, l = bun.find_level(i["level"])
        dn["name"].textContent = "%s %s, %s" % (t["emoji"], l["name"], bun.fmt_clock(i["time"]))
        dn["facts"].textContent = "As %s, until %s. Raced %d, beaten %d." % (i["name"], i["ends"], i["raced"], i["beaten"])

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        bun.share("Race my bun! 🥟🏁\n" + extras.link("race", self.item["token"]))

    @handle("del_button", "click")
    def del_button_click(self, **event_args):
        self.item["host"].delete_run(self.item["token"])
