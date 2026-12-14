# Future Roadmap — Quiet Faces Phone & Watch Companion

This plan covers the next batch of companion UX improvements (**Phase 0**) followed by the architectural upgrades (**Phases 1–3**) so adding new watch faces and shipping app updates no longer require manually rebuilding and sideloading both `:phone` and `:bridge` via ADB:

0. **Phase 0 (Next Up) — Companion UX & Watch Control Features**: Live Watch Status & Installed Face Indicator, Recent / Quick-Switch Bar, AOD Preview Toggle, Remote "Activate on Watch" Button, and Style Filters Beyond Collections.
1. **Phase 1 — Thin Watch Bridge (`ChannelClient` APK streaming)**: Update **only `:phone`** when adding or editing watch faces; `:bridge` becomes a tiny one-time install on the watch.
2. **Phase 2 — In-App Self-Update via GitHub Releases**: Let `:phone` check `Tho391/quiet-faces` GitHub Releases, download a signed APK, verify its SHA-256 checksum, and launch the Android installer.
3. **Phase 3 (Optional) — Sharded & Multi-Source Face Catalog**: Fetch new watch face packs and Push packages lazily from multiple GitHub Release / HTTPS JSON links so new faces require **zero** APK updates on either device.

---

## Phase 0 (Next Up) — Companion UX & Watch Control Features

### 1. Live Watch Status & Installed Face Indicator
- **`:bridge` (`bridge/src/main/java/dev/quietfaces/phone/FaceReceiver.kt`)**:
  - Handle `/quietfaces/status` in `onMessageReceived`: query `WatchFacePushManagerFactory.createWatchFacePushManager(this).listWatchFaces().installedWatchFaceDetails.firstOrNull()`, extract the installed face ID via `packageName.substringAfterLast('.')`, and reply on `/quietfaces/status_result`.
- **`:phone` (`phone/src/main/java/dev/quietfaces/phone/MainActivity.java`)**:
  - Call `queryWatchStatus()` in `onStart()` and when tapping the status pill: check `Wearable.getNodeClient(this).getConnectedNodes()` and send `/quietfaces/status` when 1 watch is connected.
  - Render a compact **Watch Status Pill** below the gallery header showing a live dot (mint = connected, amber = checking / multiple, grey = disconnected), watch `displayName`, and formatted installed face (e.g. `Galaxy Watch5 Pro · Stack · Ice`).
  - Highlight the matching gallery card with a mint `"ON WATCH"` badge and pre-select its installed appearance when opening details.
  - Parse `"Installed <id>..."` from `/quietfaces/result` so the status pill and `"ON WATCH"` badge update immediately after pushing.

### 2. Recent / Quick-Switch Bar
- **`:phone` (`MainActivity.java`)**:
  - Persist up to 5 recent face IDs in `SharedPreferences` (`"recent_faces"`), seeded from `installedFaceId` if empty and updated on every successful push.
  - Render a compact horizontal **`RECENTLY PUSHED`** strip above the face count (hidden when empty). Each pill shows a `24dp` circular thumbnail (`looks/<id>.png`) + formatted name (`Stack · Ice`); tapping opens `showFace(name, index, suffix)` directly with that appearance pre-selected.

### 3. AOD (Always-On Display) Preview Toggle
- **`:phone` (`phone/src/main/java/dev/quietfaces/phone/Watch5ProPreview.java`)**:
  - Add `setAodMode(boolean enabled)` applying a `ColorMatrixColorFilter` (saturation `0.22f`, RGB scale `0.52f`) to `screenView` and `backScreenView`, dimming screen alpha to `0.88f` (`200ms`), and suppressing the bright sapphire glass glare in `dispatchDraw`.
- **`:phone` (`MainActivity.java`)**:
  - Add a segmented **`Active` | `AOD`** toggle pill inside the Watch5 Pro showcase card on the detail screen, updating both `hero.setAodMode(isAod)` and the preview caption (`"Galaxy Watch5 Pro · Active display"` vs `"Galaxy Watch5 Pro · Always-On Display"`).

