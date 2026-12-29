#!/bin/bash
# Одноразовый сертификат сборки. Живёт только на этом сервере и никому не даёт прав.
set -euo pipefail
S=$RUNNER_TEMP/sign
mkdir -p "$S/out/profiles" "$S/out/certs"
O=/usr/bin/openssl
cat > "$S/c.cnf" <<C
[req]
distinguished_name=d
x509_extensions=e
prompt=no
[d]
CN=Sandgram Build
OU=SANDGRAM00
O=Sandgram
[e]
basicConstraints=critical,CA:false
keyUsage=critical,digitalSignature
extendedKeyUsage=critical,codeSigning
C
$O req -x509 -newkey rsa:2048 -nodes -days 30 -config "$S/c.cnf" -keyout "$S/key.pem" -out "$S/cert.pem" 2>/dev/null
$O pkcs12 -export -inkey "$S/key.pem" -in "$S/cert.pem" -out "$S/id.p12" -passout pass:build
K=$RUNNER_TEMP/build.keychain-db
security create-keychain -p build "$K"
security set-keychain-settings "$K"
security unlock-keychain -p build "$K"
security import "$S/id.p12" -k "$K" -P build -T /usr/bin/codesign -T /usr/bin/security
security set-key-partition-list -S apple-tool:,apple: -s -k build "$K" >/dev/null
security list-keychains -d user -s "$K" login.keychain-db
security find-identity -p codesigning
python3 "$(dirname "$0")/profiles.py" "$S/cert.pem" "$S/key.pem" "$S/out/profiles"
security cms -D -i "$S/out/profiles/Telegram.mobileprovision" | head -5
rm -f "$S/key.pem" "$S/id.p12"
