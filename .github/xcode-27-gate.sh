#!/bin/bash
# 在 macos-26 runner 上选择 Xcode 27；没有则回退到最新可用版本并打印报告。
set -e
ls -d /Applications/Xcode*.app 2>/dev/null || true
DEV=/Applications/Xcode_27.app
if [ -d "$DEV" ]; then
  sudo xcode-select -s "$DEV/Contents/Developer"
elif [ -d "/Applications/Xcode-beta.app" ]; then
  sudo xcode-select -s "/Applications/Xcode-beta.app/Contents/Developer"
else
  echo "no Xcode 27 installed on this runner"
fi
xcodebuild -version