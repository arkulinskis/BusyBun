"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Written by tools/lifetime_rollout.py from APP_MAKER/money/lifetime/plan.json; edit freely afterwards.
"""
APP_NAME = "Busy Bun Play Pass"
FREE = [
    "All 16 worlds and every level",
    "The Daily Dish, the weekly remix and the daily box",
    "Friend races, the level maker and the stickers",
    "Every hat you can earn or buy with coins",
]
PAID = [
    "Eight costumes for your bun, to wear in every level",
    "Looks only: no extra speed, hearts or coins",
    "Yours for good: one payment by a grown-up, no subscription",
]
PRICE = 5
CAPS = {}
FREE_CAPS = {}
