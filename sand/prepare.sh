#!/bin/bash
# Готовит сервер и исходники. Нужны переменные T, APP и IOS.
set -euo pipefail
ls -d /Applications/Xcode*.app
# Xcode 27 этот код не собирает, берём последний 26.
new=$(ls -d /Applications/Xcode_26*.app 2>/dev/null | grep -vi beta | sort -V | tail -1 || true)
[ -z "$new" ] || sudo xcode-select -s "$new/Contents/Developer"
sw_vers; sysctl -n hw.ncpu hw.memsize; xcodebuild -version; df -h / | tail -1
now=$(cd "$(xcode-select -p)/../.." && pwd -P)
for x in /Applications/Xcode*.app; do
  [ "$(cd "$x" && pwd -P)" = "$now" ] || sudo rm -rf "$x"
done
sudo rm -rf ~/Library/Android ~/hostedtoolcache/CodeQL /usr/local/share/dotnet ~/.dotnet
xcrun simctl delete all 2>/dev/null || true
df -h / | tail -1

for p in cmake ninja nasm yasm meson automake libtool autoconf pkg-config; do
  brew list "$p" >/dev/null 2>&1 || brew install -q "$p" 2>&1 | tail -1
done
arch -x86_64 /usr/bin/true 2>/dev/null || sudo softwareupdate --install-rosetta --agree-to-license | tail -1
xcrun metal --version >/dev/null 2>&1 || xcodebuild -downloadComponent MetalToolchain | tail -1
command -v rustup || { brew install -q rustup; rustup default stable; }
cargo --version; cmake --version | head -1

git config --global url."https://github.com/".insteadOf "git@github.com:"
git clone -q --filter=blob:none --single-branch --branch loom https://github.com/TelegramMessenger/telegram-macos.git "$T"
cd "$T"
git checkout -q "$APP"
git log -1 --format='%H %cd %s'
git config submodule.submodules/telegram-ios.update none
git config submodule.tools/agent-harness.update none
git clone -q --filter=blob:none --single-branch --branch loom-macos-pin https://github.com/TelegramMessenger/Telegram-iOS.git submodules/telegram-ios
git -C submodules/telegram-ios checkout -q "$IOS"
modules() {
  for n in 1 2 3 4; do
    git -C "$1" submodule update -q --init --recursive --depth 1 --jobs 4 && return 0
    sleep $((n * 10))
  done
  return 1
}
modules submodules/telegram-ios
modules .
git submodule status | cut -c1-70
df -h / | tail -1
