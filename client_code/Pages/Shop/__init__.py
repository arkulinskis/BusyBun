from anvil import *

from ._anvil_designer import ShopTemplate
from ... import Catalog as C
from ... import bun, flows, lifetime, router, state


class Shop(ShopTemplate):
    """#shop: today's market stall (ingredients for coins) and the hat stand (buy, then wear)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        bun.music("menu")
        if bun.ensure():
            st = bun.st
            p = st["progress"]
            self.dom_nodes["coins"].textContent = str(p["coins"])
            market = p.get("market") or {}
            bought = market.get("bought") or [] if market.get("day") == st["today"] else []
            self.market_panel.items = [{"o": o, "bought": o["id"] in bought, "host": self} for o in st["market"]]
            self.hats_panel.items = [{"h": h, "host": self} for h in st["catalog"]["hats"]]
            self.draw_costumes()

    def draw_costumes(self):
        """The Play Pass costumes: looks only. Free to wear while no payment is set up."""
        self._open = lifetime.unlocked()
        on = bun.costume()
        none = {"key": "none", "name": "No costume", "desc": "Just you."}
        self.costumes_panel.items = [{"c": c, "on": c["key"] == on, "open": self._open, "host": self} for c in [none] + C.COSTUMES]
        text = "Looks only: no extra speed, hearts or coins. "
        if not lifetime.gate_on():
            text += "Every costume is free to try until the Play Pass opens."
        elif self._open:
            text += "Your Play Pass covers them all."
        else:
            text += "All eight come with the Play Pass: $%s once, bought by a grown-up. Everything else stays free." % lifetime.status().get("price", 5)
        self.dom_nodes["costume_note"].textContent = text

    def wear_costume(self, key):
        if key != "none" and not self._open:
            if bun.st["guest"]:
                state.toast("The Play Pass belongs to an account. Ask a grown-up to create one first.")
                flows.sign_in("signup")
                return
            lifetime.offer()
            return
        r = bun.act("wear_costume", key)
        if r and r.get("ok"):
            bun.sfx("unlock")
        router.show()

    def buy(self, offer_id):
        r = bun.act("buy_market", offer_id)
        if r and r.get("ok"):
            bun.sfx("coin")
            it = bun.item(r["report"]["item"])
            bun.toast("%s %s ×%s added to your pantry" % (it["emoji"], it["name"], r["report"]["qty"]))
        router.show()

    def buy_hat(self, key):
        r = bun.act("buy_hat", key)
        if r and r.get("ok"):
            bun.sfx("unlock")
            bun.toast("🎩 New hat: %s!" % bun.hat(key)["name"], "gold")
            badge_toasts(r["report"])
        router.show()

    def wear(self, key):
        bun.act("wear_hat", key)
        router.show()


def badge_toasts(rep):
    for k in (rep or {}).get("new_badges") or []:
        b = bun.badge(k)
        if b:
            bun.toast("%s Badge earned: %s" % (b["emoji"], b["name"]), "gold")
