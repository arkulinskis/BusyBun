# Catalog: everything collectable in Busy Bun, in one place. A shared module (client_code), so the browser and the
# server read the same names, emoji, prices and coin values: the game rules (rules.py) run in both, which is what
# makes offline play possible. The screens get a trimmed copy through public().

RARITY: dict = {
    "common": {"name": "Common", "color": "#7a9a5b", "price": 8, "weight": 60},
    "uncommon": {"name": "Uncommon", "color": "#3d8fd1", "price": 16, "weight": 28},
    "rare": {"name": "Rare", "color": "#9b59d0", "price": 40, "weight": 10},
    "legendary": {"name": "Legendary", "color": "#e3a21a", "price": 0, "weight": 1},  # never sold
}

CATEGORIES = [
    {"key": "meat", "name": "Meats & Seafood", "emoji": "🥩",
     "blurb": "Fillings! Every meat you grab plumps up your bun."},
    {"key": "veg", "name": "Greens & Roots", "emoji": "🥬", "blurb": "Fresh things the neighbours always need."},
    {"key": "pantry", "name": "Pantry", "emoji": "🍯", "blurb": "Sauces, staples and secret treasures."},
]

# key, name, emoji, category, rarity, description[, gold]
_ITEMS = [
    ("pork_belly", "Pork Belly", "🥓", "meat", "common", "Layered and juicy. The heart of a classic bao."),
    ("chicken", "Chicken Thigh", "🍗", "meat", "common", "Tender, golden and always popular."),
    ("char_siu", "Char Siu", "🍖", "meat", "uncommon", "Sticky-sweet barbecue pork from the night market."),
    ("beef", "Beef Brisket", "🥩", "meat", "uncommon", "Slow-braised in star anise until it falls apart."),
    ("shrimp", "Shrimp", "🦐", "meat", "uncommon", "Sweet and springy. Har gow can't happen without it."),
    ("lap_cheong", "Lap Cheong", "🌭", "meat", "uncommon", "Sweet Cantonese sausage, glossy and red."),
    ("fish", "Sea Bass", "🐟", "meat", "common", "Fresh off the morning boats."),
    ("squid", "Squid", "🦑", "meat", "uncommon", "Wiggly, slippery, delicious with salt and pepper."),
    ("crab", "Mud Crab", "🦀", "meat", "rare", "Pinchy! Its roe makes the richest soup dumplings."),
    ("lobster", "Lobster", "🦞", "meat", "rare", "The pride of the harbour. Guarded by gulls."),
    ("wagyu", "Golden Wagyu", "🥩", "meat", "legendary", "Marbled like a sunset. Only served at the Emperor's table.", True),
    ("scallion", "Scallion", "🌿", "veg", "common", "Grandma puts it in everything. Everything."),
    ("garlic", "Garlic", "🧄", "veg", "common", "Keeps vampires and boredom away."),
    ("bok_choy", "Bok Choy", "🥬", "veg", "common", "Crunchy stems, silky leaves."),
    ("mushroom", "Shiitake", "🍄", "veg", "common", "Smoky and savoury. Dried ones are even better."),
    ("chili", "Chili", "🌶️", "veg", "uncommon", "Handle with care. Makes buns brave."),
    ("corn", "Sweet Corn", "🌽", "veg", "common", "Grilled on a stick at every night market."),
    ("carrot", "Carrot", "🥕", "veg", "common", "Cut into little flowers for fancy dishes."),
    ("onion", "Onion", "🧅", "veg", "common", "Makes everyone cry, then makes everyone happy."),
    ("peanut", "Peanuts", "🥜", "veg", "common", "Crushed on top, mixed inside, snacked on the way."),
    ("dragon_chili", "Dragon Pepper", "🌶️", "veg", "legendary", "Grows only on Dragon's Peak. Glows in the dark.", True),
    ("egg", "Egg", "🥚", "pantry", "common", "For custard, for glaze, for everything."),
    ("rice", "Sticky Rice", "🍚", "pantry", "common", "Glutinous, glorious, wrapped in lotus leaves."),
    ("honey", "Honey", "🍯", "pantry", "uncommon", "The secret to a shiny char siu glaze."),
    ("salt", "Sea Salt", "🧂", "pantry", "common", "Harvested from the harbour flats."),
    ("rice_wine", "Rice Wine", "🍶", "pantry", "uncommon", "A splash makes crab sing."),
    ("coconut", "Coconut", "🥥", "pantry", "uncommon", "For custard buns as yellow as the sun."),
    ("phoenix_egg", "Phoenix Egg", "🥚", "pantry", "legendary", "Warm to the touch. Makes the fluffiest dough in the land.", True),
    # Worlds 7-16 (added 2026-10-29)
    ("duck", "Roast Duck", "🦆", "meat", "uncommon", "Crackly skin, hung in the windows of Noodle Alley."),
    ("eel", "River Eel", "🐍", "meat", "rare", "Slippery! Lives under the lotus leaves."),
    ("chestnut", "Chestnuts", "🌰", "veg", "common", "Roasted in a big wok on every street corner."),
    ("bamboo", "Bamboo Shoots", "🎋", "veg", "common", "Crunchy, sweet, and they grow a hand a day."),
    ("lotus_seed", "Lotus Seeds", "🪷", "veg", "uncommon", "Picked from the pods on Lotus Lake."),
    ("noodles", "Hand-pulled Noodles", "🍜", "pantry", "common", "Stretched, folded and stretched again. Long life!"),
    ("red_bean", "Red Bean Paste", "🫘", "pantry", "uncommon", "Sweet, smooth, and the best filling after meat."),
    ("mandarin", "Mandarin", "🍊", "veg", "common", "Bright as a lantern. Brings good luck."),
    ("matcha", "Matcha", "🍵", "pantry", "uncommon", "Stone-ground green tea from the Tea Garden."),
    ("moon_peach", "Moon Peach", "🍑", "veg", "legendary", "Ripens once a year, on the night of the Lantern Festival.", True),
]
ITEMS: dict = {}
for _row in _ITEMS:
    ITEMS[_row[0]] = {"key": _row[0], "name": _row[1], "emoji": _row[2], "cat": _row[3], "rarity": _row[4],
                      "desc": _row[5], "gold": bool(_row[6]) if len(_row) > 6 else False}