### 4. Remote "Activate on Watch" Button
- **`:bridge` (`FaceReceiver.kt`)**:
  - Handle `/quietfaces/activate`: if `com.google.wear.permission.SET_PUSHED_WATCH_FACE_AS_ACTIVE` is granted, call `manager.setWatchFaceAsActive(face.slotId)` and reply on `/quietfaces/result` with `"Activated <id> on your watch."` (or `"Send a face from the phone first."` if empty).
  - If permission is missing or activation throws, launch `BridgeActivity` (`FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_SINGLE_TOP`) and reply `"Opened Quiet Faces on your watch. Tap Activate face to confirm."`.
- **`:phone` (`MainActivity.java`)**:
  - Add a secondary outlined pill button `"Activate on watch"` directly below `"Send to watch"` on the detail screen, sending `/quietfaces/activate` via `MessageClient`.

### 5. Style Filters Beyond Collections
- **`:phone` (`MainActivity.java`)**:
  - Add a compact secondary horizontal style-chip row below the collection chips with `All styles`, `Big Digits`, `Minimal`, `Data-Rich`, and `Analog` mapped from `tools/catalog.py`:
    - **Big Digits**: `Stack`, `Monolith`, `Kinetic`, `Fragment`, `Mint`, `Titan`, `Noir`, `Beacon`, `Retro`
    - **Minimal**: `Stealth`, `Noir`, `Eclipse`, `Solace`, `Focus`, `Reverie`, `Canvas`, `Prism`
    - **Data-Rich**: `Agenda`, `Endurance`, `Reserve`, `Pulse`, `Momentum`, `Apex`, `Atmos`, `Meridian`, `Beacon`, `Terminal`, `Matrix`, `Chronicle`, `Rhythm`, `Astral`
    - **Analog**: `Heritage`
  - Combine `query` + `collection` + `styleFilter` in `render(...)`.

### Phase 0 Verification Checklist
- Run `./gradlew :phone:assembleDebug :phone:lint :bridge:assembleDebug :bridge:lint` (0 errors, 0 lint issues).
- Install `:phone` on Galaxy A36 and `:bridge` on Galaxy Watch5 Pro.
- Verify live watch status + `"ON WATCH"` badge on launch, `RECENTLY PUSHED` quick-switch strip, style filter chips, `Active` / `AOD` toggle, and `"Activate on watch"` end-to-end.

---

## Phase 1 — Thin Watch Bridge via Wear OS `ChannelClient`

### Goal
Move the 90 validated Watch Face Push packages (`*.apk` + `*.token`, ~120 MB) out of `:bridge` and into `:phone` (or on-demand cache), streaming only the selected face (`~1.3 MB`) to the watch over `ChannelClient` when the user taps **Send to watch**.

### Current vs. Target Architecture
- **Current**: `:phone` sends `/quietfaces/install` with the face ID via `MessageClient` -> `:bridge` reads `assets/faces/<id>.apk` + `<id>.token` locally -> calls `WatchFacePushManager`.
- **Target**:
  1. `:phone` opens a `ChannelClient` channel to the connected watch node on `/quietfaces/face-stream/<id>`.
  2. `:phone` streams a compact payload:
     - 4-byte big-endian `tokenLength`
     - UTF-8 `token` bytes
     - Raw validated `<id>.apk` bytes
  3. `:bridge` (`FaceReceiver.kt`) receives the channel stream in `onChannelOpened(ChannelClient.Channel)`, reads the token and writes the APK to `cacheDir/pending-face.apk`, invokes `WatchFacePushManager.addWatchFace` / `updateWatchFace`, deletes the temp APK, and sends `/quietfaces/result` back via `MessageClient`.

### Files to Modify
- `tools/push/build-catalog.sh` & `tools/push/check-catalog.py`:
  - Output generated `*.apk` and `*.token` to `phone/src/main/assets/faces/` instead of `bridge/src/main/assets/faces/`.
  - Keep `bridge/src/main/assets/faces/` empty (or remove its `.gitignore` entry if no longer used).
