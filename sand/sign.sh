#!/bin/bash
# Локальная подпись «-»: платного сертификата Apple нет.
set -euo pipefail
app="$1"; src="$2"; tmp=$(mktemp -d)
rm -rf "$app/Contents/PlugIns/TelegramShare.appex"

rights() {
  cp "$1" "$tmp/r.plist"
  for key in com.apple.security.application-groups keychain-access-groups com.apple.developer.associated-domains com.apple.developer.maps; do
    /usr/libexec/PlistBuddy -c "Delete :$key" "$tmp/r.plist" 2>/dev/null || true
  done
}
sign() { codesign --force --timestamp=none --sign - "$@"; }

find "$app/Contents" \( -name '*.dylib' -o -name '*.framework' \) -not -path '*/XPCServices/*' -print0 | while IFS= read -r -d '' item; do sign "$item"; done
find "$app/Contents" \( -name '*.xpc' -o -name '*.app' \) -print0 | sort -rz | while IFS= read -r -d '' item; do
  name=$(basename "$item"); name="${name%.*}"; [ "$name" = "Telegram Apps" ] && name=LoomAppsHost
  file=$(find "$src/Telegram-Mac" -maxdepth 2 -name "$name.entitlements" | head -1)
  if [ -n "$file" ]; then rights "$file"; sign --entitlements "$tmp/r.plist" "$item"; else echo "без прав: $name"; sign "$item"; fi
done
rights "$src/Telegram-Mac/Telegram-Mac.entitlements"
sign --entitlements "$tmp/r.plist" "$app"
codesign --verify --deep --strict "$app" && echo "подписано"