ITEM_ORDER = [r[0] for r in _ITEMS]
MEATS = {k for k, v in ITEMS.items() if v["cat"] == "meat"}

# Recipes: cook them in the Kitchen. The first time unlocks a permanent perk; cooking again sells the bao.
RECIPES = [
    {"key": "pork_bao", "name": "Grandma's Pork Bao", "emoji": "🥟",
     "needs": {"pork_belly": 3, "scallion": 2, "garlic": 1},
     "perk": "hearty", "perk_name": "Hearty", "perk_desc": "+1 heart in every level."},
    {"key": "char_siu_bao", "name": "Honey Char Siu Bao", "emoji": "🍘",
     "needs": {"char_siu": 3, "honey": 2, "onion": 1},
     "perk": "swift", "perk_name": "Swift", "perk_desc": "Run 12% faster."},
    {"key": "spicy_beef_bao", "name": "Spicy Beef Bao", "emoji": "🌶️",
     "needs": {"beef": 3, "chili": 3, "garlic": 1},
     "perk": "quickdash", "perk_name": "Quick Steam", "perk_desc": "Steam Dash recharges 30% faster."},
    {"key": "har_gow", "name": "Crystal Har Gow", "emoji": "🥟",
     "needs": {"shrimp": 4, "bok_choy": 2, "rice": 1},
     "perk": "magnet", "perk_name": "Sticky Dough", "perk_desc": "Ingredients and coins fly to you from further away."},
    {"key": "chicken_mushroom_bao", "name": "Chicken & Shiitake Bao", "emoji": "🍄",
     "needs": {"chicken": 3, "mushroom": 3, "egg": 1},
     "perk": "shield", "perk_name": "Steam Shield", "perk_desc": "Start every level with a shield that blocks one hit."},
    {"key": "xiao_long_bao", "name": "Crab Soup Dumplings", "emoji": "🥣",
     "needs": {"crab": 2, "pork_belly": 2, "rice_wine": 1},
     "perk": "longdash", "perk_name": "Long Dash", "perk_desc": "Steam Dash goes 40% further."},
    {"key": "lap_cheong_rice", "name": "Lap Cheong Sticky Rice", "emoji": "🍙",
     "needs": {"lap_cheong": 2, "rice": 3, "mushroom": 1},
     "perk": "lucky", "perk_name": "Lucky Bun", "perk_desc": "Bonked pests drop twice the coins."},
    {"key": "custard_bao", "name": "Golden Custard Bao", "emoji": "🌕",
     "needs": {"egg": 3, "coconut": 2, "honey": 1},
     "perk": "revive", "perk_name": "Second Helping", "perk_desc": "Once per level, pop back up with 1 heart."},
    {"key": "seafood_bao", "name": "Harbour Seafood Bao", "emoji": "🦞",
     "needs": {"lobster": 1, "squid": 2, "fish": 2, "salt": 1},
     "perk": "rich", "perk_name": "Big Tipper", "perk_desc": "+50% coins from every level."},
    {"key": "emperor_bao", "name": "Golden Emperor Bao", "emoji": "👑",
     "needs": {"wagyu": 1, "phoenix_egg": 1, "dragon_chili": 1, "honey": 2},
     "perk": "fireproof", "perk_name": "Fireproof", "perk_desc": "Hot stoves can't hurt you. Unlocks the Emperor's Crown.",
     "hat": "crown"},
    {"key": "duck_bao", "name": "Roast Duck Bao", "emoji": "🦆",
     "needs": {"duck": 3, "chestnut": 2, "noodles": 1},
     "perk": "steady", "perk_name": "Steady Paws", "perk_desc": "Oil, ice, sauce and snail slime can't slow you down."},
    {"key": "lotus_bao", "name": "Red Bean Lotus Bao", "emoji": "🪷",
     "needs": {"red_bean": 3, "lotus_seed": 2, "mandarin": 1},
     "perk": "snacker", "perk_name": "Snack Lover", "perk_desc": "Bonuses like the magnet and Star Anise last twice as long."},
    {"key": "matcha_bun", "name": "Jade Matcha Bun", "emoji": "🍵",
     "needs": {"matcha": 2, "eel": 1, "egg": 2},
     "perk": "nose", "perk_name": "Treasure Nose", "perk_desc": "Arrows point to hidden golden chopsticks and postcards."},
]
RECIPE_BY_KEY: dict = {r["key"]: r for r in RECIPES}
RECIPE_SELL = 25  # coins for cooking a recipe you already know

