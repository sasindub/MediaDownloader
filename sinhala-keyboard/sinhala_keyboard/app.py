"""Tray app: shows the current mode and holds the menu."""

import ctypes
import os
import sys

import pystray
from PIL import Image, ImageDraw, ImageFont

from .win_hook import SinhalaKeyboard

APP_NAME = "Sinhala Keyboard"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


def _font(size, sinhala):
    names = ["Nirmala.ttc", "Nirmala.ttf", "iskpota.ttf"] if sinhala else []
    names += ["segoeuib.ttf", "arialbd.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_icon(enabled):
    size = 64
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    color = (176, 30, 45, 255) if enabled else (90, 90, 90, 255)
    draw.rounded_rectangle((2, 2, size - 2, size - 2), radius=14, fill=color)
    text = "සි" if enabled else "EN"
    font = _font(36 if enabled else 28, enabled)
    box = draw.textbbox((0, 0), text, font=font)
    x = (size - (box[2] - box[0])) / 2 - box[0]
    y = (size - (box[3] - box[1])) / 2 - box[1]
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
    return image


def _exe_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    script = os.path.abspath(sys.argv[0])
    pythonw = sys.executable.replace("python.exe", "pythonw.exe")
    return f'"{pythonw}" "{script}"'


def autostart_enabled(_item=None):
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, APP_NAME)
            return True
    except OSError:
        return False


def toggle_autostart(_icon=None, _item=None):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if autostart_enabled():
            winreg.DeleteValue(key, APP_NAME)
        else:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, _exe_command())


def already_running():
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW(None, False, "Local\\SinhalaKeyboardSinglish")
    return ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS


def main():
    if already_running():
        return

    icon = pystray.Icon(APP_NAME)

    def refresh(enabled):
        icon.icon = make_icon(enabled)
        icon.title = f"{APP_NAME}: {'සිංහල' if enabled else 'English'}  (Alt + ` to switch)"

    keyboard = SinhalaKeyboard(on_toggle=refresh)

    def on_quit(icon_, _item):
        keyboard.stop()
        icon_.stop()

    icon.menu = pystray.Menu(
        pystray.MenuItem(
            "සිංහල (Alt + `)",
            lambda _i, _m: keyboard.toggle(),
            checked=lambda _m: keyboard.enabled,
            default=True,
        ),
        pystray.MenuItem("Start with Windows", toggle_autostart, checked=autostart_enabled),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", on_quit),
    )
    refresh(True)
    keyboard.start()
    icon.run()


if __name__ == "__main__":
    main()
