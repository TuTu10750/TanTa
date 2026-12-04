#!/bin/bash
set -e
export scheme=LiveContainer
export archive_path=archive
CDPATH= cd -- "$(dirname -- "$0")/.."
xcodebuild -version
sh .github/prepare_dependencies.sh
xcodebuild archive -archivePath "$archive_path" -scheme "$scheme" -project LiveContainer.xcodeproj -sdk iphoneos -arch arm64 -configuration Release CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO
mv "$archive_path.xcarchive/Products/Applications" Payload
zip -r -y "$scheme.ipa" Payload -x "._*" -x ".DS_Store" -x "__MACOSX"
ls -l "$scheme.ipa"
