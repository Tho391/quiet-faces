# Studio 3.0 review build

[Overview](review/Overview.png) · [Ten rows](review/Studio.png) · [Monochrome](review/Monochrome.png) · [Day cycle](review/Lighting.png) · [Motion frames](review/Motion.png) · [Layer comparison](review/Layers.png)

## Architecture and migration

The previous 21 designs shared a 450 × 450 WFF v1 scene, mostly horizontal clocks, four provider slots, font and palette settings, and a transparent Routes target. The original generator mutated its previous output. The new generator starts with a separate template, builds each layout once per applicable font and night treatment, and keeps one top-level selector per style and font. It retains the resource-only package dev.quietfaces.watch, compile and target SDK 36, min SDK 33 and WFF v1 for Wear OS 4+. Version code 5. Quiet Routes and its local destinations are unchanged.

There are **30 style options in one face**, grouped by order and by these review rows. The system editor owns favorites and settings. Add another instance for a separate configuration where supported. Switching within one favorite shares settings, including providers. No custom database, nested collection picker, phone sync service, independent per-style persistence, preset transfer or programmatic reset. Re-select defaults or add a fresh favorite. The package keeps the style, typeface, ink, ride, night and slot IDs. Mint remains the fresh-install default. The old estimate setting is retired. Existing IDs map to the new options below. An old favorite can therefore look different after update. Persistence and handling of unknown IDs are up to the host.

## Face and customization matrix

Open a name for its nine-image sheet. Each sheet includes three variants, all three ambient settings, Eco and 5% battery. The numbers in the first column are display order. The second column identifies existing selections. All rows support the shared options below subject to the stated exceptions. Provider recommendations require manual selection.

### 01 · Everyday

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [01 Noir](review/Noir.png) | 4 · Noir | serif | Hairline dial · date and power | Fixed · still |
| [02 Stack](review/Stack.png) | 15 · Sprint | bold | Oversized vertical readout | Fixed · still |
| [03 Agenda](review/Agenda.png) | 60 · new | bold | Calendar card · choose next event in top slot | Fixed · still |

### 02 · Energy & Endurance

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [04 Endurance](review/Endurance.png) | 61 · new | normal | Radial charge and large percent | Fixed · still |
| [05 Stealth](review/Stealth.png) | 62 · new | light | Bare time · Detailed restores slots | Fixed · still |
| [06 Reserve](review/Reserve.png) | 21 · Carbon | bold | Segmented charge gauge and charging state | Fixed · still |

### 03 · Health & Activity

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [07 Mint](review/Mint.png) | 3 · Mint | bold | Steps and step goal arc | Fixed · still |
| [08 Pulse](review/Pulse.png) | 63 · new | light | Heart rate source when positive | Fixed · still |
| [09 Momentum](review/Momentum.png) | 64 · new | bold | Steps and power bars · choose activity minutes at left | Fixed · still |

### 04 · Outdoor & Lifestyle

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [10 Apex](review/Apex.png) | 16 · Apex | bold | Contour range · choose outdoor data at right | Fixed · still |
| [11 Atmos](review/Atmos.png) | 65 · new | normal | Sky illustration · choose weather at left and right | Day cycle · still |
| [12 Meridian](review/Meridian.png) | 32 · Horizon | light | Globe · second clock with five city choices | Fixed · still |

### 05 · Technology & Utility

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [13 Beacon](review/Beacon.png) | 18 · Beacon | bold | Telemetry brackets and charge | Fixed · still |
| [14 Terminal](review/Terminal.png) | 30 · Branch | mono | Console prompt and power readout | Fixed · still |
| [15 Matrix](review/Matrix.png) | 31 · Hex | bold | Four provider cells | Fixed · still |

### 06 · Art & Personality

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [16 Canvas](review/Canvas.png) | 33 · Fold | normal | Curve gallery or local image | Fixed · still |
| [17 Heritage](review/Heritage.png) | 37 · Vault | hands | Two lance hands and engraved dial | Fixed · still |
| [18 Retro](review/Retro.png) | 7 · Signal | lcd | Seven segment LCD | Fixed · still |

### 07 · Emotion

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [19 Solace](review/Solace.png) | 38 · Ink | serif | Water rings and enso | Day cycle · Breathe |
| [20 Eclipse](review/Eclipse.png) | 50 · Iron Veil | light | Rim light and dark disc | Day cycle · Emergence |
| [21 Reverie](review/Reverie.png) | 52 · Rift | serif | Layered valley and floating island | Day cycle · Awakening |

