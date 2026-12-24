# -*- mode: python ; coding: utf-8 -*-
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
IS_MAC = sys.platform == "darwin"
with open(os.path.join(ROOT, "trendykey", "__init__.py")) as handle:
    VERSION = re.search(r'"(.+?)"', handle.read()).group(1)

datas = [(os.path.join(ROOT, "assets", name), "assets")
         for name in ("tray_si.png", "tray_en.png")]

a = Analysis(
    [os.path.join(ROOT, "main.py")],
    pathex=[ROOT],
    datas=datas,
    # pystray picks its backend at run time, out of sight of the analysis.
    hiddenimports=["pystray._darwin" if IS_MAC else "pystray._win32"],
    excludes=["tkinter", "numpy", "pytest", "setuptools", "pip"],
)
pyz = PYZ(a.pure)

if IS_MAC:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="TrendyKey",
              console=False, upx=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="TrendyKey", upx=False)
    app = BUNDLE(
        coll,
        name="TrendyKey.app",
        icon=os.path.join(ROOT, "assets", "icon.icns"),
        bundle_identifier="online.sasindubandara.trendykey",
        version=VERSION,
        info_plist={
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "LSUIElement": True,          # menu bar only, no Dock icon
            "LSMinimumSystemVersion": "11.0",
            "NSHighResolutionCapable": True,
            "NSHumanReadableCopyright": "Sasindu Bandara",
        },
    )
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="TrendyKey",
              console=False, upx=False,
              icon=os.path.join(ROOT, "assets", "icon.ico"))
