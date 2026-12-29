#!/bin/bash
# Запускает программу на виртуальном iPhone и делает снимки.
set -euxo pipefail
mkdir -p ~/pictures ~/app
unzip -q -o "$T/bazel-bin/Telegram/Telegram.ipa" -d ~/app
D=$(xcrun simctl list devices available -j | python3 -c "
import json, sys
all = [d for k, v in json.load(sys.stdin)['devices'].items() if 'iOS' in k for d in v if d['name'].startswith('iPhone')]
pro = [d for d in all if d['name'].endswith('Pro')]
print((pro or all)[-1]['udid'])")
xcrun simctl boot "$D"
xcrun simctl bootstatus "$D" -b
xcrun simctl ui "$D" appearance dark
xcrun simctl install "$D" ~/app/Payload/Telegram.app
xcrun simctl io "$D" screenshot ~/pictures/1-home.png
xcrun simctl launch "$D" org.sandgram.ios
sleep 20; xcrun simctl io "$D" screenshot ~/pictures/2-start.png
sleep 25; xcrun simctl io "$D" screenshot ~/pictures/3-later.png
cp ~/Library/Logs/DiagnosticReports/Telegram* ~/pictures/ 2>/dev/null || true
xcrun simctl spawn "$D" launchctl list | grep org.sandgram.ios
