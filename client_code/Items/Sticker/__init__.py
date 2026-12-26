from anvil import *
from anvil.js import window

from ._anvil_designer import StickerTemplate
from ... import bun


class Sticker(StickerTemplate):
    """Stickers → one bun: its picture, Send (the phone's share sheet with the picture) and Save."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, dn = self.item, self.dom_nodes
        self.src = "_/theme/sticker-%s.png" % i["file"]
        dn["pic"].src, dn["pic"].alt = self.src, "Bun sticker: " + i["name"]
        dn["name"].textContent = i["name"]
        dn["save"].setAttribute("href", self.src)
        dn["save"].setAttribute("download", "busy-bun-%s.png" % i["file"])
        self.send_button.visible = bool(window.BB.canSharePicture())

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        window.BB.sharePicture(self.src, "busy-bun-%s.png" % self.item["file"])