- `bridge/src/main/AndroidManifest.xml`:
  - Add `<action android:name="com.google.android.gms.wearable.CHANNEL_EVENT" />` to `FaceReceiver`'s intent-filter alongside `MESSAGE_RECEIVED`.
- `bridge/src/main/java/dev/quietfaces/phone/FaceReceiver.kt`:
  - Override `onChannelOpened(channel: ChannelClient.Channel)` (or `onInputClosed`) using `ChannelClient.getInputStream(channel)` on a background coroutine/executor.
  - Validate the face ID from `channel.path`, read `[tokenLength][token][apkBytes]`, enforce a reasonable max size guard (e.g., 20 MB), install via `WatchFacePushManagerFactory`, and reply via `MessageClient`.
  - Keep `/quietfaces/install` fallback temporarily if desired, or remove once `:phone` and `:bridge` are bumped together.
- `phone/src/main/java/dev/quietfaces/phone/MainActivity.java`:
  - Replace `MessageClient.sendMessage(..., "/quietfaces/install", ...)` with `Wearable.getChannelClient(this).openChannel(nodeId, "/quietfaces/face-stream/" + faceId)` and stream `[token + apk]` on a background thread.
  - Show progress states on the CTA (`"Transferring to watch…"`, then `"Installing on watch…"`).

### Verification
- `:bridge` APK size drops from ~120 MB to ~2–3 MB.
- Adding a new face or tweaking an existing face only requires rebuilding/installing `:phone`.
- Test pushing a face over Bluetooth (with watch Wi-Fi/ADB disabled) to confirm `ChannelClient` transfer + `WatchFacePushManager` install succeeds cleanly.

---

## Phase 2 — In-App Update via GitHub Releases

### Goal
Allow `:phone` to check for newer releases on `https://github.com/Tho391/quiet-faces/releases`, download the updated `QuietFaces-phone-vX.Y.apk`, verify integrity, and prompt the user to install it in-app.

### Prerequisites (Signing & Versioning)
- **Stable release keystore**: Never ship GitHub Release APKs signed with the ephemeral `~/.android/debug.keystore`. Create and back up a dedicated release keystore so in-app APK upgrades preserve app data/favorites and match `:bridge`'s Wear OS Data Layer signing certificate.
- **Consistent versioning**: Increment `versionCode` and `versionName` in `phone/build.gradle` for every release tag (e.g., tag `v1.2.0` -> `versionCode 120`, `versionName "1.2.0"`).

### Implementation Steps
1. **Permissions & `FileProvider`** (`phone/src/main/AndroidManifest.xml` + `phone/src/main/res/xml/file_paths.xml`):
   - Add `<uses-permission android:name="android.permission.INTERNET" />`
   - Add `<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />`
   - Register an `androidx.core.content.FileProvider` (or a minimal custom `FileProvider` / `android:exported="false"` provider) scoped to `cache-path` `updates/` so `ACTION_VIEW` / `ACTION_INSTALL_PACKAGE` can share the downloaded APK URI safely on Android 8+.
2. **Release Metadata & Check** (`phone/src/main/java/dev/quietfaces/phone/UpdateChecker.java`):
   - Query `https://api.github.com/repos/Tho391/quiet-faces/releases/latest` (with `Accept: application/vnd.github+json` and 10s timeouts) on a background thread.
   - Cache the last check timestamp in `SharedPreferences` (e.g., auto-check at most once every 24 hours on launch, plus a manual `"Check for updates"` action in the header or menu).
   - Parse `tag_name` (compare semver/integer version against `BuildConfig.VERSION_NAME` / `VERSION_CODE`), `body` (release notes), and `assets[]` to find:
     - `QuietFaces-phone-*.apk` (`browser_download_url`, `size`)
     - Optional `SHA256SUMS.txt` asset for cryptographic verification before prompting install.
