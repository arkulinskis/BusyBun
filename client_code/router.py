"""Page addresses: #name/arg1/arg2 -> a page Form (open_form).

    ""  / #landing   the title screen (Pages/Landing): play as a guest, sign in, the video
    #journey #pantry #kitchen #shop #badges   the hub tabs (Layouts/Shell); signed out = playing as a guest
    #play/<level>    a level (Pages/Play: the canvas engine); #play/dish = today's Daily Dish, #play/first = the next level
    #daily           the Daily Dish (Pages/Daily, in the hub frame but not a tab): today's level, twist, board, stamps
    #remix           the weekly remix (Pages/Remix); #play/remix plays it
    #race/<token>    a friend's run to race (Pages/Race); #race alone = your own links; #play/race/<token> runs it
    #maker           make your own level (Pages/Maker); #made/<token> = a level somebody shared, #play/made/<token> plays it
    #stickers        bun stickers for chats (Pages/Stickers)
    #admin           the level builder (Pages/Admin: shows its own sign-in card to non-admins, like the old #admin)

Links in templates are plain <a href="#journey">; code calls router.go("play", key).
PAGES[name] = browser-tab title. New page: add it to PAGES and _form().
"""
import anvil
import anvil.js
from anvil.js import window

PAGES = {
    "landing": "A cute bao bun adventure",
    "journey": "The Journey",
    "pantry": "The Pantry",
    "kitchen": "Grandma's Kitchen",
    "shop": "The Shop",
    "badges": "Badges",
    "play": "Playing",
    "daily": "Daily Dish",
    "remix": "Weekly Remix",
    "race": "Race a friend",
    "maker": "Make a level",
    "made": "A level for you",
    "stickers": "Bun stickers",
    "admin": "Level Builder",
}
TABS = [("journey", "🗺️", "Journey"), ("pantry", "🧺", "Pantry"), ("kitchen", "🍳", "Kitchen"), ("shop", "🎩", "Shop"),
        ("badges", "🏅", "Badges")]
APP_NAME = "Busy Bun"
HUB = [tab[0] for tab in TABS]
# Phone status-bar colour per screen (app mode): the hub's cream top bar, the dough title, the black play screen.
BAR = {"landing": "#f7e6c8", "play": "#000000", "admin": "#efe3cf"}
HUB_BAR = "#fff7ea"
_r: dict = {"listening": False, "page": None, "name": ""}


def _form(name):
    """The page's Form class (imported when first needed, so start-up stays quick)."""
    if name == "journey":
        from .Pages.Journey import Journey
        return Journey
    if name == "pantry":
        from .Pages.Pantry import Pantry
        return Pantry
    if name == "kitchen":
        from .Pages.Kitchen import Kitchen
        return Kitchen
    if name == "shop":
        from .Pages.Shop import Shop
        return Shop
    if name == "badges":
        from .Pages.Badges import Badges
        return Badges
    if name == "play":
        from .Pages.Play import Play
        return Play
    if name == "admin":
        from .Pages.Admin import Admin
        return Admin
    if name == "daily":
        from .Pages.Daily import Daily
        return Daily
    if name == "remix":
        from .Pages.Remix import Remix
        return Remix
    if name == "race":
        from .Pages.Race import Race
        return Race
    if name == "maker":
        from .Pages.Maker import Maker
        return Maker
    if name == "made":
        from .Pages.Made import Made
        return Made
    if name == "stickers":
        from .Pages.Stickers import Stickers
        return Stickers
    from .Pages.Landing import Landing
    return Landing


def parse(hash_text):
    h = (hash_text or "").lstrip("#").lstrip("!").lstrip("/").split("?")[0]
    parts = [window.decodeURIComponent(p) for p in h.split("/") if p]
    return (parts[0].lower() if parts else ""), parts[1:]


def href(name, *args):
    """'#name/arg1/arg2' with every part URL-encoded; the title screen is plain '#'."""
    if name in ("", "landing") and not args:
        return "#"
    return "#" + "/".join([name] + [window.encodeURIComponent(str(a)) for a in args if a not in (None, "")])


def current():
    return _r["name"]


def show():
    """Open the page for the current address."""
    name, args = parse(window.location.hash)
    if name == "auth":  # the Play Pass offer sends signed-out people here
        window.history.replaceState(None, "", "#shop")
        from . import flows
        window.setTimeout(lambda: flows.sign_in("signup"), 300)
        name, args = "shop", []
    if name not in PAGES:
        name, args = "landing", []
    old = _r["page"]
    if old is not None and hasattr(old, "leave"):
        old.leave()  # stop the game loop, the title animation, the builder
    window.document.title = PAGES[name] + " · " + APP_NAME
    _chrome(_r["name"], name)
    window.UI_READY = False
    page = _form(name)(args=args)
    _r["page"], _r["name"] = page, name
    anvil.open_form(page)
    shell = getattr(page, "layout", None)
    if shell is not None and hasattr(shell, "refresh"):
        shell.refresh(name)  # Anvil reuses the layout between pages: tell it which page is open
    window.scrollTo(0, 0)
    window.UI_READY = True  # tests and screenshots wait for this


def _chrome(old, name):
    """App feel: which way the hub page slides in (app.css reads html[data-nav]) and the status-bar colour."""
    nav = ""
    if old in HUB and name in HUB and old != name:
        nav = "fwd" if HUB.index(name) > HUB.index(old) else "back"
    html = window.document.documentElement
    if html is not None:
        html.setAttribute("data-nav", nav)
    try:
        window.bbThemeColor(BAR.get(name, HUB_BAR))  # defined in head_html's app-mode block
    except Exception:
        pass


def go(name, *args):
    """Go to a page. Same address again = reload the page."""
    target = href(name, *args)
    here = window.location.hash or "#"
    if here == target:
        show()
    else:
        window.location.hash = target


def _on_hash(event):
    show()


def _on_click(event):
    """Anvil's <base href> makes a plain <a href="#x"> a full page load when the address has a query (a shared link
    with ?fbclid=..., ?test=1): set the hash instead, so the game stays loaded."""
    try:
        a = event.target.closest('a[href^="#"]') if event.target and getattr(event.target, "closest", None) else None
    except Exception:
        a = None
    if a is None or event.defaultPrevented or event.button != 0 or event.metaKey or event.ctrlKey:
        return
    if a.getAttribute("target") or not str(window.location.search):
        return
    event.preventDefault()
    window.location.hash = a.getAttribute("href")


def start():
    if not _r["listening"]:
        window.addEventListener("hashchange", anvil.js.report_exceptions(_on_hash))
        window.document.addEventListener("click", anvil.js.report_exceptions(_on_click))
        _r["listening"] = True
    show()
