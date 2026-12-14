# Quiet Faces

**18 digital watch faces, built with AI and tested on a Galaxy Watch5 Pro.**

Quiet Faces is a personal Wear OS experiment in designing, building, and testing a watch face through conversation. It brings together original artwork, Watch Face Format, a small navigation companion, and repeated checks on a real watch.

![Nine classic designs](faces.png)

![Nine personal designs](personal.png)

## What it does

- 18 digital styles with black backgrounds and static artwork
- Four complication slots, four time layouts, and seven color palettes
- Optional amber night palette and a larger motorcycle clock
- Dimmed time-only always-on display
- Quiet Routes, a separate watch app that stores three destinations and opens Google Maps

This is an experiment, not a battery benchmark. Battery life has not been measured. The optional remaining-hours display uses a fixed approximation based on one watch reading. GPS navigation and changing usage can make it inaccurate.

## Getting started

You need JDK 17, Android SDK 36, platform tools, and a Wear OS 4 or newer watch. These builds were tested on a Samsung Galaxy Watch5 Pro. Set `ANDROID_HOME` or configure the SDK in Android Studio.

```bash
./gradlew assembleDebug
```

Pair the watch using Wireless debugging, then connect with the IP and debug port shown on the watch.

```bash
adb pair WATCH_IP:PAIRING_PORT
adb connect WATCH_IP:DEBUG_PORT
adb devices -l
```

The pairing and debug ports differ. Install both packages with the watch selected in ADB.

```bash
./gradlew :app:installDebug :routes:installDebug
```

The APKs are built under `app/build/outputs/apk/debug/` and `routes/build/outputs/apk/debug/`. Long-press the current watch face, add Quiet Faces, and choose **Customize** to select a style, font, color, or complication.

Tap the clock to open Quiet Routes. Tap an empty destination to save an address. Tap a saved destination to open it in Maps, or long-press to edit it. Destinations are stored locally and sent to Google Maps when selected. Set up destinations while parked. Navigation and route confirmation depend on Maps.

## How it was made

This project was built collaboratively with Codex through iterative prompts, generated artwork, on-device screenshots, and debugging. Its 18 designs include visual nods to mobile development, tactical games, sci-fi, and comics. The face is a resource-only Watch Face Format v1 package. Quiet Routes is a separate Android app.

The watch editor previews and shared customization controls have been tested on a Galaxy Watch5 Pro. Phone-side Galaxy Wearable previews, real-world battery use, and every possible combination of styles and complication providers have not been fully verified.

## Project structure

- `app/` contains the watch face, artwork, and customization definitions
- `routes/` contains the optional destination picker
- `tools/faces.py` generates the face definitions, artwork, and previews
- `faces.png` and `personal.png` show the two design collections

To regenerate the artwork on macOS, install Pillow and run `python3 tools/faces.py`. The script uses the macOS Arial fonts. Build artifacts are generated locally and are excluded from the repository.

## Notes

Auto night mode uses local time from 18:00 to 06:00. Motorcycle mode is switched manually in Customize. The top of the face leaves room for Samsung's mode indicator.

## Permission to use

This repository is a public showcase. All rights are reserved. Contact [@Tho391](https://github.com/Tho391) for written permission before using, modifying, or distributing project materials. See [LICENSE](LICENSE). Third-party components retain their own license terms.
