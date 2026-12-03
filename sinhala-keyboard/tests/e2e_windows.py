"""End to end check on a real Windows desktop.

Opens a text box, starts the keyboard hook, presses keys the way a
person would (SendInput with virtual key codes, not tagged as ours) and
checks that Sinhala text lands in the box. Exits non zero on failure.
"""

import ctypes
import sys
import threading
import time
import tkinter as tk

sys.path.insert(0, __file__.rsplit("tests", 1)[0])

from sinhala_keyboard import win_hook as wh  # noqa: E402

user32 = wh.user32
VK_SPACE = 0x20
VK_BACK = 0x08


def press(vk, shift=False):
    events = []
    if shift:
        events.append(_raw(wh.VK_SHIFT))
    events += [_raw(vk), _raw(vk, up=True)]
    if shift:
        events.append(_raw(wh.VK_SHIFT, up=True))
    array = (wh.INPUT * len(events))(*events)
    user32.SendInput(len(events), array, ctypes.sizeof(wh.INPUT))
    time.sleep(0.04)


def _raw(vk, up=False):
    inp = wh.INPUT(type=wh.INPUT_KEYBOARD)
    inp.u.ki = wh.KEYBDINPUT(wVk=vk, wScan=0,
                             dwFlags=wh.KEYEVENTF_KEYUP if up else 0,
                             time=0, dwExtraInfo=0)
    return inp


def type_latin(text):
    for ch in text:
        if ch == " ":
            press(VK_SPACE)
        elif ch == "\b":
            press(VK_BACK)
        else:
            press(ord(ch.upper()), shift=ch.isupper())


STEPS = [
    ("ammaa thaaththaa", "අම්මා තාත්තා"),
    (" lankaawa", "අම්මා තාත්තා ලංකාව"),
    (" kramaya", "අම්මා තාත්තා ලංකාව ක්‍රමය"),
    (" kaa\b", "අම්මා තාත්තා ලංකාව ක්‍රමය ක"),
    (" Lamayaa", "අම්මා තාත්තා ලංකාව ක්‍රමය ක ළමයා"),
]


def main():
    root = tk.Tk()
    root.title("Sinhala keyboard test")
    entry = tk.Entry(root, width=60, font=("Nirmala UI", 14))
    entry.pack(padx=20, pady=20)
    result = {"ok": False, "log": []}

    def run():
        time.sleep(1.0)
        keyboard = wh.SinhalaKeyboard()
        keyboard.start()
        time.sleep(0.3)
        ok = True
        for latin, expected in STEPS:
            type_latin(latin)
            time.sleep(0.4)
            got = entry.get()
            match = got == expected
            ok &= match
            result["log"].append(f"{'PASS' if match else 'FAIL'} {latin!r}: {got!r} expected {expected!r}")
        # Alt + ` switches to English
        keyboard.toggle()
        type_latin(" ok")
        time.sleep(0.4)
        got = entry.get()
        match = got.endswith(" ok")
        ok &= match
        result["log"].append(f"{'PASS' if match else 'FAIL'} english mode: {got!r}")
        keyboard.stop()
        result["ok"] = ok
        root.after(0, root.destroy)

    def focus():
        root.lift()
        root.attributes("-topmost", True)
        root.focus_force()
        entry.focus_set()

    root.after(200, focus)
    threading.Thread(target=run, daemon=True).start()
    root.mainloop()
    print("\n".join(result["log"]))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
