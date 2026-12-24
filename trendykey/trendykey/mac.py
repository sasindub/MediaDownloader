"""System wide Singlish typing on macOS.

A Quartz event tap sees key presses before applications do. Letters are
swallowed and replaced with Sinhala text. Replacement events are posted
with CGEventTapPostEvent, which inserts them exactly where the swallowed
key was, so the order is always right and our own tap never sees them.

macOS only allows this for apps the user has switched on under
System Settings > Privacy & Security > Accessibility.
"""

import Quartz
from ApplicationServices import (
    AXIsProcessTrustedWithOptions,
    kAXTrustedCheckOptionPrompt,
)

from .engine import Composer

KEY_BACKSPACE = 51
KEY_GRAVE = 50        # ` on ANSI keyboards
KEY_SECTION = 10      # the same position on ISO keyboards

_CLICKS = (
    Quartz.kCGEventLeftMouseDown,
    Quartz.kCGEventRightMouseDown,
    Quartz.kCGEventOtherMouseDown,
)
_DISABLED = (
    Quartz.kCGEventTapDisabledByTimeout,
    Quartz.kCGEventTapDisabledByUserInput,
)
_SHORTCUT_FLAGS = (
    Quartz.kCGEventFlagMaskCommand
    | Quartz.kCGEventFlagMaskControl
    | Quartz.kCGEventFlagMaskAlternate
)
# One event can carry at most 20 UTF-16 units.
_CHUNK = 20


def has_permission(prompt=False):
    return bool(AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: prompt}))


def _post(proxy, keycode, text=None):
    for down in (True, False):
        event = Quartz.CGEventCreateKeyboardEvent(None, keycode, down)
        # Shift may be held for a capital; it must not alter our keys.
        Quartz.CGEventSetFlags(event, 0)
        if text is not None:
            Quartz.CGEventKeyboardSetUnicodeString(event, len(text), text)
        Quartz.CGEventTapPostEvent(proxy, event)


def send_edit(proxy, backspaces, text):
    for _ in range(backspaces):
        _post(proxy, KEY_BACKSPACE)
    for i in range(0, len(text), _CHUNK):
        _post(proxy, 0, text[i:i + _CHUNK])


class Keyboard:
    """Runs on the main run loop, so start() must be called from it."""

    def __init__(self, on_toggle=None):
        self.enabled = True
        self.running = False
        self.on_toggle = on_toggle
        self.composer = Composer()
        self._tap = None
        self._source = None

    def start(self):
        if self.running:
            return True
        mask = Quartz.CGEventMaskBit(Quartz.kCGEventKeyDown)
        for kind in _CLICKS:
            mask |= Quartz.CGEventMaskBit(kind)
        self._tap = Quartz.CGEventTapCreate(
            Quartz.kCGSessionEventTap,
            Quartz.kCGHeadInsertEventTap,
            Quartz.kCGEventTapOptionDefault,
            mask,
            self._callback,
            None,
        )
        if self._tap is None:
            return False
        self._source = Quartz.CFMachPortCreateRunLoopSource(None, self._tap, 0)
        Quartz.CFRunLoopAddSource(
            Quartz.CFRunLoopGetMain(), self._source, Quartz.kCFRunLoopCommonModes)
        Quartz.CGEventTapEnable(self._tap, True)
        self.running = True
        return True

    def stop(self):
        if self._tap is not None:
            Quartz.CGEventTapEnable(self._tap, False)
        self.running = False

    def set_enabled(self, value):
        self.enabled = bool(value)
        self.composer.reset()
        if self.on_toggle:
            self.on_toggle(self.enabled)

    def toggle(self):
        self.set_enabled(not self.enabled)

    def _callback(self, proxy, kind, event, _refcon):
        try:
            if kind in _DISABLED:
                self.composer.reset()
                Quartz.CGEventTapEnable(self._tap, True)
            elif kind in _CLICKS:
                self.composer.reset()
            elif kind == Quartz.kCGEventKeyDown and self._handle(proxy, event):
                return None
        except Exception:  # never let an error break the user's keyboard
            self.composer.reset()
        return event

    def _handle(self, proxy, event):
        """Return True when the key was handled and must be swallowed."""
        keycode = Quartz.CGEventGetIntegerValueField(
            event, Quartz.kCGKeyboardEventKeycode)
        flags = Quartz.CGEventGetFlags(event)
        modifiers = flags & _SHORTCUT_FLAGS

        # Option + ` switches between Sinhala and English.
        if (keycode in (KEY_GRAVE, KEY_SECTION)
                and modifiers == Quartz.kCGEventFlagMaskAlternate):
            self.toggle()
            return True

        if not self.enabled:
            return False
        if modifiers:
            self.composer.reset()
            return False

        if keycode == KEY_BACKSPACE:
            edit = self.composer.backspace()
            if edit is None:
                return False
            send_edit(proxy, *edit)
            return True

        _count, char = Quartz.CGEventKeyboardGetUnicodeString(event, 4, None, None)
        if char and len(char) == 1 and char.isascii() and char.isalpha():
            shift = bool(flags & Quartz.kCGEventFlagMaskShift)
            caps = bool(flags & Quartz.kCGEventFlagMaskAlphaShift)
            char = char.upper() if shift != caps else char.lower()
            send_edit(proxy, *self.composer.type_char(char))
            return True

        # Space, Enter, numbers, punctuation, arrows: the word is finished.
        self.composer.reset()
        return False
