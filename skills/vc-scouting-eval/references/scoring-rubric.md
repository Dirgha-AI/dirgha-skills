# Scoring rubric

> **Example defaults.** These six dimensions and weights are a starting point to tune to the user's mandate. They are not a universal standard, an industry benchmark, or a claim that one weighting is correct. Print the weights and the mandate next to every ranked list. The weights are pending publication confirmation; treat them as illustrative until confirmed.

## Dimensions and weights

| Dimension | Example weight | What it measures | Source field |
|---|---|---|---|
| Stage fit | 20 | Does the firm's published stage focus match the round? | `stage_focus` |
| Sector fit | 25 | Does the firm's published sector focus overlap the company? | `sector_focus` |
| Geography fit | 15 | Can the firm invest in the company's market? | `geography` |
| Recency | 20 | Is there public activity from the last six months? | `last_activity_date` |
| Route | 15 | Is there a published way to reach the firm? | `route` |
| Capacity | 10 | Does the published cheque range fit the mandate? | `cheque_min`, `cheque_max` |

Weights are relative. The example defaults above sum to 105; the scorer normalises them to a 100-point scale. Change them explicitly and show the change in the output.

## Dimension scoring (0 to 1)

Each dimension scores `1.0`, `0.5`, `0.0`, or `UNKNOWN`. A dimension is measured when the input exists and can be parsed; otherwise it is `UNKNOWN`.

| Dimension | 1.0 | 0.5 | 0.0 |
|---|---|---|---|
| Stage | Mandate stage appears exactly in `stage_focus`. | A stage token overlaps or the firm lists an adjacent stage. | No overlap. |
| Sector | At least one exact sector token matches. | A token contains or is contained by a mandate token. | No overlap. |
| Geography | Exact market match, or the firm publishes `global`/`anywhere`. | Region overlap (for example a country and its region). | Disjoint markets. |
| Recency | Activity is 183 days old or less. | Activity is 184 to 365 days old. | Activity is older than 365 days. |
| Route | A published direct route (form, application, public contact address). | A published indirect route (`intro only`, `referral`). | A route that exists but is explicitly closed. Missing or guessed is `UNKNOWN`. |
| Capacity | The firm's published range sits fully inside the mandate range. | The ranges overlap. | The ranges are disjoint. |

Parsing rules:

- Stage, sector, and geography fields may hold several values separated by `;`, `,`, or `/`.
- Blank, `unknown`, `n/a`, `tbd`, `guess`, and `guessed` are `UNKNOWN`.
- Dates must be `YYYY-MM-DD`. Anything else is `UNKNOWN`.
- Cheque values may include thousands separators or a `k`/`m` suffix. A single value is treated as both minimum and maximum. Missing is `UNKNOWN`.

## Score

```
score = 100 * sum(weight_i * dimension_score_i) / sum(weight_i)
```

An `UNKNOWN` dimension contributes `0` to the numerator. That is the unknown-is-zero rule: a missing fact must never be silently replaced by an average, and it must never help a row.

`evidence_dimensions` counts how many of the six dimensions were measured, whether they scored high or low. A measured mismatch is evidence; a blank is not.

## Tiers and confidence

| Tier | Score band | Meaning |
|---|---|---|
| A | 75 and above | Strong fit on the measured dimensions. |
| B | 55 to 74.9 | Good fit with gaps to close. |
| C | 35 to 54.9 | Weak or partial fit; keep only with a specific reason. |
| D | below 35 | Exclude unless a human overrides with a written reason. |

Confidence is separate from score:

- `CONFIRMED`: all six dimensions measured, recency is current (1.0), and the route is direct (1.0).
- `PROVISIONAL`: anything less. A provisional row can rank high but cannot enter a send batch until the gaps are closed.

Never blend confirmed and provisional rows in one unlabelled list.

## Enrichment order

Spend effort in this order so a row becomes sendable with the fewest lookups:

1. Firm identity and source URL.
2. Stage and sector focus, from the firm's own published thesis or portfolio page.
3. Cheque range, as published.
4. Dated activity, with URL and date.
5. Named contact and role.
6. Published route.

Stop when the row is `CONFIRMED` and clears every hard gate. Do not enrich a row that already failed a gate.

## Deterministic ordering

Rank by score descending, then evidence count descending, then firm name and person name in case-insensitive order. The same input, mandate, weights, and as-of date must produce the same output byte for byte.

## Worked example

Using the example weights (total 105), a row with exact stage, sector, and geography, current activity, a direct route, and a cheque range inside the mandate scores:

```
(20*1 + 25*1 + 15*1 + 20*1 + 15*1 + 10*1) * 100 / 105 = 100.0
```

If recency is unknown and every other dimension is exact:

```
(20*1 + 25*1 + 15*1 + 20*0 + 15*1 + 10*1) * 100 / 105 = 81.0
```

The score falls, and `evidence_dimensions` is 5, so the row stays `PROVISIONAL`. That is the intended behaviour: missing evidence costs rank and confidence.
