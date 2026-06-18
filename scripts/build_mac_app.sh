#!/usr/bin/env bash
# Build dist/Clio.app — double-click to open Obsidian vault.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP_NAME="Clio"
INSTALL_DIR="/Applications"
DIST="$ROOT/dist"
mkdir -p "$DIST"
APP="$DIST/$APP_NAME.app"
ICON_PNG="$ROOT/macOS/app-icon.png"
ICON_JPG="$ROOT/macOS/app-icon.jpg"
ICON_SRC="$ROOT/macOS/icon.png"
ICON_ICNS="$ROOT/macOS/AppIcon.icns"
APPLESCRIPT_SRC="$ROOT/macOS/Clio.applescript"
TMP_AS="$ROOT/macOS/.clio-launch.applescript"

pick_icon_source() {
  if [[ -f "$ICON_PNG" ]]; then
    echo "$ICON_PNG"
  elif [[ -f "$ICON_JPG" ]]; then
    echo "$ICON_JPG"
  else
    return 1
  fi
}

render_icon_png() {
  local src="$1"
  sips -s format png -z 1024 1024 "$src" --out "$ICON_SRC" >/dev/null
}

ICON_IN="$(pick_icon_source)" || {
  echo "Icon missing — add macOS/app-icon.png (muse artwork)" >&2
  exit 1
}

if [[ ! -f "$ICON_SRC" ]] || [[ "$ICON_IN" -nt "$ICON_SRC" ]]; then
  render_icon_png "$ICON_IN"
fi

rm -rf "$ROOT/macOS/icon.iconset"
mkdir -p "$ROOT/macOS/icon.iconset"
for size in 16 32 128 256 512; do
  sips -z "$size" "$size" "$ICON_SRC" --out "$ROOT/macOS/icon.iconset/icon_${size}x${size}.png" >/dev/null
  dbl=$((size * 2))
  sips -z "$dbl" "$dbl" "$ICON_SRC" --out "$ROOT/macOS/icon.iconset/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns "$ROOT/macOS/icon.iconset" -o "$ICON_ICNS"

sed "s|__CLIO_ROOT__|$ROOT|g" "$APPLESCRIPT_SRC" >"$TMP_AS"
rm -rf "$APP"
osacompile -o "$APP" "$TMP_AS"

PLIST="$APP/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleName 'Clio'" "$PLIST" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName 'Clio'" "$PLIST" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Add :CFBundleDisplayName string 'Clio'" "$PLIST"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier ir.benji.clio" "$PLIST" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Add :CFBundleIdentifier string ir.benji.clio" "$PLIST"
/usr/libexec/PlistBuddy -c "Set :LSMinimumSystemVersion 13.0" "$PLIST" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Set :LSApplicationCategoryType public.app-category.productivity" "$PLIST" 2>/dev/null || true

RES="$APP/Contents/Resources"
cp "$ICON_ICNS" "$RES/AppIcon.icns"
cp "$ICON_ICNS" "$RES/applet.icns"
rm -f "$RES/Assets.car"
/usr/libexec/PlistBuddy -c "Set :CFBundleIconFile AppIcon" "$PLIST" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Add :CFBundleIconFile string AppIcon" "$PLIST"
/usr/libexec/PlistBuddy -c "Set :CFBundleIconName AppIcon" "$PLIST" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Add :CFBundleIconName string AppIcon" "$PLIST"

mkdir -p "$APP/Contents/Resources/bin"
sed "s|__CLIO_ROOT__|$ROOT|g" "$ROOT/macOS/Clio.launcher" >"$APP/Contents/Resources/bin/launch.sh"
chmod +x "$APP/Contents/Resources/bin/launch.sh"

xattr -cr "$APP" 2>/dev/null || true
if command -v codesign >/dev/null 2>&1; then
  codesign --force --deep --sign - "$APP" >/dev/null 2>&1 || true
fi

chmod +x "$ROOT/scripts/launch_clio.sh"
touch "$APP"

INSTALL_APP="$INSTALL_DIR/$APP_NAME.app"
INSTALL_CMD="$INSTALL_DIR/$APP_NAME.command"
rm -rf "$INSTALL_APP" 2>/dev/null || true
ditto "$APP" "$INSTALL_APP"
xattr -cr "$INSTALL_APP" 2>/dev/null || true
if command -v codesign >/dev/null 2>&1; then
  codesign --force --deep --sign - "$INSTALL_APP" >/dev/null 2>&1 || true
fi
touch "$INSTALL_APP"
if [[ -x /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister ]]; then
  /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister \
    -f -R -trusted "$INSTALL_APP" >/dev/null 2>&1 || true
fi

cat >"$INSTALL_CMD" <<EOF
#!/bin/bash
export CLIO_GUI=1
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:\${PATH:-}"
cd "$ROOT" || exit 1
exec /bin/bash "$ROOT/scripts/launch_clio.sh" --app >>"$ROOT/data/audit/launch.log" 2>&1
EOF
chmod +x "$INSTALL_CMD"
xattr -cr "$INSTALL_CMD" 2>/dev/null || true

echo "Built: $APP"
echo "Installed: $INSTALL_APP"
echo "Fallback: $INSTALL_CMD"
echo ""
echo "Double-click Clio.app → opens Obsidian vault (vault/)"
