"""Правки Sandgram поверх клиента Telegram на Loom."""
import sys
from pathlib import Path

root = Path(sys.argv[1])


def replace(file, old, new):
    path = root / file
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        sys.exit(f"{file}: ожидалось одно место, найдено {text.count(old)}: {old[:80]}")
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
    print("ok", file)


# Пробная сборка умеет открываться с примером чатов, без входа в аккаунт.
replace("tools/package-app/package.py",
        'self.script, "--configuration", configuration,',
        'self.script, "--sample-account", "--configuration", configuration,')