HATS = [
    {"key": "none", "name": "No hat", "price": 0, "desc": "Just a bun being a bun."},
    {"key": "party", "name": "Party Hat", "price": 40, "desc": "Every errand is a celebration."},
    {"key": "toque", "name": "Chef's Toque", "price": 60, "desc": "Very tall. Very serious. Very chef."},
    {"key": "beanie", "name": "Cozy Beanie", "price": 70, "desc": "Keeps the steam in."},
    {"key": "bamboo", "name": "Bamboo Hat", "price": 80, "desc": "Shade for long walks to the market."},
    {"key": "flowers", "name": "Flower Crown", "price": 100, "desc": "Picked from Grandma's garden (she knows)."},
    {"key": "bandana", "name": "Pirate Bandana", "price": 120, "desc": "Arr. Harbour-approved."},
    {"key": "headphones", "name": "Headphones", "price": 150, "desc": "Listening to sizzling sounds."},
    {"key": "wizard", "name": "Wizard Hat", "price": 220, "desc": "Turns flour into magic."},
    {"key": "crown", "name": "Emperor's Crown", "price": None, "desc": "Cook the Golden Emperor Bao to earn it."},
]
HAT_BY_KEY = {h["key"]: h for h in HATS}

# Costumes: the Play Pass (one payment, looks only: never speed, hearts or coins). Drawn in theme/assets/bb-costumes.js
# with the same keys; hats still sit on top. Who may wear one is decided by the server (Lifetime.unlocked).
COSTUMES = [
    {"key": "panda", "name": "Panda", "desc": "Black, white and full of dumplings."},
    {"key": "space", "name": "Space Bun", "desc": "One small roll for a bun."},
    {"key": "dragon", "name": "Dragon Dance", "desc": "For parades, and for Tuesdays."},
    {"key": "strawberry", "name": "Strawberry", "desc": "Technically a dessert now."},
    {"key": "bee", "name": "Busy Bee", "desc": "The wasps are confused."},
    {"key": "pirate", "name": "Pirate", "desc": "X marks the steamer."},
    {"key": "robot", "name": "Robot Bun", "desc": "Beep. Dough. Beep."},
    {"key": "yeti", "name": "Yeti", "desc": "Fluffy outside, warm inside."},
]
COSTUME_BY_KEY = {c["key"]: c for c in COSTUMES}