### 08 · Avant-garde

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [22 Monolith](review/Monolith.png) | 36 · Spire | bold | Offset architectural blocks | Fixed · still |
| [23 Kinetic](review/Kinetic.png) | 66 · new | bold | Rotating hour index and dominant minutes | Fixed · Mechanical Shift |
| [24 Fragment](review/Fragment.png) | 35 · Divide | bold | Diagonal split | Fixed · Assemble |

### 09 · Life & Time

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [25 Chronicle](review/Chronicle.png) | 67 · new | serif | Memory frame · select milestone provider above | Fixed · still |
| [26 Focus](review/Focus.png) | 68 · new | normal | Single interval dial · choose timer above | Fixed · still |
| [27 Rhythm](review/Rhythm.png) | 0 · Tide | normal | 24-hour track and moving day marker | Day cycle · still |

### 10 · Prestige

| Style | ID · prior | Original type | Function and settings | Lighting / motion |
|---|---|---|---|---|
| [28 Titan](review/Titan.png) | 34 · Trinary | bold | Machined bezel with inset bolts | Fixed · still |
| [29 Prism](review/Prism.png) | 51 · Assemble | light | Faceted optical sculpture | Day cycle · Refraction |
| [30 Astral](review/Astral.png) | 1 · Ember | serif | Orbit chart and platform moon phase | Fixed · still |

## Implemented controls

| Setting | Behavior and limits |
|---|---|
| Time font and color | Original, Bold, Light or Compact. Seven palettes including style-specific channel assignments. Retro uses original bitmap segments on Original. Heritage uses fixed hands with palette tint. Device hour format for local digital time. Optional amber clock tint from 18 to 06. |
| Power | Balanced renders art at 192/255. Expressive uses full art brightness. Eco omits most art, dims essential scales, hides side providers and disables motion. Optional Eco override at or below 15% is on by default. Stealth already omits art. No system power changes. |
| Information | Essential hides sides. Balanced permits sides and avoids duplicate power readouts. Detailed restores all slots including Stealth. Top and bottom default to day/date and watch battery. Left and right default empty. Slots accept short text, monochrome images, small images or empty. Hidden content still has a declared slot. Verify touch behavior on Samsung. |
| Always on | Time only by default. Essential retains visible top and bottom providers. Signature adds a dim name or Heritage cardinal markers. Stealth stays minimal. Clock geometry is shared with active mode and dimmed. Art, secondary instruments, motion and side slots disappear. Host manages brightness and burn-in protection. |
| Lighting | Six local-hour bands starting at 00, 05, 09, 12, 16 and 19, or fixed. Shared tints multiply distinct art. Discrete changes, no interpolation, weather sensing or real solar model. |
| Motion | Still by default. Six optional transparent 160 × 90 one-shot overlays, 770 ms or 1100 ms. The WFF controller uses ON_VISIBLE with repeat disabled. The clock stays on top. The storyboard samples the packaged frames. These are light accents, without full scene parallax. Actual wake timing and cancellation require a watch. |
| Meridian | London, New York, Tokyo, Ho Chi Minh City or Sydney via named time zones. The secondary display uses 24 hours. No separate date offset badge. |
| Canvas | Flow plus five existing artwork options. Chronicle and Canvas support optional offline image preparation. |
| Motorcycle | Large simplified digital override. The center has no tap action. Configure and use shortcuts while parked. |

## Data and platform boundaries

- Battery uses the system percentage and Reserve charging flag. The old percentage-to-hours multiplier is gone. No lifetime or discharge trend is inferred. Reserve fills each complete 5% block.
- Mint and Momentum use WFF steps and goal percentage. Momentum's second bar is battery, not a second fitness goal. Pulse accepts positive platform readings and shows a dash otherwise. No sensor sampling code or simulated ECG. With disconnected hardware a reading can be missing or old. Freshness, permissions and a genuine zero versus unavailable steps cannot be resolved from these values alone. See [Android WFF data sources](https://developer.android.com/reference/wear-os/wff/common/attributes/source-type).
- Astral uses the system phase string. Its orbit lines and stars are decorative. Rhythm tracks minutes through the local day. Kinetic advances its marked index once per hour.
- WFF v1 slot policies are shared across this scene. Choose a compatible calendar, timer, weather, activity, milestone or other provider in Customize. Agenda defaults to a month/year card. Atmos displays an illustration, without automatic weather. Focus has no timer process. Chronicle has no built-in countdown. Short text and image support do not provide full event titles, guaranteed high/low temperatures, permission prompts or staleness detection. Missing slots leave the clock usable. No health, calendar or weather history is stored.
- The resource-only face cannot run a photo picker, import runtime files, provide custom gestures, operate background timers or run a companion editor. Several requested refinements remain unimplemented, including per-face alignment, ring thickness, material controls, individual hand styles, custom color entry, selectable animation intensity, a full photography and 3D library, alternate miniature scenes and dedicated phone previews. No custom runtime renderer was added.

