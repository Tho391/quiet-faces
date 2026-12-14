# Phone-to-watch development builds

The phone and watch companions share application ID and signing identity for the Wear OS Data Layer. The watch companion stores three validated face packages per style (Original, Gold · Bold, Ice · Compact) in its assets. It accepts a style and appearance name through MessageClient, installs or replaces the marketplace slot, and returns the result. On Wear OS 6 only one Push slot is available. If the pushed face is active, updating that slot changes the face. Otherwise select it in the watch picker or open the watch companion and tap Activate face. The system limits programmatic activation and can require manual selection.

Install the companion on the watch once using ADB or distribution through Google Play. Install the phone app separately. Both APKs must use the same app signing certificate. Push face packages use the marketplace package prefix and are separately validated.

The asset generator requires Python 3, Pillow and the macOS supplemental fonts used by the review renderer. To generate local debug assets, obtain the current official Watch Face Push validator CLI and set these environment variables before running `tools/push/build-catalog.sh`.

- ANDROID_HOME points to the Android SDK.
- WFF_PUSH_VALIDATOR points to the validator CLI jar.
- QUIET_PUSH_KEYSTORE_PASSWORD and QUIET_PUSH_KEY_PASSWORD supply the watch-face signing credentials.
- QUIET_PUSH_KEYSTORE and QUIET_PUSH_KEY_ALIAS select a signing identity. By default the local Android debug key and alias are used.

The generated APKs and validation tokens are ignored by Git. They are debug-only when built using the debug key. Use a dedicated stable signing key for a distributable release. Never commit credentials or private keys. Changing the package or its resources requires rebuilding and revalidating the corresponding package. The generated content is part of the watch companion APK, so rebuild it after regenerating the catalog.

Build the companion apps using `./gradlew :bridge:assembleDebug :phone:assembleDebug`. The phone sends a request only when exactly one watch is connected. It reports a timeout if no response arrives within 45 seconds. Keep the phone app open while waiting for the result.
