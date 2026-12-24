#!/usr/bin/env bash
# Builds dist/TrendyKey-macOS-arm64.dmg (named after the Mac it runs on).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 -m PyInstaller --noconfirm --clean packaging/trendykey.spec
APP="dist/TrendyKey.app"
DMG="dist/TrendyKey-macOS-$(uname -m).dmg"

# Apple Silicon refuses to start unsigned code. An ad hoc signature is
# free and fixes that. It is not notarisation, so macOS still warns once.
codesign --force --deep --sign - --identifier online.sasindubandara.trendykey "$APP"
codesign --verify --strict "$APP"

STAGE="$(mktemp -d)"
cp -R "$APP" "$STAGE/"
cp packaging/READ-ME-FIRST.txt "$STAGE/READ ME FIRST.txt"
ln -s /Applications "$STAGE/Applications"
rm -f "$DMG"
hdiutil create -volname TrendyKey -srcfolder "$STAGE" -ov -format UDZO "$DMG" >/dev/null
rm -rf "$STAGE"
ls -lh "$DMG"
