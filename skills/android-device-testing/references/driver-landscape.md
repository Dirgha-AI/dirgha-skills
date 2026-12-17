# Driver landscape

Pick the lightest driver that can prove the claim. All of these ultimately talk
to the same device through adb; they differ in the layer they add on top. The
base loop in `SKILL.md` needs nothing beyond the Android SDK, so every tool
here is optional and replaceable.

| Tool | Licence | Use when | What it adds | Cost / lock-in |
|---|---|---|---|---|
| raw adb (with `uiautomator dump`, `screencap`, `logcat`) | Apache-2.0 (Android SDK platform-tools) | You need full control, a headless run, or a one-off verification | Every primitive: install, launch, dump, tap, swipe, keyevents, screenshots, logcat | You write the loop and the XML parsing; brittle against UI changes; no assertions beyond what you script |
| openatx/uiautomator2 | MIT | You drive the same app repeatedly from Python and want stable selectors | Python client plus an on-device server APK; selector API with waits, text setting through its own IME, screenshots | Extra Python dependency and a background server process on the device; version-pin the client and server together |
| mobile-dev-inc/Maestro | Apache-2.0 | You want declarative smoke flows (YAML) with built-in waits and retries | Flow DSL, auto-waiting, on-device runner, simple assertions, view hierarchy output | Its DSL hides driver detail; weaker for raw device state or unusual gestures; hosted cloud is optional, not required |
| appium/appium | Apache-2.0 | You need W3C WebDriver, a real-device farm, or cross-platform tests with existing clients | Standards-based protocol, per-platform drivers, huge client ecosystem | Heavy Node server plus driver stack; slower per action; large configuration surface |
| Genymobile/scrcpy | Apache-2.0 | A human needs to watch or take over the device while an agent drives it | Low-latency mirror and keyboard/mouse input over adb, no root | Needs a display and a person; not an assertion tool; adds nothing the dump can use |
| mobile-next/mobile-mcp | Apache-2.0 | An MCP-speaking agent should drive the device without writing adb commands | MCP tools over the accessibility tree: list elements, tap by ref, type, install, logs, screenshots | Another process and tool schema in the session; telemetry is on by default (`MOBILEMCP_DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` to opt out); its cloud device fleet is an optional upsell |
| Appium MCP | Apache-2.0 (Appium project; verify the wrapper) | Your stack is already Appium and the agent should reuse it through MCP | MCP wrapper over Appium sessions and drivers | Inherits Appium's weight; the MCP layer is another moving part to pin |
| Maestro MCP | Apache-2.0 (Maestro project; verify the wrapper) | Your flows are already Maestro YAML and you want an agent to run or inspect them | MCP access to Maestro flows and hierarchy | Inherits the Maestro DSL limits; less direct control of the device |
| DeviceFarmer/stf | Apache-2.0 | You operate a shared lab of many real devices for a team | Self-hosted device farm: booking, remote control, device inventory | Server stack plus real devices to maintain; operational overhead is far beyond one laptop or one emulator |

## Notes

- adb is the floor: every other row is a convenience layer over it. When a
  driver misbehaves, drop back to `adb exec-out uiautomator dump /dev/tty` and
  `adb exec-out screencap -p` to see what the device actually shows.
- Licences above are the upstream project licences as recorded when this file
  was written; re-check before vendoring code, not just before reading it.
- Skill collections surveyed for this skill (not vendored): mangerik/
  Android-Headless-Testing-Skill, skydoves/android-testing-skills (54 skills,
  ADB set), android/skills (official), ilivinskyi/mobile-tester, wimi321/
  mobile-webview-testing (MIT), lukas-hinterleitner/visual-app-skills
  (Apache-2.0). Licences are named only where verified; check upstream before
  reusing any text or code.
