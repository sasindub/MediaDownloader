"""Start at login, per user, no administrator rights needed."""

import os
import plistlib
import sys

NAME = "TrendyKey"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
AGENT = os.path.expanduser("~/Library/LaunchAgents/online.sasindubandara.trendykey.plist")


def _command():
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [sys.executable, os.path.abspath(sys.argv[0])]


if sys.platform == "win32":
    import winreg

    def is_enabled():
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
                winreg.QueryValueEx(key, NAME)
                return True
        except OSError:
            return False

    def set_enabled(value):
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            if value:
                command = " ".join(f'"{part}"' for part in _command())
                winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ, command)
            elif is_enabled():
                winreg.DeleteValue(key, NAME)

else:
    def is_enabled():
        return os.path.exists(AGENT)

    def set_enabled(value):
        if value:
            os.makedirs(os.path.dirname(AGENT), exist_ok=True)
            with open(AGENT, "wb") as handle:
                plistlib.dump({
                    "Label": "online.sasindubandara.trendykey",
                    "ProgramArguments": _command(),
                    "RunAtLoad": True,
                }, handle)
        elif is_enabled():
            os.remove(AGENT)