3. **Download, Verify & Install UI** (`MainActivity.java`):
   - If a newer version is available, show a clean Material dialog or top banner (`"Update available · vX.Y"`, release notes summary, `"Update now"` / `"Later"`).
   - Download the APK to `getCacheDir()/updates/quiet-faces-update.apk` with a progress indicator.
   - Verify SHA-256 against `SHA256SUMS.txt` (abort and delete file on mismatch).
   - Check `getPackageManager().canRequestPackageInstalls()`:
     - If `false`:
       1. Show an in-app rationale dialog explaining why *"Allow from this source"* is needed for GitHub Release self-updates (`"Allow Quiet Faces to install updates"`).
       2. Store `pendingUpdateApk` path in `SharedPreferences` / field and open `Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES` with `Uri.parse("package:" + getPackageName())` (via `ActivityResultLauncher` or `onResume()`).
       3. When returning to the app, re-check `canRequestPackageInstalls()`: if granted, auto-launch the `FileProvider` install intent immediately; if still denied, show a non-blocking message and clean up or retry on next tap.
     - If `true`: launch `Intent(Intent.ACTION_VIEW)` with `FileProvider.getUriForFile(...)`, MIME type `application/vnd.android.package-archive`, and `FLAG_GRANT_READ_URI_PERMISSION`.
   - Clean up stale APKs in `cacheDir/updates/` on app startup.

### Optional CI Automation (`.github/workflows/release.yml`)
- Trigger on pushing a tag `v*.*.*`:
  - Build `:phone:assembleRelease` (signed via encrypted GitHub Actions secrets).
  - Generate `SHA256SUMS.txt`.
  - Publish the APK and checksums to the GitHub Release automatically.

### Verification
- Build an older `versionCode` locally, publish or mock a newer GitHub Release, and verify:
  - Update prompt appears once per 24h (or on manual check).
  - Tampered checksum aborts safely.
  - Valid APK triggers Android's package installer and upgrades `:phone` in-place while preserving saved favorites.

---

## Phase 3 (Optional) — Sharded & Multi-Source Face Catalog

Once **Phase 1** (`ChannelClient` streaming) and **Phase 2** (GitHub Releases client) are in place, you can decouple watch faces from the `:phone` APK without letting a single `catalog.json` grow huge:

### 1. Sharded Index + Lazy Pack JSONs (instead of one giant JSON)
- **`index.json` (~1–3 KB)**: Tiny root manifest listing available packs (`id`, `title`, `count`, `url`, `updatedAt`, `sha256`).
- **Per-pack JSONs** (`everyday.json`, `prestige.json`, `seasonal-2026.json`, etc.): Loaded **lazily** only when the user opens/filters that pack or searches, with HTTP `ETag` / `If-None-Match` (`304 Not Modified`) caching so unchanged packs cost 0 bytes.

### 2. Support Multiple Catalog JSON Links (Custom / Extra Packs)
- Store a list of enabled catalog URLs in `SharedPreferences`:
  - **Default**: Official `Tho391/quiet-faces` `index.json` on GitHub Releases.
  - **User-added**: Ability to paste additional HTTPS `*.json` pack/index links (e.g. personal experimental packs, seasonal packs, or separate repos).
- **Unified Schema**: Every pack JSON follows the same schema (`schemaVersion`, `packId`, `packTitle`, `faces[]` with `id`, `name`, `previewUrl`, `looks[]` containing `apkUrl`, `token`, `sha256`, `sizeBytes`).
- **Safety**: Enforce HTTPS-only URLs, namespace face IDs by `packId` to avoid collisions, and verify `sha256` on every downloaded Push APK before streaming it to `:bridge`.

### 3. Keep Storage & Memory Small
- Serve lightweight **WebP** thumbnails (`~15–25 KB` each) with an in-memory + disk thumbnail cache.
- Download a face's Push `.apk` + `.token` **only on demand** when tapping **Send to watch**, and evict old cached APKs using an LRU cap (e.g. keep at most the last 5 pushed APKs in `cacheDir`).
- **Result**: Adding dozens or hundreds of new watch faces across multiple packs requires **zero** app updates on either the phone or the watch, while keeping initial load instant.
