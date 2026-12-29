"""Правки Sandgram поверх клиента Telegram для macOS (экраны на Loom)."""
import os
import plistlib
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
BUNDLE = "org.sandgram.mac"


def edit(file, change):
    path = root / file
    text = path.read_text(encoding="utf-8")
    new = change(text)
    if new == text:
        sys.exit(f"{file}: ничего не изменилось")
    path.write_text(new, encoding="utf-8")
    print("ok", file)


def once(old, new):
    def change(text):
        if text.count(old) != 1:
            sys.exit(f"ожидалось одно место, найдено {text.count(old)}: {old[:90]}")
        return text.replace(old, new)
    return change


# Своё имя программы: рядом с настоящим Telegram, с отдельными данными и ключами.
for file in ("Telegram.xcodeproj/project.pbxproj",
             "Telegram-Mac/app/main.swift",
             "packages/ApiCredentials/Sources/ApiCredentials/Config.swift",
             "packages/LoomPlugins/Sources/LoomPluginsCore/PluginDeveloperVerifier.swift"):
    edit(file, lambda text: text.replace("ru.keepcoder.Telegram", BUNDLE))

CONFIG = "packages/ApiCredentials/Sources/ApiCredentials/Config.swift"
edit(CONFIG, once('return "6N38VWS5BX"', 'return "SANDGRAM00"'))
# Без платной подписи Apple общая папка группы недоступна: храним в своей.
edit(CONFIG, once("public static var ownFolder: URL?",
                  "public static var ownFolder: URL? = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)"
                  '.first?.appendingPathComponent("Sandgram", isDirectory: true)'))

# Свои api_id и api_hash из секретов GitHub, в файлах их нет.
api_id, api_hash = os.environ.get("TG_API_ID", "").strip(), os.environ.get("TG_API_HASH", "").strip()
if re.fullmatch(r"\d{1,10}", api_id) and re.fullmatch(r"[0-9a-f]{32}", api_hash):
    edit(CONFIG, lambda text: re.sub(r'\?\? 9\b', f"?? {api_id}", re.sub(r'\?\? "[0-9a-f]{32}"', f'?? "{api_hash}"', text)))
elif os.environ.get("NEED_API"):
    print("::warning::Нет секретов TG_API_ID и TG_API_HASH: войти в аккаунт в этой сборке нельзя")

# Обновления Telegram поставили бы поверх Sandgram обычный Telegram.
edit("Telegram-Mac/updater/AppUpdater.swift",
     once("private var updatesManagedByAdministrator: Bool {", "private var updatesManagedByAdministrator: Bool {\n    return true\n}\n\nprivate var updatesTurnedOffInSettings: Bool {"))
edit("Telegram-Mac/Release.xcconfig",
     lambda text: re.sub(r"SFEED_URL = .*", "SFEED_URL = https:$(SIMPLE_SLASH)/localhost/none.xml", text))

info = root / "Telegram-Mac/Info.plist"
plist = plistlib.loads(info.read_bytes())
plist["CFBundleName"] = plist["CFBundleDisplayName"] = "Sandgram"
# Ссылки tg:// остаются за обычным Telegram.
plist.pop("CFBundleURLTypes", None)
info.write_bytes(plistlib.dumps(plist, sort_keys=False))
print("ok Info.plist")

if "--icon" in sys.argv:
    import logo
    full, small = logo.draw(False), logo.draw(True)
    for file in (root / "Telegram-Mac/Assets.xcassets/AppIcon.appiconset").glob("Logo_*.png"):
        size = int(re.search(r"Logo_(\d+)", file.name)[1])
        logo.icon(full if size > 192 else small, size, 0.098).save(file)
    print("ok icon")
