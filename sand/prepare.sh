#!/bin/bash
# Готовит сервер: нужный Xcode, место на диске, исходники Telegram.
set -euxo pipefail
X=$XCODE
sudo xcode-select -s "/Applications/Xcode_$X.app/Contents/Developer"
xcodebuild -version
df -h /
for old in /Applications/Xcode_*.app; do
  [ "$(readlink -f "$old")" = "$(readlink -f "/Applications/Xcode_$X.app")" ] || sudo rm -rf "$old"
done
sudo rm -rf ~/Library/Android /usr/local/share/dotnet /usr/local/lib/android ~/.dotnet || true
df -h /
python3 -m pip install --break-system-packages --quiet numpy pillow opencv-python-headless
git init -q "$T"
cd "$T"
git remote add origin https://github.com/TelegramMessenger/Telegram-iOS.git
git fetch -q --depth 1 origin "$IOS"
git checkout -q FETCH_HEAD
git submodule update --init --recursive --depth 1 --jobs 6
grep -q "\"xcode\": \"$X\"" versions.json
df -h /
