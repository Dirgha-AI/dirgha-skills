---
name: product-demo-video
description: Use when recording, scripting or reviewing a product demo video - launch film, changelog clip, pull-request walkthrough, README gif or vertical social cut - so the video shows the real product honestly and stays readable muted.
---

# Product demo video

A demo video is evidence with a soundtrack, not an advertisement. It exists so
a stranger can watch the product do one real thing and believe it. Every rule
below serves that: the honesty rule decides what may be shown, the one-job rule
decides how much, and the readability rules decide whether anyone can see it.

Use this skill when:

- planning or recording a demo for a launch page, README, changelog, PR or
  social post;
- reviewing a demo someone else made before it ships;
- cutting a long recording down into a short clip;
- deciding whether a demo needs a voiceover, a gif, or a vertical cut.

## 1. The honesty rule

Show only output the real product produced, running the build named in the
video.

- **Real output only.** No composited results, no hand-typed "output" the
  product never printed, no edited state that never existed. If a frame shows
  a number, the product produced that number on camera.
- **Mock interfaces are labelled.** A mocked shell around a real engine is
  allowed, but the frame that shows it carries the label
  `interface mock - engine real`, legible, for as long as the mock is visible.
  A mock engine behind a real shell is not a demo; it is a concept video, and
  it says so.
- **Never imply latency that is not there.** If an action takes 20 seconds,
  either show the wait or compress it with an elapsed card that states the real
  time (`47 s elapsed - 9x`). Making it look instant without saying so is a
  lie about performance.
- **Never imply a shipped feature.** A prototype is `prototype`, a branch is
  `branch: feat/x`, a local build is `local build`. If it is not released, the
  video says what it is. No unreleased feature is shown as working.
- **The pause test.** Pause on any frame: could a viewer believe something
  false? If yes, fix the frame, not the caption.

## 2. The one-job rule

One video, one real task, start to finish, on one surface.

- The task has a beginning state, an action, and a result the viewer can
  recognise. "Set up a project and deploy it" is two jobs; pick one.
- **Proof in the first 10 seconds.** Open on the result or the most convincing
  real action - the test going green, the chart moving, the file appearing.
  Earn attention with evidence, not with a promise.
- **No logo intro.** No sting, no five-second animated wordmark, no "hi, I'm
  the founder". A title naming the product may sit over a working screen for at
  most two seconds. If the first 10 seconds are a brand, the viewer has already
  scrolled.
- If you cannot choose between two jobs, make two videos. A tour of five
  features is five failed videos.

## 3. The beat table

Plan every video as a table before recording. One row per beat; if a row has no
job, cut it.

| # | Time | On screen | Caption | Voice |
|---|------|-----------|---------|-------|
| 1 | 0:00-0:00 | ... | ... | ... |

Rules for the table:

- Times are cumulative and must add up to the target length.
- "On screen" names the exact surface and state (`terminal: cold query`,
  `browser: /dashboard after upload`), not a vibe.
- Captions are one short line, at most two lines on screen, and carry the
  meaning alone - most viewers are muted.
- Voice is optional; when present it says what the caption cannot, never
  repeats it word for word.

A filled example for a 35-second clip:

| # | Time | On screen | Caption | Voice |
|---|------|-----------|---------|-------|
| 1 | 0:00-0:05 | The failing test output, already on screen | `the bug: 3 tests fail` | none |
| 2 | 0:05-0:15 | The one-line fix being applied | `one change` | "One line." |
| 3 | 0:15-0:27 | Test run, wait compressed under a `12 s - 4x` card | `3 pass` | none |
| 4 | 0:27-0:35 | End card: `npm i -g demo-cli` plus the URL | `try it` | none |

## 4. The pipeline

Six stages, each with an artifact, so a later stage never has to guess.

1. **Storyboard JSON** - the beat table as data. It is the source of truth;
   the edit is checked against it.

   ```json
   {
     "title": "cache hit speedup",
     "job": "run the same query twice and show the second one served from cache",
     "shape": "fix-before-after",
     "format": { "width": 1920, "height": 1080, "fps": 30 },
     "beats": [
       { "id": "b1", "seconds": 6, "source": "terminal", "caption": "cold: 2.4 s" },
       { "id": "b2", "seconds": 5, "source": "terminal", "caption": "warm: 40 ms" }
     ],
     "waits": [
       { "beat": "b1", "realSeconds": 24, "shownSeconds": 6, "card": "24 s elapsed - 4x" }
     ],
     "endCard": { "seconds": 4, "command": "npm i -g demo-cli", "url": "example.dev" }
   }
   ```

