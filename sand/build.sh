#!/bin/bash
# build.sh <конфигурация>
set -euxo pipefail
cd "$T"
mkdir -p ~/logs "$C"
python3 -u build-system/Make/Make.py \
  --bazelUserRoot="$HOME/b" --cacheDir="$C" \
  build \
  --configurationPath=sandgram.json \
  --codesigningInformationPath="$RUNNER_TEMP/sign/out" \
  --configuration="$1" --buildNumber="$N" --continueOnError 2>&1 | tee ~/logs/build.log | grep -vE '^\[[0-9,]+ / [0-9,]+\]|^ +(Swift|Compiling|Action)' 
ls -l bazel-bin/Telegram/Telegram.ipa
