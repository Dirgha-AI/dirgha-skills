# Funnel benchmarks (public, dated, tiered)

Every number here was fetched from a public page on **2026-12-05**. The tier says how much weight the number can carry: a platform-wide dataset is stronger than a vendor rule of thumb, and a founder survey is self-reported. If a number could not be fetched, it is `UNKNOWN`; nothing is estimated silently.

These are **cold-outreach proxies**, not founder-to-investor conversion data. No public dataset of investor reply and term-sheet rates was located at build time, so treat the ranges as planning context and replace them with the user's own measured rates as soon as they exist.

## Rate table

| # | Metric | Value used | Source | Fetched | Tier | Notes |
|---|---|---|---|---|---|---|
| 1 | Cold email reply rate, all campaigns | 3.43% average; 5.5%+ top quartile; 10.7%+ top 10% | https://instantly.ai/cold-email-benchmark-report-2026 | 2026-12-05 | Vendor platform aggregate | Billions of interactions across thousands of workspaces, 2025-01-01 to 2025-12-18. Denominator is emails sent, all replies included. |
| 2 | Cold email reply rate, strict denominator | 0.45% average; 0.57% for founders/owners | https://belkins.io/blog/cold-email-response-rates | 2026-12-05 | Agency study | 7,530,489 emails and 34,393 replies across 2025 client campaigns. Replies divided by total sends, auto-replies and bounces excluded. |
| 3 | Meeting booked rate | 0.5% to 2.5% of sends; enterprise 0.3–0.8%, mid-market 0.5–1.5%, SMB 1.0–2.5% | https://www.cleverly.co/blog/cold-email-benchmarks-by-industry | 2026-12-05 | Agency compilation | Page modified 2026-12-04, covering 2025–2026 sends. It aggregates several vendor studies; the meeting ranges are presented as campaign-type guidance. |
| 4 | Meeting booked rate, second source | 0.5% to 2% of prospects emailed; no-show rate about 20% | https://instantly.ai/blog/meeting-email-metrics-to-track-response-booking-rates/ | 2026-12-05 | Vendor blog / rule of thumb | The page gives no formal dataset for the meeting rate and uses prospects emailed as its denominator. Use it as a sanity band only. |
| 5 | Positive replies as a share of all replies | 40% to 60% | https://www.cleverly.co/blog/cold-email-benchmarks-by-industry | 2026-12-05 | Agency compilation | Stated as typical, not measured in a single published study. |
| 6 | Positive reply to booked meeting | 30% to 60% of positive replies | https://www.cleverly.co/blog/cold-email-benchmarks-by-industry | 2026-12-05 | Agency compilation | Same caveat as row 5. |
| 7 | Investor meetings before a term sheet | 5 to 8 meetings in 2026; 2 to 3 in 2021–2022 | https://qubit.capital/blog/fundraising-assumptions-hurting-startups | 2026-12-05 | Advisory firm blog | Published 2026-04-15. The figure is a market observation, not a survey with a stated sample. |
| 8 | Median pre-seed to Seed raise duration | 6 to 9 months end to end | https://qubit.capital/blog/fundraising-assumptions-hurting-startups | 2026-12-05 | Advisory firm blog | Same source as row 7. |
| 9 | Time spent actively raising | 47% took 4–6 months; 31% 1–3 months; 8% under one month; 14% 7–12 months | https://www.highalpha.com/blog/saas-fundraising-in-2026-what-data-tells-us-about-the-process | 2026-12-05 | Self-reported founder survey | Published 2026-02-13. The page does not state the sample size; read it as directional. |
| 10 | Investors met per raise | Half met 11–50; one third met fewer than 10; 14% met 51–100; 4% 101–200; 2% more than 200 | https://www.highalpha.com/blog/saas-fundraising-in-2026-what-data-tells-us-about-the-process | 2026-12-05 | Self-reported founder survey | Same source and caveat as row 9. |
| 11 | Raise outcome | 75% raised at or above target; 15% below target; 10% unsuccessful | https://www.highalpha.com/blog/saas-fundraising-in-2026-what-data-tells-us-about-the-process | 2026-12-05 | Self-reported founder survey | Survey respondents who raised are more likely to answer; survivorship bias applies. |

## Unknown rows

| Metric | Status | Why |
|---|---|---|
| First investor meeting to term-sheet conversion | `UNKNOWN` | No public dataset with a stated sample and denominator was located at build time. Do not derive it from meeting counts without saying it is your own arithmetic. |
| Term sheet to close conversion | `UNKNOWN` | Same reason. |
| Founder cold outreach versus warm introduction, investor-specific | `UNKNOWN` | Public benchmarks describe B2B sales outreach, not investor inbound. |
| Reply rate for investor outreach specifically | `UNKNOWN` | The rows above are cold-email proxies from other categories. |

## Using these ranges

`scripts/funnel_model.py` takes ranges from the command line and prints every assumption. A conservative example:

```bash
python scripts/funnel_model.py \
  --touches 300 \
  --reply-rate 0.45,3.43 \
  --meeting-rate 30,60 \
  --term-sheet-rate 5,15 \
  --label "public cold-email proxy range; replace with measured rates"
```

The term-sheet rate is deliberately user-supplied: the public rows above do not support a defensible default.

## Denominator warning

The same campaign can look like a 0.45% reply rate or a 5% reply rate depending on whether the denominator is sends, recipients, or openers, and whether auto-replies count. Always print the denominator next to the number. Never compare two sources without checking it.
