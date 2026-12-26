from anvil import *
from anvil.js import window

from ._anvil_designer import LandingTemplate
from ... import auth, bun, flows, router, state

YT_VIDEO = bun.YT_VIDEO  # "mFIuuENN_nI": the Busy Bun video on the Addanapp YouTube channel
YT_HOWTO = "ZsSHObO85vU"  # the step-by-step Busy Bun how-to video


class Landing(LandingTemplate):
    """The title screen (# and #landing): the 3D kitchen counter you can roll the bun around on (bb-counter.js; it already runs
    while the app loads, and moves in here), its steamer door and the Play button, what there is to do, the Watch section (the pitch
    and how-to YouTube videos, nothing loads before the click) and the footer. A brand-new player's Play goes straight into
    level 1; the map comes after the first win."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._counter = None
        self._open = True
        me = state.me()
        self.out_link.visible, self.auth_link.visible = bool(me), not me
        self.play_button.text = "▶ Play on" if bun.played_here() else "▶ Play"
        dish = bun.dish_basics()
        self.dom_nodes["dish_text"].textContent = "Daily Dish #%d: %s %s" % (dish["no"], dish["twist"]["emoji"],
                                                                            dish["twist"]["name"])
        rule = bun.remix_rule()
        self.dom_nodes["remix_text"].textContent = "Every Monday a level comes back changed for everybody. This week: %s %s. %s" % (
            rule["emoji"], rule["name"], rule["desc"])
        self.dom_nodes["yt_cover"].addEventListener("click", self._play_video)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)
        bun.music("menu")

    @handle("", "show")
    def form_show(self, **event_args):
        if self._counter is not None:
            return
        got = window.BB.adoptLaunch(self.dom_nodes["slot"], bun.js_obj(onDoor=self._door, hat=bun.get("bb.lastHat", "none")))
        self._counter = got.counter
        for kind in ("world", "race", "maker", "remix"):
            window.BB.landArt(self.dom_nodes["art_" + kind], kind)
        if got.go:
            window.setTimeout(self._play, 0)
        elif not bun.played_here():
            window.setTimeout(self._warm, 400)

    def _warm(self):
        """Get the levels while a new player rolls about, so the door opens at once."""
        if self._open:
            bun.ensure()

    def _door(self, *args):
        window.setTimeout(self._play, 220)

    def _play_video(self, event):
        """Swap the cover for YouTube's player (privacy-enhanced); the menu music stops while it plays."""
        bun.stop_music()
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Busy Bun video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play_howto(self, event):
        """Same for the how-to video."""
        bun.stop_music()
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Busy Bun how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play(self):
        if not self._open:
            return
        bun.sfx("steam")
        """Players with no wins yet go straight into the next level (level 1); everyone else to the Journey."""
        if bun.ensure() and not (bun.st["status"] or {}).get("clears") and not (bun.st["progress"]["stats"] or {}).get("runs"):
            first = bun.next_level()
            if first:
                router.go("play", first)
                return
        router.go("journey")

    @handle("play_button", "click")
    def play_button_click(self, **event_args):
        self._play()

    def auth_click(self, event):
        flows.sign_in("login")

    def signout_click(self, event):
        auth.sign_out()
        state.toast("Signed out. See you soon!")
        router.show()

    def watch_click(self, event):
        self.dom_nodes["watch"].scrollIntoView({"behavior": "smooth", "block": "start"})

    def howto_click(self, event):
        flows.how_to()

    def leave(self):
        self._open = False
        if self._counter is not None:
            self._counter.dispose()
            self._counter = None
