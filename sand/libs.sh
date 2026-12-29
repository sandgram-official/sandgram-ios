#!/bin/bash
# Библиотеки: звонки, видео, шифрование. Готовые берутся из кэша.
set -uo pipefail
cd "$T"
mkdir -p ~/logs
# Только процессоры Apple: вдвое меньше работы.
# Mozjpeg берёт свои заголовки из сборки для Intel, ему нужны обе.
cat > ~/arm64.xcconfig <<'X'
SAND_ARCHS_Mozjpeg = arm64 x86_64
ARCHS = $(SAND_ARCHS_$(PROJECT_NAME):default=arm64)
X
export XCODE_XCCONFIG_FILE="$HOME/arm64.xcconfig"
sh scripts/configure_frameworks.sh > ~/logs/libs.log 2>&1
code=$?
grep -E '^(framework-stamp: [^ ]+ (is|requires|outputs)|build-timing)' ~/logs/libs.log | tail -60
if [ $code != 0 ]; then
  grep -nE 'error:|FAILED|fatal:' ~/logs/libs.log | head -30
  tail -60 ~/logs/libs.log
fi
df -h / | tail -1
exit $code
