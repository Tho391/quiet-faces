#!/bin/bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
destination="$root/bridge/src/main/assets/faces"
mkdir -p "$destination"
while IFS= read -r name || [[ -n "$name" ]]; do
    base="$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')"
    for suffix in "" "_gold" "_ice"; do
        style="$base$suffix"
        echo "Building $style"
        tools/push/build-push-apk.sh "$destination" "$style"
        sed -n 's/^No failing checks detected, generated token: //p' "$destination/validation.txt" > "$destination/$style.token"
        test -s "$destination/$style.token"
    done
done < phone/src/main/assets/names.txt
./gradlew :app:assembleDebug