## Assets, privacy and files

- Updated app/build.gradle, generated app/src/main/res/raw/watchface.xml, values/strings.xml and drawable-nodpi assets. The 100 drawable files include 30 style icons, a watch preview, 29 studio layers, 11 original seven-segment glyphs, two hands, one rotating index, six GIFs, inherited gallery art and editor assets. Static geometry is precomputed. No network, continuous effects or new permissions. The project license covers original artwork. No external stock photographs, film frames, font binaries or third-party models were added. Desktop previews use installed macOS Arial, Georgia and Courier New families. Device fonts may differ. Existing third-party licenses remain applicable.
- tools/base.xml preserves shared controls and slot templates. tools/catalog.py defines stable IDs and geometry. tools/art.py draws assets and uses the archived Apex and Beacon sources from tools/legacy. tools/faces.py generates XML. tools/review.py interprets the implemented XML subset. tools/check_studio.py performs simulation checks. README.md, STUDIO.md and review/ document this build. Older root images show previous releases.
- Private builds only. Place a JPEG at private/canvas.jpg or private/chronicle.jpg and run `python3 tools/faces.py --personal`. Cropping, orientation and darkening occur locally. The source directory is ignored in .gitignore. **The processed images become part of the APK, tracked resources, icons and review sheets. Keep these outputs private.** Regenerate without the flag and rebuild before sharing. There is no automatic upload. No personal images were included in this review.
- The [layer sheet](review/Layers.png) separates bare layouts, rasterized drawings and combined output. It is not a comparison with a photographic asset library. The [lighting sheet](review/Lighting.png) includes midnight, awakening, morning, daylight, golden hour, evening and late night. The [monochrome sheet](review/Monochrome.png) uses white time and grayscale art. Some centered layouts remain similar with art disabled.

## Verification

- Offline Gradle assembleDebug, lint and test succeeded for both modules. No JVM unit test sources. App lint reported zero errors and 193 warnings, including 184 unused-resource warnings from string-based WFF references, six GIF warnings, duplicate icon, missing application icon and backup settings. Routes has three warnings and zero errors. The original review APK measured 3,660,451 bytes. Its packaged XML matched the generated source byte for byte.
- The local WFF v1 XML Schema 1.1 check reported no errors. This validates structure only. Desktop checks passed for all 30 layouts at 00:00, 01:11, 08:08, 10:08, 11:11, 12:59, 20:08 and 23:59 with sample side text. Checks include text bounds and intersections, battery 100/71/20/5/0, charging fixtures, missing pulse, four font options, ride override, three ambient modes, bounded motion and suppression in Eco and ambient. The renderer approximates typography, time, providers and compositing. Its images are neither screenshots nor proof of device behavior.
- **Deferred by request** — no installation or physical validation of version 3.0. No measured CPU, frame time, decoded memory, burn-in, refresh frequency or battery life. Smaller illuminated areas and no loops are design choices, not savings measurements.

### Physical test checklist

1. With the intended watch connected, run the installation steps in README.md. Check migration on an existing favorite, then add a fresh instance. Confirm the Samsung mode indicator has clearance.
2. Cycle 01–30 in Customize. Compare the picker, active display and all three AOD modes against the sheets. Check hand alignment, Quartz digits, Serif and Mono fallback, split-hour leading zeros and actual font clipping. Repeat in Galaxy Wearable when connected.
3. Try 12/24 hours, AM/PM expectations, long month names, Vietnamese and English, different dates, daylight saving transitions and different system zones. Verify Meridian against a world clock. Check empty and denied providers, offline weather, calendar privacy, long labels, missing health readings and side-slot taps.
4. Check favorite isolation after switching, reboot, reset, palette, night mode, photo-free gallery, motorcycle mode and inactive clock taps. Confirm absent providers never substitute test values.
5. Trigger each animation, turn the screen off halfway through and wake again. Test Still, Eco, AOD, low battery and charging. Inspect host logs for resource or memory errors. Compare rendering and battery drain across equal usage windows before making efficiency claims.