# Badges: checked after every action. `stat`/`at` badges compare a stats counter.
BADGES = [
    {"key": "first_bite", "name": "First Bite", "emoji": "🥟", "desc": "Finish your first level."},
    {"key": "meat_lover", "name": "Meat Lover", "emoji": "🍖", "desc": "Collect 60 meats.", "stat": "meat", "at": 60},
    {"key": "pest_control", "name": "Pest Control", "emoji": "🧹", "desc": "Bonk 100 pests.", "stat": "pests", "at": 100},
    {"key": "nest_buster", "name": "Nest Buster", "emoji": "💥", "desc": "Destroy 10 pest nests.", "stat": "nests", "at": 10},
    {"key": "flawless", "name": "Not a Scratch", "emoji": "✨", "desc": "Finish a level without losing a heart.", "stat": "flawless", "at": 1},
    {"key": "speedy", "name": "Speedy Bun", "emoji": "⏱️", "desc": "Beat the par time on 5 levels."},
    {"key": "helper", "name": "Good Neighbour", "emoji": "🤝", "desc": "Complete 25 errands.", "stat": "errands", "at": 25},
    {"key": "collector", "name": "Collector", "emoji": "🧺", "desc": "Discover 20 kinds of ingredient."},
    {"key": "legend_hunter", "name": "Legend Hunter", "emoji": "🌟", "desc": "Find a legendary ingredient."},
    {"key": "chef", "name": "Junior Chef", "emoji": "🍳", "desc": "Cook your first recipe."},
    {"key": "master_chef", "name": "Master Chef", "emoji": "👩‍🍳", "desc": "Cook every recipe."},
    {"key": "fashionista", "name": "Fashion Bun", "emoji": "🎩", "desc": "Own 5 hats."},
    {"key": "golden_touch", "name": "Golden Touch", "emoji": "🥢", "desc": "Find 10 pairs of golden chopsticks."},
    {"key": "pen_pal", "name": "Pen Pal", "emoji": "✉️", "desc": "Find all of Grandma's postcards."},
    {"key": "regular", "name": "Market Regular", "emoji": "📦", "desc": "Open the daily market box 7 times.", "stat": "dailies", "at": 7},
    {"key": "liberator", "name": "Liberator", "emoji": "🏮", "desc": "Free every territory from the pests."},
    {"key": "star_chef", "name": "Star Chef", "emoji": "⭐", "desc": "Earn 45 stars."},
    {"key": "king_slayer", "name": "Royal Bonker", "emoji": "🐀", "desc": "Defeat a boss.", "stat": "bosses", "at": 1},
    {"key": "oven_mitts", "name": "Oven Mitts", "emoji": "🎛️", "desc": "Turn the hot stoves off 10 times.", "stat": "knobs", "at": 10},
    {"key": "snacker", "name": "Power Snack", "emoji": "🌟", "desc": "Grab 30 bonuses.", "stat": "bonuses", "at": 30},
    {"key": "traveller", "name": "World Traveller", "emoji": "🧭", "desc": "Clear 50 levels."},
    {"key": "century", "name": "Century Bun", "emoji": "💯", "desc": "Clear 100 levels."},
    {"key": "hive_breaker", "name": "Hive Breaker", "emoji": "🐝", "desc": "Defeat 3 bosses.", "stat": "bosses", "at": 3},
    {"key": "constellation", "name": "Constellation", "emoji": "🌌", "desc": "Earn 200 stars."},
    {"key": "chopstick_master", "name": "Chopstick Master", "emoji": "🏆", "desc": "Find 50 pairs of golden chopsticks."},
    {"key": "dish_regular", "name": "Daily Regular", "emoji": "🍽️", "desc": "Win 7 Daily Dishes.", "stat": "dishes", "at": 7},
]

BADGE_KEYS = {b["key"] for b in BADGES}

