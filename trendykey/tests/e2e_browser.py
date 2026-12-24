"""End to end check of the packaged app.

Starts the built app, opens a real browser window, presses keys through
the operating system (as a keyboard would) and reads back what landed in
the page. Usage: python tests/e2e_browser.py <app executable> [channel]
"""

import os
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
IS_MAC = sys.platform == "darwin"

PAGE = """
<meta charset="utf-8"><title>TrendyKey test</title>
<body style="font:26px 'Nirmala UI','Sinhala Sangam MN',sans-serif;margin:32px;background:#fff">
<div style="font:600 18px sans-serif;color:#8e1f33;margin-bottom:10px">Text box</div>
<textarea id="plain" style="font:inherit;width:94%;height:110px;padding:14px" spellcheck="false"></textarea>
<div style="font:600 18px sans-serif;color:#8e1f33;margin:22px 0 10px">Rich editor</div>
<div id="rich" contenteditable spellcheck="false" style="border:1px solid #999;padding:14px;min-height:110px"></div>
"""

ZWJ = "\u200d"
# "\b" is Backspace.
STEPS = [
    ("ammaa thaaththaa", "අම්මා තාත්තා"),
    (" lankaawa", "අම්මා තාත්තා ලංකාව"),
    (" kramaya vidyaawa", f"අම්මා තාත්තා ලංකාව ක්{ZWJ}රමය විද්{ZWJ}යාව"),
    (" kaa\b", f"අම්මා තාත්තා ලංකාව ක්{ZWJ}රමය විද්{ZWJ}යාව ක"),
    ("\b\b", f"අම්මා තාත්තා ලංකාව ක්{ZWJ}රමය විද්{ZWJ}යාව "),
    ("hannda kaNa Lamayaa", f"අම්මා තාත්තා ලංකාව ක්{ZWJ}රමය විද්{ZWJ}යාව හඳ කණ ළමයා"),
]

if IS_MAC:
    import Quartz
    CODES = dict(zip("abcdefghijklmnopqrstuvwxyz", (
        0, 11, 8, 2, 14, 3, 5, 4, 34, 38, 40, 37, 46,
        45, 31, 35, 12, 15, 1, 17, 32, 9, 13, 7, 16, 6)))
    CODES.update({" ": 49, "\b": 51, "`": 50})

    def key(ch, shift=False, alt=False):
        flags = (Quartz.kCGEventFlagMaskShift if shift else 0) | (
            Quartz.kCGEventFlagMaskAlternate if alt else 0)
        for down in (True, False):
            event = Quartz.CGEventCreateKeyboardEvent(None, CODES[ch.lower()], down)
            Quartz.CGEventSetFlags(event, flags)
            Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
            time.sleep(0.01)
else:
    import ctypes
    user32 = ctypes.WinDLL("user32")
    CODES = {" ": 0x20, "\b": 0x08, "`": 0xC0}

    def key(ch, shift=False, alt=False):
        held = ([0x10] if shift else []) + ([0x12] if alt else [])
        code = CODES.get(ch) or ord(ch.upper())
        for vk, up in [(v, 0) for v in held] + [(code, 0), (code, 2)] + [(v, 2) for v in held]:
            user32.keybd_event(vk, 0, up, 0)
            time.sleep(0.005)


def type_latin(text):
    for ch in text:
        key(ch, shift=ch.isupper())
        time.sleep(0.02)


def main():
    app = subprocess.Popen([sys.argv[1]])
    time.sleep(8)
    if app.poll() is not None:
        sys.exit(f"FAIL the app exited with code {app.returncode}")
    ok = True

    def check(name, got, expected):
        nonlocal ok
        passed = got.replace("\u00a0", " ") == expected
        ok &= passed
        print("PASS" if passed else "FAIL", name, repr(got), "" if passed else f"expected {expected!r}")

    with sync_playwright() as p:
        engine = sys.argv[2] if len(sys.argv) > 2 else "chrome"
        launcher = p.webkit if engine == "webkit" else p.chromium
        browser = launcher.launch(headless=False, **({} if engine == "webkit" else {"channel": engine}))
        page = browser.new_page(viewport={"width": 960, "height": 480})
        page.set_content(PAGE)
        page.bring_to_front()
        time.sleep(2)
        os.makedirs("e2e", exist_ok=True)
        if IS_MAC:
            subprocess.run(["osascript", "-e",
                            'tell application "System Events" to name of first process whose frontmost is true'])
        for field, read in (("#plain", "e => e.value"), ("#rich", "e => e.innerText")):
            page.click(field)
            time.sleep(0.5)
            box = page.locator(field)
            for latin, expected in STEPS:
                type_latin(latin)
                time.sleep(0.6)
                check(f"{engine} {field} {latin!r}", box.evaluate(read).rstrip("\n"), expected)
        page.screenshot(path=f"e2e/{sys.platform}-{engine}-page.png")
        if IS_MAC:
            subprocess.run(["screencapture", "-x", f"e2e/{sys.platform}-{engine}-desktop.png"])
        else:
            from PIL import ImageGrab
            ImageGrab.grab().save(f"e2e/{sys.platform}-{engine}-desktop.png")

        page.fill("#plain", "")
        page.click("#plain")
        key("`", alt=True)
        time.sleep(0.5)
        type_latin("ammaa")
        time.sleep(0.5)
        check(f"{engine} English after hotkey", page.input_value("#plain"), "ammaa")
        key("`", alt=True)
        time.sleep(0.5)
        type_latin(" ammaa")
        time.sleep(0.5)
        check(f"{engine} Sinhala after hotkey", page.input_value("#plain"), "ammaa අම්මා")
        browser.close()
    if app.poll() is not None:
        ok = False
        print("FAIL the app died during the test")
    app.terminate()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
