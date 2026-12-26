from anvil import *
from anvil.js import window

from ._anvil_designer import SettingsTemplate
from ... import bun, extras, lifetime, state


class Settings(SettingsTemplate):
    """Settings: your bun and name, sound, music and vibration, installing the app, how to play, feedback, Privacy & Terms, the level builder (admins),
    sign out. the touch controls, a save code for guests, the Play Pass.
    Closes with "howto", "auth", "admin", "saved", "out", "code", "links", "pass" or None."""

    def __init__(self, **properties):
        super().__init__(**properties)
        st = bun.st
        me = st["me"] or {}
        self.dom_nodes["me_name"].textContent = me.get("name") or "Bun"
        self.dom_nodes["me_sub"].textContent = "Guest (this browser only)" if st["guest"] else (me.get("email") or "")
        self.guestbar.visible = st["guest"]
        self.name_row.visible = not st["guest"]
        self.name_box.text = me.get("name") or ""
        state.set_control_attr(self.name_box, "maxlength", "24")
        state.set_control_attr(self.name_box, "autocomplete", "nickname")
        self.admin_button.visible = bool(me.get("is_admin"))
        self.out_button.text = "⏏ Back to title" if st["guest"] else "⏏ Sign out"
        self.haptics_button.visible = bun.can_vibrate()
        self.dashpos_button.visible = bun.dash_moved()
        self._offer = bun.install_offer()
        self.install_button.visible = bool(self._offer)
        self.mode_button.visible = self.hand_button.visible = bool(window.BB.isTouch())
        self.code_button.visible = st["guest"]
        self.pass_button.visible = lifetime.gate_on()
        self.pass_button.text = "🎭 Play Pass" if not lifetime.unlocked() else "🎭 Play Pass: yours"
        self._labels()

    def _labels(self):
        self.mode_button.text, self.hand_button.text = extras.control_labels()
        self.sfx_button.text = "🔊 Sounds on" if bun.sound_on() else "🔇 Sounds off"
        self.music_button.text = "🎵 Music on" if bun.music_on() else "🎵 Music off"
        self.haptics_button.text = "📳 Vibration on" if bun.haptics_on() else "📳 Vibration off"
        self.assist_button.text = "🧓 Offer Grandma's help: on" if bun.assist_on() else "🧓 Offer Grandma's help: off"

    @handle("", "show")
    def form_show(self, **event_args):
        self.pv.me(80)

    def _close(self, value):
        self.raise_event("x-close-alert", value=value)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = bun.call("set_name", self.name_box.text or "", bun.today())
        if r and r.get("ok"):
            bun.apply(r)
            bun.toast("Name saved!")
            self._close("saved")
        else:
            state.toast((r or {}).get("error") or "Could not save.", "error")

    @handle("name_box", "pressed_enter")
    def name_box_pressed_enter(self, **event_args):
        self.save_button_click()

    @handle("sfx_button", "click")
    def sfx_button_click(self, **event_args):
        bun.set_sound(not bun.sound_on())
        self._labels()

    @handle("music_button", "click")
    def music_button_click(self, **event_args):
        bun.set_music(not bun.music_on())
        self._labels()

    @handle("haptics_button", "click")
    def haptics_button_click(self, **event_args):
        bun.set_haptics(not bun.haptics_on())
        self._labels()

    @handle("assist_button", "click")
    def assist_button_click(self, **event_args):
        bun.set_assist(not bun.assist_on())
        self._labels()

    @handle("mode_button", "click")
    def mode_button_click(self, **event_args):
        extras.toggle_mode()
        self._labels()

    @handle("hand_button", "click")
    def hand_button_click(self, **event_args):
        extras.toggle_hand()
        self._labels()

    @handle("code_button", "click")
    def code_button_click(self, **event_args):
        self._close("code")

    @handle("links_button", "click")
    def links_button_click(self, **event_args):
        self._close("links")

    @handle("pass_button", "click")
    def pass_button_click(self, **event_args):
        self._close("pass")

    @handle("dashpos_button", "click")
    def dashpos_button_click(self, **event_args):
        bun.reset_dash()
        self.dashpos_button.visible = False
        bun.toast("Dash button is back in its corner.")

    @handle("install_button", "click")
    def install_button_click(self, **event_args):
        if self._offer == "prompt":
            if bun.install():
                bun.toast("Busy Bun is on your home screen!")
            self.install_button.visible = False
        else:
            state.toast("On iPhone or iPad: tap the Share button in Safari, then \"Add to Home Screen\".")

    @handle("howto_button", "click")
    def howto_button_click(self, **event_args):
        self._close("howto")

    @handle("feedback_button", "click")
    def feedback_button_click(self, **event_args):
        bun.feedback()

    @handle("admin_button", "click")
    def admin_button_click(self, **event_args):
        self._close("admin")

    @handle("auth_button", "click")
    def auth_button_click(self, **event_args):
        self._close("auth")

    @handle("out_button", "click")
    def out_button_click(self, **event_args):
        self._close("out")

    def close_click(self, event):
        self.raise_event("x-close-alert", value=None)
