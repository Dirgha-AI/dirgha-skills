---
name: android-device-testing
description: Use when an agent session must verify an Android app or drive an Android device or emulator - booting headless, driving the UI with adb and uiautomator, capturing screenshot evidence, and gating on crashes in logcat.
---

# Android device testing

Prove an Android change on a device or emulator from an agent session, with no
display attached. Everything here uses the stock Android SDK (`adb`,
`emulator`, `uiautomator`) plus a shell. No hosted service is required and no
vendor SDK is assumed; optional drivers are compared in
`references/driver-landscape.md`.

## When to use

- A change must be proven on-device: the question is "does this flow work",
  not "does it compile".
- Driving an app or device blind from a terminal, SSH box, CI runner, or agent
  session.
- Capturing evidence (numbered screenshots, logcat) for a report.
- Reproducing a bug on an emulator or on a USB-attached device.

## When not to use

- iOS, desktop, or browser-only targets.
- Pure unit tests or Robolectric-style tests that need no device: use the
  Gradle test task instead.
- Performance profiling, battery analysis, or long soak tests: different tools.
- When no SDK, device, or buildable APK exists and the task is code-only: say
  so and stop. Never narrate a device run you did not perform.

## Verification discipline

A feature is **verified** only when all three hold:

1. the flow was driven on the device,
2. a numbered screenshot proves each key screen,
3. logcat shows no fatal exception or ANR for the app package.

"It compiled" is not verified. "The XML looked right" is not verified. A step
that was not screenshotted and logcat-checked is reported as **ran**, never as
**passed**.

The reviewer does not edit code mid-run. If the app is broken, record the
finding with its screenshot and logcat tail, then stop.

## 1. Environment check

```bash
adb version
adb devices -l
emulator -list-avds
avdmanager list avd
sdkmanager --list_installed
emulator -accel-check
```

- `adb devices -l` must show the target as `device`. `unauthorized` means the
  RSA dialog on the phone has not been accepted; `offline` usually means a
  stale server (`adb kill-server`, `adb start-server`).
- On Windows the SDK is usually under `%LOCALAPPDATA%\Android\Sdk`; on Linux
  under `~/Android/Sdk`. Add `platform-tools` and `emulator` to `PATH` for the
  session.
- A physical device over USB needs developer options and USB debugging.
  Android 11+ also supports wireless: `adb pair <host>:<port>` once, then
  `adb connect <host>:<port>`.
- No AVD? Create one (below) or `adb connect` a real device. Do not continue
  without a device.

## 2. Boot an emulator headless

Create an AVD once:

```bash
sdkmanager "system-images;android-34;google_apis;x86_64"
avdmanager create avd -n test_avd -k "system-images;android-34;google_apis;x86_64"
```

Boot with a software GPU and a cold, deterministic state:

```bash
emulator -avd test_avd -no-window -no-audio -gpu swiftshader_indirect -no-snapshot -no-boot-anim
```

- `-no-window` is required with no display; `-gpu swiftshader_indirect` is the
  software renderer that works without one.
- `-no-snapshot` forces a clean cold boot; add `-no-snapshot-save` in CI so
  nothing persists between runs.
- Run several emulators with distinct `-port 5556` values and target them with
  `adb -s emulator-5556`.

**Wait on the boot property, never on a sleep:**

```bash
adb wait-for-device
until [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = "1" ]; do sleep 2; done
```

Then clear the lock screen and keep the screen awake:

```bash
adb shell input keyevent 82
adb shell wm dismiss-keyguard
adb shell svc power stayon true
```

Turn animations off for reproducible taps:

```bash
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
```

### No hardware acceleration

`emulator -accel-check` reports whether a hypervisor is usable. On Windows,
check Hyper-V / WHPX, not just the BIOS setting - this workspace's laptop has no
usable hardware virtualization (measured 18 Dec 2026). Without acceleration the
emulator still boots, but much slower; expect to wait minutes and keep the
boot-property loop instead of a fixed timeout.

Where software emulation is the only option, these settings are what worked in
this workspace's Linux sandbox (measured 18 Dec 2026):

```bash
export ANDROID_I_WANT_MY_TCG=yes
export LD_LIBRARY_PATH="$ANDROID_SDK/emulator/lib64/qt/lib:$LD_LIBRARY_PATH"
emulator -avd test_avd -no-window -gpu swiftshader_indirect -accel off
```

On a Windows host the equivalent is `-accel off`. Do not boot an emulator and a
heavy Gradle build at the same time on a low-RAM laptop; run them sequentially.

## 3. Install and launch

```bash
adb install -r app-debug.apk
adb shell am start -n <package>/.MainActivity
```

- If the activity is unknown: `adb shell cmd package resolve-activity --brief <package>`.
- Fallback launcher: `adb shell monkey -p <package> -c android.intent.category.LAUNCHER 1`.
- Simulate a fresh install without reinstalling: `adb shell pm clear <package>`.

APK locations differ per framework:

| Framework | Build | APK |
|---|---|---|
| Kotlin / Compose | `./gradlew assembleDebug` | `app/build/outputs/apk/**/*.apk` |
| Flutter | `flutter build apk --debug` | `build/app/outputs/flutter-apk/app-debug.apk` |
| React Native | `cd android && ./gradlew assembleDebug` | `android/app/build/outputs/apk/debug/*.apk` |

Locations are the conventional debug-build outputs; confirm against the build log.

## 4. Drive loop: dump, find, tap, screenshot

The loop is **dump -> find -> act -> screenshot -> repeat**.

```bash
adb exec-out uiautomator dump /dev/tty
```

This prints the current screen as XML. Drop anything before the first `<` (the
tool appends a "UI hierarchy dumped" line). For each node, read `text`,
`content-desc`, and `resource-id`; the tappable point is the center of
`bounds="[x1,y1][x2,y2]"`, i.e. `((x1+x2)/2, (y1+y2)/2)`.

```bash
adb shell input tap X Y
adb shell input text 'Hello%sWorld'
adb shell input swipe x1 y1 x2 y2 300
adb exec-out screencap -p > evidence/run-01/01-launch.png
```

- `input text` does not take literal spaces: use `%s`. Escape shell
  metacharacters. Non-Latin text is often dropped; use a driver with its own
  IME (uiautomator2, Maestro) when you need unicode.
- On Windows PowerShell, binary redirection can corrupt the PNG. If the file
  will not open, use `cmd /c "adb exec-out screencap -p > shot.png"` or
  `adb shell screencap -p /sdcard/shot.png` followed by `adb pull /sdcard/shot.png`.
- After any tap that should change the screen, dump again. Refs and coordinates
  are stale after the screen changes.

Key events worth memorising:

| Code | Key |
|---|---|
| 3 | HOME |
| 4 | BACK |
| 26 | POWER |
| 61 | TAB |
| 66 | ENTER |
| 67 | DEL |
| 82 | MENU (also dismisses the keyguard) |
| 111 | ESCAPE |
| 187 | APP_SWITCH (recents) |

Codes are Android `KeyEvent` constants; `adb shell input keyevent` accepts the
number or the constant name.

## 5. Framework quirks

- **Jetpack Compose**: only nodes with semantics appear in the dump. Buttons
  with text are usually findable by `text`; icon-only buttons need a
  `contentDescription` in the app code. A `testTag` does not become a
  `resource-id` unless the app enables `testTagsAsResourceId`. If a node is
  invisible, tap coordinates read from the screenshot instead.
- **Flutter**: the app paints on its own canvas, so the dump sees little
  unless semantics are enabled (`SemanticsBinding.instance.ensureSemantics()`,
  or accessibility turned on). Fall back to coordinate taps from screenshots,
  or wire Flutter `integration_test` and run
  `./gradlew app:connectedDebugAndroidTest`.
- **React Native**: native views, so the dump works. `testID` surfaces as
  `resource-id` on Android; `accessibilityLabel` surfaces as `content-desc`.
- **WebView**: the dump sees the WebView as one node. Drive it by coordinates,
  or attach DevTools over `adb forward` when DOM-level inspection is needed.
- **Text fields**: tap the field first, type, then dump again to confirm the
  value actually landed. Apps with input filters can silently drop text.

## 6. Evidence and reporting

Keep one directory per run, with numbered screenshots:

```
evidence/2026-12-18-run-01/
  01-launch.png
  02-login-filled.png
  03-home.png
```

Clear logcat before the run, gate at the end and after any misbehaving step:

```bash
adb logcat -c
adb logcat -d | grep -E "FATAL EXCEPTION|ANR in|Force finishing" | grep -i <package>
adb logcat -d -b crash
```

Empty output from the first gate means pass (note that `grep` exits 1 on no
match; do not let a script treat that as a test failure). When the XML and the
screenshot disagree, the screenshot is the ground truth: read it.

End the report with: steps executed with a tick or cross per step, the
screenshot path for each, the logcat verdict, and any behaviour that differed
from expectation. Anything not screenshotted and logcat-checked is reported as
ran.

## 7. Cleanup

```bash
adb emu kill
```

- Real device: `adb uninstall <package>` if the build should not linger.
- Keep the evidence directory; it is the report's proof.
- If an emulator hangs, `adb -s emulator-5554 emu kill`, then close the process.

## Sources

Ideas unified from: mangerik/Android-Headless-Testing-Skill (headless boot and
the blind drive loop), skydoves/android-testing-skills (ADB skill set),
android/skills (official platform conventions), ilivinskyi/mobile-tester,
wimi321/mobile-webview-testing (MIT), lukas-hinterleitner/visual-app-skills
(Apache-2.0), openatx/uiautomator2 (MIT), Genymobile/scrcpy (Apache-2.0),
mobile-dev-inc/Maestro (Apache-2.0), appium/appium (Apache-2.0),
mobile-next/mobile-mcp (Apache-2.0), DeviceFarmer/stf (Apache-2.0). The
no-acceleration environment details are measured in this workspace
(18 Dec 2026). All text is rewritten for this skill; no upstream text is
copied.
