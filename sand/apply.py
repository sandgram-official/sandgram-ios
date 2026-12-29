"""Applies Sandgram to the sources of Telegram for iOS. Usage: apply.py <sources>"""
import json
import os
import re
import sys

ROOT = sys.argv[1]
BUNDLE = 'org.sandgram.ios'
TEAM = 'SANDGRAM00'

def edit(path, *changes):
    full = os.path.join(ROOT, path)
    text = open(full, encoding='utf-8').read()
    for old, new, count in changes:
        found = text.count(old)
        if found != count:
            sys.exit(f'{path}: expected {count}, found {found}: {old[:70]!r}')
        text = text.replace(old, new)
    open(full, 'w', encoding='utf-8').write(text)
    print('OK', path)

# Имя, ссылки и значки.
edit('Telegram/BUILD',
    ('<key>CFBundleDisplayName</key>\n    <string>Telegram</string>', '<key>CFBundleDisplayName</key>\n    <string>Sandgram</string>', 2),
    ('<key>CFBundleName</key>\n    <string>Telegram</string>', '<key>CFBundleName</key>\n    <string>Sandgram</string>', 7),
    ('                <string>telegram</string>\n', '                <string>sandgram</string>\n', 1),
    ('''        <dict>
            <key>CFBundleTypeRole</key>
            <string>Viewer</string>
            <key>CFBundleURLName</key>
            <string>{telegram_bundle_id}.compatibility</string>
            <key>CFBundleURLSchemes</key>
            <array>
                <string>tg</string>
                <string>tonsite</string>
                <string>ton</string>
                <string>tc</string>
            </array>
        </dict>
''', '', 1),
    ('''    alternate_icons = [
        ":{}".format(name) for name in alternate_icon_folders
    ],
''', '', 1))
for lang in ('ko', 'ar'):
    path = f'Telegram/Telegram-iOS/{lang}.lproj/InfoPlist.strings'
    full = os.path.join(ROOT, path)
    text = open(full, encoding='utf-8').read()
    text, n = re.subn(r'("CFBundleDisplayName"\s*=\s*)"[^"]*"', r'\1"Sandgram"', text)
    if n != 1:
        sys.exit(f'{path}: name not found')
    open(full, 'w', encoding='utf-8').write(text)
    print('OK', path)

# Без общей папки (так бывает при установке через свой Apple ID) данные лежат в папке самой программы.
# Чужих значков в настройках нет.
app = os.path.join(ROOT, 'submodules/TelegramUI/Sources/AppDelegate.swift')
text = open(app, encoding='utf-8').read()
text, n = re.subn(r'(getAvailableAlternateIcons: \{\n).*?(\n        \}, getAlternateIconName)', r'\1            return []\2', text, flags=re.S)
if n != 1:
    sys.exit('AppDelegate: icons not found')
open(app, 'w', encoding='utf-8').write(text)
edit('submodules/TelegramUI/Sources/AppDelegate.swift',
    ('let maybeAppGroupUrl = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName)',
     'let maybeAppGroupUrl: URL? = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName) ?? sandgramDataUrl()', 1),
    ('private var lastCheckForUpdatesTimestamp: Double?',
     '''private func sandgramDataUrl() -> URL? {
        guard let base = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first else {
            return nil
        }
        let url = base.appendingPathComponent("Sandgram", isDirectory: true)
        try? FileManager.default.createDirectory(at: url, withIntermediateDirectories: true, attributes: nil)
        return url
    }
    
    private var lastCheckForUpdatesTimestamp: Double?''', 1))

# Без отладочных файлов: они занимают место и время.
edit('build-system/Make/Make.py',
    ("                '--apple_generate_dsym',\n", '', 1),
    ("                '--output_groups=+dsyms',\n", '', 1))

# Без расширений: с бесплатным Apple ID они только мешают установке.
with open(os.path.join(ROOT, '.bazelrc'), 'a', encoding='utf-8') as f:
    f.write('\nbuild --//Telegram:disableExtensions\n')
print('OK .bazelrc')

import logo
logo.save_ios(os.path.join(ROOT, 'Telegram/Telegram-iOS/Telegram.icon'))
print('OK icon')

config = {
    'bundle_id': BUNDLE, 'team_id': TEAM,
    'api_id': os.environ['TG_API_ID'].strip(), 'api_hash': os.environ['TG_API_HASH'].strip(),
    'is_internal_build': 'false', 'is_appstore_build': 'true', 'appstore_id': '0',
    'app_specific_url_scheme': 'sandgram', 'premium_iap_product_id': '',
    'enable_siri': False, 'enable_icloud': False,
}
if not re.fullmatch(r'\d+', config['api_id']) or not re.fullmatch(r'[0-9a-f]{32}', config['api_hash']):
    sys.exit('Секреты TG_API_ID и TG_API_HASH не заданы или записаны с ошибкой')
json.dump(config, open(os.path.join(ROOT, 'sandgram.json'), 'w'))
print('OK config')
