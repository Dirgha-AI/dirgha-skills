# Capture by platform

One rule sits above every platform: the capture must be of the **real
product**. A clean recording of a mockup is worse than a rough recording of the
real thing, because it is more convincing and less true.

Every entry below has a command, the trap that ruins the capture, and what must
be true before publishing.

| Platform | Capture | Trap | Before publishing |
|---|---|---|---|
| macOS | `screencapture -v -C -x out.mov` (or QuickTime) | Needs Screen Recording permission; Retina captures at 2x - downscale once | The frames show the real app |
| Windows | `ffmpeg -f gdigrab -framerate 30 -i desktop out.mp4` (or the Savvy repo's `scripts/capture_demo.ps1`) | PowerShell `>` redirection corrupts binary output; crop after recording, not during | F11 full screen first - no taskbar, no notifications |
| Linux | `ffmpeg -f x11grab -framerate 30 -video_size 1920x1080 -i :0.0+0,0 out.mp4` (Wayland: `wf-recorder -f out.mp4`) | x11grab records black on Wayland; `-video_size` must be the real pixel size | The window is the product, not a mockup |
| Phone | `adb shell screenrecord /sdcard/demo.mp4` then `adb pull /sdcard/demo.mp4` (or scrcpy) | `adb exec-out screencap -p > f.png` is corrupted by PowerShell's text redirection | A real device (or a labelled device cloud), real app build, no debug banner |
| Browser | `chrome --app=http://localhost:3000 --window-size=1440,900`, then record that window | Without `--app` you capture tabs and address bar; headless animations are non-deterministic | The URL is the real app; no devtools open |

## macOS

Only available on a Mac - there is no macOS capture on Windows or Linux.

```bash
screencapture -v -C -x demo.mov                 # video, cursor, no sound
screencapture -v -C -x -R 0,0,1440,900 demo.mov # one region
```

QuickTime Player > File > New Screen Recording does the same with a UI, but the
CLI is scriptable and repeatable.

**Trap:** macOS requires Screen Recording permission before any capture works
(System Settings > Privacy & Security). Retina screens capture at 2x the
logical resolution - scale once in the edit; repeated downscales soften text.
`screencapture` takes the whole screen unless `-R` is given, so hide the Dock
and switch on Do Not Disturb.

**Before publishing:** the frames are of the real application, not a keynote
mockup or a design file.

## Windows

```powershell
ffmpeg -f gdigrab -framerate 30 -i desktop -c:v libx264 -pix_fmt yuv420p demo.mp4
ffmpeg -f gdigrab -framerate 30 -offset_x 0 -offset_y 0 -video_size 1920x1080 -i desktop demo.mp4
```

Or use the authoring workspace's own tools: `scripts/capture_demo.ps1` and
`marketing/demo/record.ps1` from the Savvy repo wrap this pipeline with the
project's staging and naming.

**Trap:** PowerShell's `>` redirection writes text, so `... > out.png` corrupts
binary output. Pass the output path to the tool (`-y out.png`) or write bytes
with `[IO.File]::WriteAllBytes('out.png', $bytes)`. Crop after recording, not
during: `-video_size` must match the actual desktop region or gdigrab captures
garbage. Press F11 for full screen first, hide the taskbar, close notifications.

**Before publishing:** the recording is of the real product, at the build being
described.

## Linux

```bash
ffmpeg -f x11grab -framerate 30 -video_size 1920x1080 -i :0.0+0,0 -c:v libx264 -pix_fmt yuv420p demo.mp4
wf-recorder -f demo.mp4                    # Wayland
wf-recorder -g "0,0 1920x1080" -f demo.mp4 # Wayland, one region
```

**Trap:** x11grab on a Wayland session records black or fails - check
`echo $XDG_SESSION_TYPE` first and use wf-recorder on Wayland. `-video_size`
must be the real pixel size; HiDPI scaling lies about it (check `xrandr`). Crop
after recording, never during.

**Before publishing:** the window shown is the product, not a mockup, and the
app is the real build.

## Phone

```bash
adb shell screenrecord /sdcard/demo.mp4
adb pull /sdcard/demo.mp4
```

Or mirror with scrcpy and record the mirrored window with the desktop tools.

Exact frame sequences, when a video is not enough:

```bash
adb exec-out screencap -p > frame.png   # works in cmd/bash
```

In PowerShell that redirect corrupts the PNG because the byte stream is decoded
as text. Route it through cmd instead:

```powershell
cmd /c "adb exec-out screencap -p > frame.png"
```

**No phone available?** Samsung Remote Test Lab lends free real devices over the
web; commercial device clouds also exist. Prefer a real device or the free lab;
if a cloud device is used, say so in the video metadata.

**Trap:** `screenrecord` is capped at about three minutes on many devices and
records at device resolution and rotation; `exec-out` binary through PowerShell
corrupts PNGs; scrcpy captures a scaled mirror, so its window size is your
capture resolution.

**Before publishing:** it is a real device (or a labelled cloud device), the
app is the real build, and no debug banner or test account data is visible.

## Browser

```bash
chrome --app=http://localhost:3000 --window-size=1440,900
```

`--app` opens a window with no tabs and no address bar - just the page - which
you then record with the platform tool above.

For deterministic UI, capture frames headlessly instead of recording:

```bash
chrome --headless=new --screenshot=out.png --window-size=1440,900 http://localhost:3000
```

A driver such as Playwright gives a frame sequence with fixed waits when the UI
animates.

**Trap:** without `--app` you capture browser chrome the viewer does not need;
headless rendering can differ from headed (fonts, animations, device pixel
ratio) - wait for network idle and fonts, or use a fixed clock. Capture at the
final viewport; do not resize afterwards.

**Before publishing:** the URL is the real application, the frames are its real
rendering, and no devtools panel or stale test data is on screen.