PESTS = [
    {"key": "ant", "name": "Ant", "hp": 1, "desc": "Wanders about. Slow, but there are always more."},
    {"key": "rat", "name": "Rat", "hp": 1, "desc": "Sniffs you out and chases you around walls."},
    {"key": "fly", "name": "Fly", "hp": 1, "desc": "Buzzes over walls and counters."},
    {"key": "roach", "name": "Cockroach", "hp": 2, "desc": "Fast and armoured. Takes two bonks."},
    {"key": "gull", "name": "Seagull", "hp": 2, "desc": "Squawks, then swoops at you in a straight line."},
    {"key": "king", "name": "Rat King", "hp": 8, "desc": "Boss. Charges, summons rats. Must be defeated.", "boss": True},
    {"key": "snail", "name": "Snail", "hp": 2, "desc": "Slow, but leaves slippery slime that slows you down."},
    {"key": "mould", "name": "Mould Blob", "hp": 1, "desc": "Bounces after you. Splits into two little blobs when bonked."},
    {"key": "frog", "name": "Frog", "hp": 1, "desc": "Hops towards you in big jumps."},
    {"key": "weevil", "name": "Rice Weevil", "hp": 3, "desc": "Armoured. Charges in a straight line when it sees you, and gets dizzy when it hits a wall."},
    {"key": "spider", "name": "Cellar Spider", "hp": 2, "desc": "Hides in the dark, then pounces when you come close."},
    {"key": "wasp", "name": "Wasp", "hp": 1, "desc": "Flies over walls, hovers, then darts at you."},
    {"key": "queen", "name": "Wasp Queen", "hp": 10, "desc": "Boss. Flies over walls, dives at you and calls her wasps.", "boss": True},
]
PEST_KEYS = {p["key"] for p in PESTS}
BOSSES = {p["key"] for p in PESTS if p.get("boss")}
FLYERS = {"fly", "gull", "wasp", "queen"}  # may be placed over walls and water

NPC_STYLES = [
    {"key": "grandma", "name": "Grandma Bao"},
    {"key": "dumpling", "name": "Dumpling"},
    {"key": "tofu", "name": "Tofu"},
    {"key": "eggtart", "name": "Egg Tart"},
    {"key": "mooncake", "name": "Mooncake"},
    {"key": "sesame", "name": "Sesame Ball"},
    {"key": "fortune", "name": "Fortune Cookie"},
]
NPC_STYLE_KEYS = {s["key"] for s in NPC_STYLES}

THEMES = [
    {"key": "kitchen", "name": "Home kitchen"},
    {"key": "market", "name": "Night market"},
    {"key": "dimsum", "name": "Dim sum palace"},
    {"key": "spice", "name": "Spice mountain"},
    {"key": "harbour", "name": "Harbour docks"},
    {"key": "banquet", "name": "Golden banquet"},
    {"key": "noodle", "name": "Noodle alley"},
    {"key": "bakery", "name": "Bakery lane"},
    {"key": "garden", "name": "Tea garden"},
    {"key": "lake", "name": "Lotus lake"},
    {"key": "terrace", "name": "Rice terraces"},
    {"key": "cellar", "name": "Pickle cellar (dark)"},
    {"key": "orchard", "name": "Honey orchard"},
    {"key": "frost", "name": "Frozen pantry"},
    {"key": "festival", "name": "Lantern festival (night)"},
    {"key": "dragon", "name": "Dragon's kitchen"},
]
THEME_KEYS = {t["key"] for t in THEMES}

# Map tiles. solid = blocks walking. Entities are kept separately (see Levels.py).
TILES = [
    {"ch": ".", "name": "Floor", "solid": False},
    {"ch": ",", "name": "Rug / grass", "solid": False},
    {"ch": "#", "name": "Wall", "solid": True},
    {"ch": "T", "name": "Counter", "solid": True},
    {"ch": "P", "name": "Plant", "solid": True},
    {"ch": "X", "name": "Crate (dash to break)", "solid": True, "breakable": True},
    {"ch": "~", "name": "Water", "solid": True},
    {"ch": "H", "name": "Bridge", "solid": False},
    {"ch": "^", "name": "Hot stove (hurts)", "solid": False},
    {"ch": "=", "name": "Oil slick / ice (slippery)", "solid": False},
    {"ch": "%", "name": "Sticky sauce (slow)", "solid": False},
    {"ch": "R", "name": "Conveyor →", "solid": False},
    {"ch": "L", "name": "Conveyor ←", "solid": False},
    {"ch": "U", "name": "Conveyor ↑", "solid": False},
    {"ch": "D", "name": "Conveyor ↓", "solid": False},
]
TILE_CHARS = {t["ch"] for t in TILES}
SOLID = {t["ch"] for t in TILES if t["solid"]}

