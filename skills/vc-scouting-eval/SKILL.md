---
name: vc-scouting-eval
description: Build and score a neutral investor target list, then diligence VCs before a term sheet. Use when you need to find investors, build a target list, score investors, diligence a VC, or estimate how many investors to contact.
---

# VC Scouting & Evaluation

## Intent

Turn a fundraising mandate into a ranked, evidence-labelled investor target list, then run social diligence before any term-sheet conversation. The workflow is gates first, sources second, scoring third. It never starts from "how many names can we scrape".

Use this skill when the user asks to find investors, build a target list, score investors, diligence a VC, or work out how many investors they should contact. It applies to any startup and any geography; the sample data in this repository is fictional.

This skill does not send outreach, scrape private data, buy contact lists, or promise a closing timeline. The user approves every external action.

## Inputs

Collect these before scoring anything. Missing answers are recorded as `UNKNOWN`, not guessed.

- **Round:** stage label, target amount, instrument (priced round, SAFE, convertible), and the mandate currency.
- **Fit gates:** sectors or business models that qualify, sectors that are excluded, and the geographies the company can serve or incorporate in.
- **Check-size band:** the minimum and maximum cheque the company can accept without distorting the round.
- **Conflict gates:** competitors, existing investors, and any firm the user cannot approach.
- **Capacity:** how many first meetings per week the founder can actually take, and who handles follow-up.
- **Source access:** which public or free investor sources the user can already reach. Paid databases require explicit approval per source.
- **As-of date:** the date used for recency scoring, so results are reproducible.

## Process (SOP)

### 1. Define gates first

Write the gates before opening any database: stage, sector, geography, check size, conflict, and capacity. A target that fails a hard gate is excluded even if it scores well on everything else. Record each gate and the reason it exists. If a gate cannot be measured, stop and ask; do not soften it into a preference.

### 2. Source union

Collect candidates from public or free sources the user can access, for example fund portfolio pages, published theses, public rankings, public event and accelerator lists, and public funding announcements. Union the sources, then deduplicate by firm and person before enriching. Keep the source URL and retrieval date for every row. Do not use a paid database, private list, or scraped contact file without explicit user approval for that source.

### 3. Enrich

Add only published, verifiable facts:

- **Dated activity:** a public signal from the last six months, with URL and date. Older signals stay but are marked stale.
- **Named contact:** a person whose role is published. Do not infer seniority from a name.
- **Published route:** the contact route the firm publishes (application form, public email address, intro policy). Never guess an address, never construct one from a pattern, and never present "warm intro only" as a direct route.
- **Cheque:** the cheque range as published. If the firm publishes only a fund size, record `UNKNOWN` for cheque rather than converting it.

### 4. Score

Score with the rubric in `references/scoring-rubric.md`. Unknown inputs contribute zero and are counted as missing evidence, not treated as neutral or average. Label every row `CONFIRMED` or `PROVISIONAL` from the evidence actually present, then rank into tranches (A/B/C/D). Keep a reason code per dimension so a reviewer can see why a row scored as it did.

### 5. Social diligence

Before any term-sheet stage, run the reference-call and red-flag protocol in `references/diligence-sources.md`. Talk to founders the firm backed, including at least one founder whose company struggled. Check public signals and record URL and date for each. If the red-flag gate fails, park the firm; do not negotiate around it.

### 6. Funnel expectations

Convert the user's own benchmark ranges into touches, replies, meetings, and term sheets with `scripts/funnel_model.py`. Print the assumptions with the arithmetic so a human can check it by hand. Public benchmark ranges and their sources live in `references/funnel-benchmarks.md`; use them as context, not as a promise.

State timeline physics plainly: multiple meetings precede a term sheet, diligence takes weeks, and fundraising commonly takes months. Do not offer or imply a two-week close. Cap weekly first meetings at the capacity the founder gave you.

### 7. Guardrails

- **One contact per firm** unless the firm publishes separate routes for separate mandates. Duplicate contacts waste the firm's attention and the founder's credibility.
- **The user approves every external send, application, or submission.** Draft only; never send.
- **No fabricated evidence.** Every date, cheque, route, and signal must trace to a URL and retrieval date. Missing is `UNKNOWN`.
- **No mass generic outreach.** A row without a specific, sourced reason to contact it does not belong in the send queue.
- **Neutral examples only.** Never put a real founder, fund, investor, or private deal into a template, example, or committed fixture.

