# Quiet Faces · Watch Face Studio 3.0

**Time. Function. Emotion.**

30 Signature Faces. Infinite Personalities. Designed for Endurance.

[Review the collection](review/Studio.png) · [Feature matrix and testing](STUDIO.md) · [Monochrome](review/Monochrome.png)

![All 30 XML layout previews with sample data](review/Overview.png)

One resource-only Wear OS watch face with 30 selectable styles, including a two-hand analog dial. The collection targets the black Galaxy Watch5 Pro. These images use sample data and approximate fonts. Version 3.0 has been installed on a Galaxy Watch5 Pro. Full on-watch validation remains outstanding.

Long-press Quiet Faces and open **Customize → Studio · style**. The editor lists styles 01–30 in collection order. Try Stack for large digits, Stealth for a bare clock, or Reserve for charge status. Motorcycle mode replaces the center with a large digital clock. Tapping the clock has no action.

## Getting started

You need JDK 17, Android SDK 36, platform tools, and a Wear OS 4 or newer watch. Set `ANDROID_HOME` or configure the SDK in Android Studio.

```bash
./gradlew assembleDebug
```

Pair the watch using Wireless debugging, then connect with the IP and debug port shown on the watch.

```bash
adb pair WATCH_IP:PAIRING_PORT
adb connect WATCH_IP:DEBUG_PORT
adb devices -l
```

The pairing and debug ports differ. Install the watch face with the watch selected in ADB.

```bash
./gradlew :app:installDebug
```

The watch face APK is built under `app/build/outputs/apk/debug/`. Long-press the current watch face, add Quiet Faces, and choose **Customize** to select a style, font, color, or complication.

To install the optional Quiet Routes app, run `./gradlew :routes:installDebug`, then open it from the watch app list. Tap an empty destination to save an address. Tap a saved destination to open it in Maps, or long-press to edit it. Destinations are stored locally and sent to Google Maps when selected. Set up destinations while parked. Navigation and route confirmation depend on Maps.

### Phone and watch companions (Watch Face Push)

To browse faces on your phone and push individual designs to the watch, first generate the 90 validated Watch Face Push packages as described in [tools/push/README.md](tools/push/README.md), then build both companions:

```bash
./gradlew :bridge:assembleDebug :phone:assembleDebug
```

Install `bridge-debug.apk` on the watch and `phone-debug.apk` on the phone using the same signing certificate.

<table>
  <tr>
    <td align="center"><img src="review/PhoneGallery.png" alt="Quiet Faces phone gallery" width="280" /></td>
    <td align="center"><img src="review/PhoneDetail.png" alt="Quiet Faces phone detail with Galaxy Watch5 Pro preview" width="280" /></td>
  </tr>
  <tr>
    <td align="center">Collection gallery with Watch5 Pro frames</td>
    <td align="center">Face details &amp; appearance selector</td>
  </tr>
</table>

## Project structure

- `app/` — Resource-only Wear OS Watch Face Format package with all 30 selectable styles (`app/src/main/res/raw/watchface.xml`, drawables, strings, and watch face metadata).
- `phone/` — Android phone companion app (`MainActivity.java`) for browsing the 30 faces with circular previews, saving favorites, picking one of three appearances per face (`Original`, `Gold · Bold`, `Ice · Compact`), and sending a face to the watch.
- `bridge/` — Wear OS watch companion (`BridgeActivity.kt`, `FaceReceiver.kt`) that receives phone selections via the Wear OS Data Layer (`MessageClient`) and installs or updates the Watch Face Push slot (generated Push APKs under `bridge/src/main/assets/faces/` are excluded from Git).
- `routes/` — Optional Wear OS app (`Routes.java`) for storing local destinations and launching them in Google Maps.
- `tools/` — Studio XML/asset generator and validator (`faces.py`, `catalog.py`, `art.py`, `review.py`, `check_studio.py`), plus Watch Face Push catalog scripts in `tools/push/` (`generate-variants.py`, `build-push-apk.sh`, `build-catalog.sh`, `check-catalog.py`; see [tools/push/README.md](tools/push/README.md)).
- `review/` — Rendered XML layout previews and overview sheets (`Overview.png`, `Studio.png`, `Monochrome.png`, and per-face PNGs).

## Rebuild the studio

The checked-in XML and assets build directly. To change layouts on macOS with Python 3 and Pillow, edit the catalog or generator, then run from the root.

```bash
python3 tools/faces.py
python3 tools/check_studio.py
./gradlew assembleDebug lint test
```

The review renderer reads the generated XML and uses the macOS supplemental fonts. See [the report](STUDIO.md) for data sources, private image handling, previous style IDs, limitations and the physical test checklist.

## Permission to use

This repository is a public showcase. All rights are reserved. Contact [@Tho391](https://github.com/Tho391) for written permission before using, modifying, or distributing project materials. See [LICENSE](LICENSE). Third-party components retain their own license terms.
