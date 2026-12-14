#!/bin/bash
# Build a separate package for the Wear OS Watch Face Push marketplace.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
: "${ANDROID_HOME:?Set ANDROID_HOME to your Android SDK directory}"
: "${WFF_PUSH_VALIDATOR:?Set WFF_PUSH_VALIDATOR to the official validator CLI jar}"
build_tools="${ANDROID_BUILD_TOOLS_VERSION:-36.0.0}"
output="${1:-$root/build/watch-face-push}"
style="${2:-studio}"
if [[ ! "$style" =~ ^[a-z][a-z0-9_]*$ ]]; then
    echo "Invalid style name" >&2
    exit 1
fi
mkdir -p "$output"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
if [[ "$style" == studio ]]; then
  ./gradlew :app:assembleDebug -PpushFace
else
  python3 tools/push/generate-variants.py "$work/styles" "$style"
  if [[ ! -d "$work/styles/$style" ]]; then echo "Unknown style: $style" >&2; exit 1; fi
  ./gradlew :app:assembleDebug -PpushFace "-PpushStyle=$style" "-PpushResources=$work/styles/$style"
fi
cp app/build/outputs/apk/debug/app-debug.apk "$work/face.apk"
# The face declares hasCode=false. AGP still bundles its unused Kotlin runtime.
zip -dq "$work/face.apk" 'classes*.dex' 'kotlin/*' 'META-INF/*'
"$ANDROID_HOME/build-tools/$build_tools/zipalign" -f 4 "$work/face.apk" "$work/aligned.apk"
"$ANDROID_HOME/build-tools/$build_tools/apksigner" sign \
  --ks "${QUIET_PUSH_KEYSTORE:-$HOME/.android/debug.keystore}" \
  --ks-key-alias "${QUIET_PUSH_KEY_ALIAS:-androiddebugkey}" \
  --ks-pass "env:QUIET_PUSH_KEYSTORE_PASSWORD" \
  --key-pass "env:QUIET_PUSH_KEY_PASSWORD" \
  --out "$output/$style.apk" "$work/aligned.apk"
java -jar "$WFF_PUSH_VALIDATOR" --apk_path="$output/$style.apk" \
  --package_name=dev.quietfaces.phone | tee "$output/validation.txt"
if ! grep -q '^Validation is successful' "$output/validation.txt"; then
    echo "Watch Face Push validation failed." >&2
    exit 1
fi
echo "Validated package: $output/$style.apk"