## Outputs

- A target database CSV matching `templates/target-database.schema.csv`.
- A ranked, scored CSV produced by `scripts/score_targets.py`, including dimension scores, evidence count, tier, confidence, and reason codes.
- A merge report from `scripts/dedupe_merge.py` with input counts, duplicate counts, conflicts, and near-duplicate flags.
- A funnel scenario table from `scripts/funnel_model.py` with assumptions and hand-checkable arithmetic.
- A diligence scorecard matching `templates/diligence-scorecard.csv`, with a red-flag verdict per firm.
- A short decision log: gates applied, sources used, exclusions, and what remains `UNKNOWN`.

## Evidence

The workflow order (gates, union, dedupe, enrich, score, diligence, funnel) comes from the companion package plan for this skill. The scoring dimensions are example defaults, not a universal standard: tune them to the mandate and say so in the output.

Benchmark figures in `references/funnel-benchmarks.md` are public and dated, each with a source URL, fetch date, and evidence tier. Anything that could not be fetched is labelled `UNKNOWN` rather than estimated.

**Build vs integrate.** The commodity parts here are CSV parsing, Unicode normalisation, deterministic sorting, fuzzy string comparison, and CLI parsing. They are taken from the Python standard library (`csv`, `unicodedata`, `difflib`, `argparse`, `datetime`), which is maintained with CPython under the PSF-2.0 licence and needs no install. Richer third-party options were evaluated and not adopted for the shipped scripts: pandas (BSD-3-Clause), rapidfuzz (MIT), and dedupe (MIT) all add a runtime dependency and, for dedupe, a large ML stack, while the package requirement is stdlib-only scripts that run on any host with Python 3. The scripts stay small and testable; if a user needs record-linkage at scale, they can swap the matcher behind the script interface.

## Examples

All rows below are synthetic. They use `example.com` and invented names so they cannot be mistaken for a real firm.

| firm_name | person_name | stage_focus | sector_focus | geography | last_activity_date | route |
|---|---|---|---|---|---|---|
| ExampleCo Capital | Alex Example | seed | b2b saas; ai | us | 2026-10-01 | form on example.com/contact |
| Sample Ventures | Jordan Sample | pre-seed; seed | fintech | eu | 2026-09-15 | intro via portfolio founder |
| Placeholder Partners | Casey Placeholder | seed | climate; hardware | global | 2025-06-01 | published form |

`ExampleCo Capital` measures on every dimension and can reach a high tier. `Sample Ventures` is a partial fit with a published-but-indirect route, so it stays `PROVISIONAL`. `Placeholder Partners` has stale activity, so recency scores zero even though the firm otherwise fits.

Run `scripts/score_targets.py` on `examples/sample-targets.csv` to see the full ranked output.

## Metrics

Track these for the list and for the process:

- **Gate coverage:** share of rows with every hard gate recorded. Target 100%.
- **Evidence completeness:** share of rows with all six scoring dimensions measured. Report the number; do not hide it behind an average.
- **Dated activity:** share of rows with a public signal from the last six months. Target at least 70% before a send batch.
- **Route quality:** share of rows with a published route. Guessed or missing routes count as zero.
- **Funnel calibration:** actual replies per 100 touches and meetings per reply, compared with the ranges the user supplied. Update the ranges rather than rationalising the gap.
- **Diligence completion:** share of term-sheet-stage firms with at least three reference calls, including one struggled-case reference.

## Anti-Patterns

- Starting from database size ("we found 4,000 investors") instead of gates.
- Treating a missing cheque, date, or route as an average value instead of `UNKNOWN`.
- Guessing an email address or constructing one from a name pattern.
- Counting a warm-intro policy as a direct route.
- Scoring a firm highly on stale activity because the brand is well known.
- Sending the same generic email to every row.
- Contacting several partners at one firm in parallel.
- Promising a two-week close, or implying a term sheet before diligence.
- Using real names, private financials, or internal shortlists in examples or fixtures.
- Blending `CONFIRMED` and `PROVISIONAL` rows in one ranked list without a label.