2. **Stage the screen** - set the state deterministically: seeded data, a real
   account, no notifications, no personal files, terminal at final font size,
   browser at final viewport. If a beat needs the fifth minute of a process,
   get there before recording.
3. **Record** - one take per beat, native resolution, 30 fps minimum. A bad
   beat is re-shot alone; never re-record the whole video to fix one.
4. **Cut waits with an honest elapsed card** - trim dead time between
   keystrokes and renders, and wherever time was compressed, show the real
   elapsed time and the speed factor on a card. Never cut a wait and silently
   make it look instant.
5. **Captions** - burned in for social, sidecar (`.srt`) plus burned in for
   docs. Short lines, one idea each, synced to the beat table.
6. **Export the set** - the canonical mp4, a gif for README and chat, and a
   vertical cut for social:

   ```bash
   ffmpeg -i cut.mp4 -c:v libx264 -pix_fmt yuv420p -movflags +faststart demo.mp4
   ffmpeg -i demo.mp4 -vf "fps=12,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" demo.gif
   ffmpeg -i demo.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" demo-vertical.mp4
   ```

   The vertical cut is re-framed: zoom to the region that matters and re-set
   the captions large enough for a phone. A letterboxed 16:9 inside 9:16 is not
   a vertical cut.

## 5. Readability rules

The viewer is on a phone, muted, half-distracted. Design for that one viewer.

- **Big fonts.** Terminal and editor text at least 18-20 px tall in the final
  render; raise the terminal font before recording rather than zooming later.
- **Zoom the line that matters.** Scale up the region that carries the proof
  and keep the rest as context; one zoom per beat, eased, not jarring.
- **Captions always.** Every beat has one, and the video still makes sense
  muted.
- **No shrinking a terminal into a device frame for looks.** A CLI is shown
  full-bleed as a CLI. A terminal inside a phone mockup to look "product-y"
  makes the text unreadable and the product look fake. Show the real surface at
  a real size.
- One cursor, clean desktop, no notification popups, no personal paths.
- Contrast first: no grey on grey, no dark red on black unless the error is the
  point.

## 6. What to cut

Cut these without negotiating:

- **Adjectives** - "blazing fast", "powerful", "seamless". The screen shows it
  or the video does not claim it.
- **Stock footage** - b-roll, drone shots, handshakes, typing on a laptop in a
  cafe. It is not your product.
- **Feature tours** - five features in sixty seconds means nothing lands.
  Keep the one job.
- **Logo stings, intros, outros, "like and subscribe"** - the video ends when
  the proof ends.
- **Music that carries the video** - it dates the clip and hides bad pacing.
  A quiet bed under voice, at most.
- **Anything staged as real** - a cursor gliding over an empty UI, fake output,
  a speed ramp with no elapsed card.

## 7. The end card

The last card is the next action, not a mood.

- Put the **install command** (or the exact next action) on screen for at least
  four seconds, in a monospace font that can be paused and read:
  `npm i -g demo-cli`, `pip install demo`, `git clone <repo>`.
- One URL, short enough to type.
- **Not a waitlist, not "coming soon", not a QR code alone.** If there is no
  install yet, say what exists: `prototype - repo: <url>`.
- Keep the same end card across a series so the set looks like a set.

## 8. Pre-publish review

Run this before anything goes public:

- [ ] Every on-screen claim is true of the build shown, at the commit shown.
- [ ] Every mock carries `interface mock - engine real` on the same frames.
- [ ] Every compressed wait has an elapsed card with the real time.
- [ ] No unreleased feature is shown as shipped; the version or state is named.
- [ ] Captions match the audio, are legible muted, and have no typos.
- [ ] No logo, notification, personal path, secret or unrelated tab is visible.
- [ ] The first 10 seconds contain proof without sound.
- [ ] The install command and link are correct and resolve at publish time.
- [ ] The mp4 plays cleanly end to end in a fresh player; the gif is under the
      size budget (about 10 MB for chat); the vertical cut is cropped and
      re-captioned, not letterboxed.
- [ ] Someone who did not make the video watched it and named the moment they
      stopped believing it.

## References

- `references/story-shapes.md` - named shapes with beat counts and lengths.
- `references/capture-by-platform.md` - clean capture per platform, with traps.

Sources: synthesized from the motiontheagency demo study, the imaginive dev-tool video guide, the studio1hq script template, devreel, thefoundertape, apollostudio, videocontentforstartups, PostHog's recording-demo-videos skill, the windmill demo-video skill, learnermaker/project-demo-video-skill and Code-Victor/skills ui-demo-video.