# Simple entities (no settings). Items, NPCs, pests and nests have their own kinds.
PICKUPS = [
    {"key": "coin", "name": "Steam Coin", "emoji": "🪙"},
    {"key": "heart", "name": "Heart Bun", "emoji": "❤️"},
    {"key": "tea", "name": "Jasmine Tea (speed)", "emoji": "🍵"},
    {"key": "chopsticks", "name": "Golden Chopsticks", "emoji": "🥢"},
    {"key": "postcard", "name": "Grandma's Postcard", "emoji": "✉️"},
    # Bonuses (they wear off) and oven knobs (they turn every hot stove in the level off).
    {"key": "magnet", "name": "Magnet (pulls things in, 10 s)", "emoji": "🧲", "bonus": True},
    {"key": "bubble", "name": "Shield Bubble (blocks a hit)", "emoji": "🛡️", "bonus": True},
    {"key": "bag", "name": "Coin Bag (5 coins)", "emoji": "💰", "bonus": True},
    {"key": "anise", "name": "Star Anise (bonk everything, 7 s)", "emoji": "🌟", "bonus": True},
    {"key": "clock", "name": "Sand Timer (stops the clock, 8 s)", "emoji": "⏳", "bonus": True},
    {"key": "knob", "name": "Oven Knob (stoves off for good)", "emoji": "🎛️"},
    {"key": "timer", "name": "Kitchen Timer (stoves off, 12 s)", "emoji": "⏲️"},
]
BONUS_KEYS = {p["key"] for p in PICKUPS if p.get("bonus")}
PICKUP_KEYS = {p["key"] for p in PICKUPS}
KNOB_KEYS = {"knob", "timer"}
BAG_COINS = 5

COINS = {"errand": 5, "first_clear": 20, "star": 10, "pest": 1, "crate": 1, "boss": 15, "nest": 3}
DAILY: dict = {"coins": 15, "streak_bonus": 5, "streak_cap": 7, "items": 3}
MARKET_SIZE = 4

# The Daily Dish: one level a day, the same for everyone (rules.dish_of), with a twist that gives every bun the same
# loadout, so the day's board is fair. Easy on Monday, spicy on Sunday. The first win of the day pays DISH["coins"]
# and the day's secret ingredient.
DISH_EPOCH = "2026-11-20"  # Daily Dish #1 (the day it went live)
DISH: dict = {"coins": 20}
# key, name, emoji, what it does, the perks every bun gets, hearts (None = the usual 3 + Hearty), hardest weekday
DISH_TWISTS = [
    {"key": "glass", "name": "Glass Dumpling", "emoji": "🧊", "desc": "One heart. One bump and you're squished.",
     "perks": [], "hearts": 1, "max_day": 3},
    {"key": "tailwind", "name": "Tailwind", "emoji": "💨", "desc": "Swift + Long Dash for everyone.",
     "perks": ["swift", "longdash"], "hearts": None, "max_day": 6},
    {"key": "plain", "name": "Plain Bun", "emoji": "🥟", "desc": "No perks at all. Just you and the pests.",
     "perks": [], "hearts": None, "max_day": 6},
    {"key": "sticky", "name": "Sticky Fingers", "emoji": "🧲", "desc": "Sticky Dough + Snack Lover: things fly to you, bonuses last longer.",
     "perks": ["magnet", "snacker"], "hearts": None, "max_day": 6},
    {"key": "ironpot", "name": "Iron Pot", "emoji": "🛡️", "desc": "Hearty + Steam Shield: 4 hearts and a shield.",
     "perks": ["hearty", "shield"], "hearts": None, "max_day": 6},
    {"key": "mitts", "name": "Oven Mitts", "emoji": "🧤", "desc": "Fireproof + Steady Paws: stoves and slime can't stop you.",
     "perks": ["fireproof", "steady"], "hearts": None, "max_day": 6},
]
DISH_TWIST_BY_KEY = {t["key"]: t for t in DISH_TWISTS}
# Monday to Sunday: the name and the part of the journey (fractions of the worlds) the dish comes from.
DISH_DAYS = [("Easy Monday", 0.0, 0.25), ("Gentle Tuesday", 0.1, 0.35), ("Warm Wednesday", 0.2, 0.5),
             ("Toasty Thursday", 0.3, 0.6), ("Hot Friday", 0.4, 0.75), ("Sizzling Saturday", 0.55, 0.9),
             ("Spicy Sunday", 0.7, 1.0)]

