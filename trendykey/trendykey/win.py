"""System wide Singlish typing on Windows.

A low level keyboard hook (WH_KEYBOARD_LL) sees every key press before
any application does. Letter keys are swallowed and replaced with the
Sinhala text the engine produces, sent with SendInput as Unicode. Every
other key ends the current word and passes through untouched, so
shortcuts, numbers and punctuation behave as usual.
"""

import ctypes
import threading
from ctypes import wintypes

from .engine import Composer

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WH_KEYBOARD_LL = 13
WH_MOUSE_LL = 14
HC_ACTION = 0
WM_KEYDOWN = 0x0100
WM_SYSKEYDOWN = 0x0104
WM_QUIT = 0x0012
WM_LBUTTONDOWN = 0x0201
WM_RBUTTONDOWN = 0x0204
WM_MBUTTONDOWN = 0x0207

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

VK_BACK = 0x08
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12          # Alt
VK_CAPITAL = 0x14
VK_LWIN = 0x5B
VK_RWIN = 0x5C
VK_LSHIFT = 0xA0
VK_RSHIFT = 0xA1
VK_OEM_3 = 0xC0         # ` and ~ on US layouts

# Tag on every event we inject, so the hook can let our own keys through.
_MAGIC = 0x5131_4B42

# An unassigned key. Pressing it while Alt is held stops Windows from
# treating the hotkey as a lone Alt tap, which would open the menu bar.
VK_MASK = 0xE8

ULONG_PTR = ctypes.c_size_t
LRESULT = ctypes.c_ssize_t


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", wintypes.DWORD),
        ("scanCode", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]


HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]
user32.SetWindowsHookExW.restype = wintypes.HHOOK
user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
user32.CallNextHookEx.restype = LRESULT
user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
user32.UnhookWindowsHookEx.restype = wintypes.BOOL
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = wintypes.BOOL
user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostThreadMessageW.restype = wintypes.BOOL
user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.GetKeyState.argtypes = [ctypes.c_int]
user32.GetKeyState.restype = ctypes.c_short
user32.GetForegroundWindow.restype = wintypes.HWND
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetCurrentThreadId.restype = wintypes.DWORD

# Keys that never end a word: modifiers and Caps Lock on their own.
_NEUTRAL_KEYS = {VK_SHIFT, VK_LSHIFT, VK_RSHIFT, VK_CAPITAL}


def _down(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


def _key(vk, up=False, scan=0, flags=0):
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.u.ki = KEYBDINPUT(
        wVk=vk,
        wScan=scan,
        dwFlags=flags | (KEYEVENTF_KEYUP if up else 0),
        time=0,
        dwExtraInfo=_MAGIC,
    )
    return inp


def send_edit(backspaces, text):
    """Delete ``backspaces`` characters, then type ``text`` as Unicode."""
    events = []
    for _ in range(backspaces):
        events.append(_key(VK_BACK))
        events.append(_key(VK_BACK, up=True))
    for ch in text:
        code = ord(ch)
        events.append(_key(0, scan=code, flags=KEYEVENTF_UNICODE))
        events.append(_key(0, scan=code, flags=KEYEVENTF_UNICODE, up=True))
    if events:
        array = (INPUT * len(events))(*events)
        user32.SendInput(len(events), array, ctypes.sizeof(INPUT))


class Keyboard:
    """Owns the hooks. Call start(), then stop() to remove them."""

    def __init__(self, on_toggle=None):
        self.enabled = True
        self.running = False
        self.on_toggle = on_toggle
        self.composer = Composer()
        self._window = None
        self._thread = None
        self._thread_id = None
        self._ready = threading.Event()
        # Keep references, or ctypes frees the callbacks while Windows
        # still calls them.
        self._kb_proc = HOOKPROC(self._keyboard_proc)
        self._mouse_proc = HOOKPROC(self._mouse_proc_fn)
        self._kb_hook = None
        self._mouse_hook = None

    # public API

    def start(self):
        self._thread = threading.Thread(target=self._run, name="trendykey-hook", daemon=True)
        self._thread.start()
        self._ready.wait(5)
        return self.running

    def stop(self):
        if self._thread_id:
            user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
        if self._thread:
            self._thread.join(2)

    def set_enabled(self, value):
        self.enabled = bool(value)
        self.composer.reset()
        if self.on_toggle:
            # Off the hook thread: Windows drops hooks that answer slowly.
            threading.Thread(target=self.on_toggle, args=(self.enabled,), daemon=True).start()

    def toggle(self):
        self.set_enabled(not self.enabled)

    # hook thread

    def _run(self):
        self._thread_id = kernel32.GetCurrentThreadId()
        module = kernel32.GetModuleHandleW(None)
        self._kb_hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._kb_proc, module, 0)
        self._mouse_hook = user32.SetWindowsHookExW(WH_MOUSE_LL, self._mouse_proc, module, 0)
        self.running = bool(self._kb_hook)
        self._ready.set()
        if not self._kb_hook:
            return
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            pass
        user32.UnhookWindowsHookEx(self._kb_hook)
        if self._mouse_hook:
            user32.UnhookWindowsHookEx(self._mouse_hook)

    def _mouse_proc_fn(self, code, wparam, lparam):
        if code == HC_ACTION and wparam in (WM_LBUTTONDOWN, WM_RBUTTONDOWN, WM_MBUTTONDOWN):
            # The caret may have moved, so the word on screen is gone.
            self.composer.reset()
        return user32.CallNextHookEx(None, code, wparam, lparam)

    def _keyboard_proc(self, code, wparam, lparam):
        try:
            if code == HC_ACTION and wparam in (WM_KEYDOWN, WM_SYSKEYDOWN):
                info = ctypes.cast(lparam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                if info.dwExtraInfo != _MAGIC and self._handle(info.vkCode):
                    return 1  # swallow the original key
        except Exception:  # never let an error break the user's keyboard
            self.composer.reset()
        return user32.CallNextHookEx(None, code, wparam, lparam)

    def _handle(self, vk):
        """Return True when the key was handled and must be swallowed."""
        alt = _down(VK_MENU)
        ctrl = _down(VK_CONTROL)
        win = _down(VK_LWIN) or _down(VK_RWIN)

        # Alt + ` switches between Sinhala and English.
        if vk == VK_OEM_3 and alt and not ctrl:
            mask = (INPUT * 2)(_key(VK_MASK), _key(VK_MASK, up=True))
            user32.SendInput(2, mask, ctypes.sizeof(INPUT))
            self.toggle()
            return True

        if not self.enabled or vk in _NEUTRAL_KEYS:
            return False

        window = user32.GetForegroundWindow()
        if window != self._window:
            self._window = window
            self.composer.reset()

        if ctrl or alt or win:
            self.composer.reset()
            return False

        if 0x41 <= vk <= 0x5A:  # A to Z
            shift = _down(VK_SHIFT)
            caps = bool(user32.GetKeyState(VK_CAPITAL) & 1)
            ch = chr(vk) if shift != caps else chr(vk).lower()
            send_edit(*self.composer.type_char(ch))
            return True

        if vk == VK_BACK:
            edit = self.composer.backspace()
            if edit is None:
                return False
            send_edit(*edit)
            return True

        # Space, Enter, numbers, punctuation, arrows: the word is finished.
        self.composer.reset()
        return False
