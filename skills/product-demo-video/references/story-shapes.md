# Story shapes

Five shapes cover almost every product demo. Pick one before writing beats: a
shape fixes the length, the beat count and the ending, so the storyboard cannot
drift. All are cut from the same rule - one real job, proof early, honest waits.

| Shape | Length | Beats | Use for |
|---|---|---|---|
| Fix before/after | under 45 s | 6-8 | bug-fix clips, "X is now faster", changelog posts |
| Feature tour | 45-60 s | 8-10 | a new surface with several moments worth seeing |
| Launch film | under 2 min | 4 | a launch-page hero video, a first demo of the product |
| Changelog clip | 30-60 s | 6-8 | one release, one change |
| Pull-request video | 10-30 s | 3-5 | attached to a PR, watched by reviewers |

Each shape below gives the beats, the timing and what breaks it.

## 1. Fix before/after - under 45 s

The strongest shape for a single change. The viewer sees the broken state, the
fix, and the fixed state, in that order, and can compare them.

| # | Time | Beat |
|---|------|------|
| 1 | 0-5 s | Broken state, already on screen: the failure, the slow number, the ugly output |
| 2 | 5-12 s | The one action that fixes it |
| 3 | 12-25 s | The result running, waits compressed under an elapsed card |
| 4 | 25-32 s | Before and after side by side, same input |
| 5 | 32-40 s | End card: install or upgrade command, URL |

What breaks it: showing the fix before the pain, changing more than one thing,
or editing the "after" number by hand.

## 2. Feature tour - 45-60 s

Despite the name, this is not a tour of everything. It is one workflow with
three or four moments worth seeing, in the order a user meets them.

| # | Time | Beat |
|---|------|------|
| 1 | 0-8 s | The best moment first - the result, already real |
| 2 | 8-18 s | Setup: the smallest real starting state |
| 3 | 18-30 s | Moment A, with a caption naming what changed |
| 4 | 30-42 s | Moment B, same task continuing |
| 5 | 42-52 s | The finished result |
| 6 | 52-60 s | End card |

Beat count grows to 8-10 when each moment gets a zoom and a caption pair. What
breaks it: five unrelated features, or a menu walkthrough with nothing running.

## 3. Launch film - 4 beats, under 2 min

Four beats, in this order: **pain, tool, result, next step**. It is the only
shape allowed to be a little slower, because it is often the first thing a
stranger sees.

| # | Beat | Length | Content |
|---|------|--------|---------|
| 1 | Pain | 15-25 s | The real mess: the failing terminal, the spreadsheet, the manual step done by hand |
| 2 | Tool | 20-30 s | The product doing the thing, one job, real output |
| 3 | Result | 20-30 s | The clean end state, with the number or artifact that proves it |
| 4 | Next step | 5-8 s | Install command and URL |

What breaks it: a logo intro before the pain, more than one tool beat, or a
"next step" that is a waitlist instead of a command.

## 4. Changelog clip - 30-60 s

One release, one change. It is the fix before/after with a version attached.

| # | Time | Beat |
|---|------|------|
| 1 | 0-6 s | What changed, as a caption over the old behaviour |
| 2 | 6-14 s | Who cares - the concrete situation that was bad |
| 3 | 14-30 s | The new behaviour, running |
| 4 | 30-42 s | Before/after comparison on the same input |
| 5 | 42-50 s | Upgrade command (`npm update demo`) and the release link |

What breaks it: covering three changes in one clip, or showing the new behaviour
without ever showing the old one.

## 5. Pull-request video - 10-30 s

Made for reviewers, not customers. It answers "what does this change do and does
it work" faster than reading the diff. Usually unlisted and embedded in the PR.

| # | Time | Beat |
|---|------|------|
| 1 | 0-5 s | The bug: failing test or wrong output |
| 2 | 5-15 s | The change: the diff, scrolled to the relevant hunk |
| 3 | 15-25 s | The proof: the test passing or the output now correct |

What breaks it: an intro, an end card selling something, or a video longer than
the diff it explains. Keep it unlisted and delete it when the PR merges if it
shows unreleased work.