# The weekly remix: an old level with one funny rule, the same for everyone from Monday to Sunday (rules.remix_of), with
# one loadout: 4 hearts, no perks. rule keys: mirror is done to the level's data (rules.remix_data), the others by the
# engine (bb-engine.js: opts.rule). REMIX_LEVELS: levels an autopilot finished in the real engine under EVERY rule below
# (tools/live/remix_proof.mjs), as (level key, rules.data_hash): a level edited since then is left out.
REMIX: dict = {"coins": 60, "hearts": 4, "epoch": "2026-12-21"}
REMIX_RULES = [
    {"key": "shy", "name": "Scaredy pests", "emoji": "🙈", "desc": "The pests are afraid of you. They run away!"},
    {"key": "tiny", "name": "Tiny bun", "emoji": "🤏", "desc": "Somebody left you in the steamer too long. You shrank."},
    {"key": "mirror", "name": "Back to front", "emoji": "🪞", "desc": "The whole kitchen is a mirror. Left is right."},
    {"key": "giants", "name": "Big sleepy pests", "emoji": "🐘", "desc": "The pests ate everything. Huge, and very slow."},
    {"key": "ice", "name": "Buttered floor", "emoji": "🧈", "desc": "Someone buttered the whole floor. Wheee!"},
    {"key": "zoom", "name": "Endless dash", "emoji": "🚀", "desc": "Your Steam Dash is ready again right away."},
]
REMIX_RULE_BY_KEY = {x["key"]: x for x in REMIX_RULES}
REMIX_LEVELS: list = [
    ("kitchen-2", 2788083582), ("kitchen-3", 3074429527), ("market-1", 3093963593), ("market-2", 2768426394),
    ("dimsum-1", 3091494275), ("dimsum-2", 3022975990), ("dimsum-3", 271445767), ("spice-1", 1764560834),
    ("spice-2", 1229800476), ("spice-3", 114381692), ("harbour-1", 3354020226), ("harbour-2", 2997967934),
    ("harbour-3", 251747543), ("banquet-1", 203631318), ("banquet-2", 3540428926), ("noodle-2", 1835872549),
    ("noodle-3", 3532371476), ("noodle-4", 4095248534), ("noodle-6", 1622611072), ("noodle-7", 3361612007),
    ("noodle-8", 2235151672), ("noodle-9", 3435864154), ("noodle-10", 743442349), ("bakery-1", 2466103564),
    ("bakery-2", 982300581), ("bakery-3", 3541371650), ("bakery-4", 3127548446), ("bakery-6", 3758697509),
    ("bakery-8", 1819485067), ("bakery-9", 196017739), ("garden-1", 1560794724), ("garden-2", 2150724744),
    ("garden-3", 4050565401), ("garden-4", 539580821), ("garden-7", 532986458), ("garden-10", 772859875),
    ("lake-1", 279441763), ("lake-2", 2655366501), ("lake-3", 1549498369), ("lake-4", 466068946),
    ("lake-6", 2645079900), ("lake-7", 2240479915), ("terrace-1", 818467453), ("terrace-2", 3452995485),
    ("terrace-4", 1549944853), ("terrace-6", 2214203952), ("terrace-7", 3673850207), ("orchard-1", 2925723180),
    ("orchard-2", 4258936172), ("orchard-4", 843597941),
]

# Difficulty help: after this many losses in a row on a level, offer calmer pests or a skip.
HELP_AFTER = 3
CALM_PESTS = 0.55  # how fast the pests are with that help

# The level maker (server_code/Maker.py checks the same limits). No free text in a level except its name.
MAKER: dict = {"w": (10, 24), "h": (8, 18), "items": 30, "pests": 14, "nests": 3, "npcs": 3, "pickups": 16, "live": 12}
MAKER_PICKUPS = ("coin", "heart", "tea", "magnet", "bubble", "bag", "anise", "clock", "knob", "timer")


def public():
    """The catalog as the client sees it."""
    return {
        "rarity": RARITY, "categories": CATEGORIES, "items": [ITEMS[k] for k in ITEM_ORDER],
        "recipes": RECIPES, "recipe_sell": RECIPE_SELL, "hats": HATS, "badges": BADGES, "pests": PESTS, "bag_coins": BAG_COINS,
        "npc_styles": NPC_STYLES, "themes": THEMES, "tiles": TILES, "pickups": PICKUPS, "coins": COINS,
    }
