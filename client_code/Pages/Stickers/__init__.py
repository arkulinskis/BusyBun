from anvil import *
from anvil.js import window

from ._anvil_designer import StickersTemplate
from ... import bun

STICKERS = [("hello", "Hello!"), ("yum", "Yum"), ("love", "Love"), ("ouch", "Ouch"), ("dash", "On my way"), ("sleepy", "Sleepy"),
            ("party", "Party"), ("chef", "Chef"), ("panda", "Panda"), ("dragon", "Dragon"), ("space", "To the moon"), ("bee", "Busy"),
            ("pirate", "Arr!"), ("strawberry", "Sweet"), ("robot", "Beep"), ("yeti", "Brrr")]


class Stickers(StickersTemplate):
    """#stickers: the bun for your chats, free (files made by tools/stickers.py: theme/assets/sticker-*.png, sticker-pack.zip)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        bun.ensure()
        bun.music("menu")
        self.offline_note.visible = not bun.online()
        self.grid.items = [{"file": k, "name": n} for k, n in STICKERS]
