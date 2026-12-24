"""Tray (Windows) and menu bar (macOS) app."""

import os
import sys
import webbrowser

import pystray
from PIL import Image

from . import __version__, autostart

NAME = "TrendyKey"
GUIDE_URL = "https://sasindubandara.online/trendykey"
IS_MAC = sys.platform == "darwin"
HOTKEY = "Option + `" if IS_MAC else "Alt + `"

if IS_MAC:
    from . import mac as platform_keys
else:
    from . import win as platform_keys


def asset(name):
    root = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "assets", name)


def _already_running():
    """Two copies would transliterate twice, so the second one leaves."""
    if IS_MAC:
        import fcntl
        folder = os.path.expanduser("~/Library/Application Support/TrendyKey")
        os.makedirs(folder, exist_ok=True)
        handle = open(os.path.join(folder, "lock"), "w")
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return True
        _already_running.handle = handle
        return False
    import ctypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    # The installer looks for this name to close a running copy.
    _already_running.handle = kernel32.CreateMutexW(None, False, "TrendyKeyRunning")
    return ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS


def main():
    if _already_running():
        return

    images = {True: Image.open(asset("tray_si.png")), False: Image.open(asset("tray_en.png"))}
    for image in images.values():
        image.load()
    icon = pystray.Icon(NAME, icon=images[True], title=NAME)

    def refresh(enabled):
        icon.icon = images[enabled]
        icon.title = f"{NAME}: {'Sinhala' if enabled else 'English'} ({HOTKEY})"
        icon.update_menu()

    keyboard = platform_keys.Keyboard(on_toggle=refresh)

    def quit_app(_icon, _item):
        keyboard.stop()
        icon.stop()

    icon.menu = pystray.Menu(
        pystray.MenuItem(
            "Allow TrendyKey in Accessibility settings...",
            lambda _i, _m: platform_keys.has_permission(prompt=True),
            visible=lambda _m: IS_MAC and not keyboard.running,
        ),
        pystray.MenuItem(
            f"Type in Sinhala ({HOTKEY})",
            lambda _i, _m: keyboard.toggle(),
            checked=lambda _m: keyboard.enabled,
            default=True,
        ),
        pystray.MenuItem(
            "Start at login",
            lambda _i, _m: autostart.set_enabled(not autostart.is_enabled()),
            checked=lambda _m: autostart.is_enabled(),
        ),
        pystray.MenuItem("Typing guide", lambda _i, _m: webbrowser.open(GUIDE_URL)),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(f"{NAME} {__version__}", None, enabled=False),
        pystray.MenuItem("Quit", quit_app),
    )

    if IS_MAC:
        _start_on_mac(keyboard, icon)
    else:
        keyboard.start()
    icon.run()


def _start_on_mac(keyboard, icon):
    """Start now if allowed, otherwise ask once and wait for the switch."""
    from Foundation import NSTimer

    def ready():
        return platform_keys.has_permission() and keyboard.start()

    if ready():
        return
    platform_keys.has_permission(prompt=True)

    def check(timer):
        if ready():
            timer.invalidate()
            icon.update_menu()

    NSTimer.scheduledTimerWithTimeInterval_repeats_block_(1.5, True, check)
