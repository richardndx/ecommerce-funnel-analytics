# Statistical inference & experimentation

## Reproduce
From the repository root, using Python 3.10+ (no third-party packages):

```bash
python statistics/analyze.py user_events.csv --output statistics/historical_results.json
python -m unittest discover -s statistics -v
```

`cohort.sql` provides the equivalent BigQuery cohort extraction for `ecommerce_project.user_events`. Update the table identifier if needed.

## Cohort and data quality
- Source: the repository's `user_events.csv`, blob `cf01e8774ad0b12f78998d078058936e98600f05`.
- 9,381 event rows, 5,000 users, no duplicate event IDs; each user has exactly one observed page view and one recorded traffic source. Event names include `checkout_start` and `payment_info`.
- Index: first observed page view for each user; first-view traffic source determines mutually exclusive channel membership. Count each user once, regardless of repeated outcome events.
- Outcome window: 24 hours from index; exclude 143 users whose complete follow-up is not observable before the final event (2026-02-03 04:10:18.555901 UTC). Naive timestamps are interpreted as UTC. The last observed event is used as a conservative coverage proxy; a production system should use an independently confirmed ingestion watermark.
- Timing limitation: all recorded journeys finish within 41 minutes of the first view. The 24-hour horizon does not truncate any observed conversion journey here, although the maturity rule excludes 143 users. Such short, tidy journeys warrant caution: dataset provenance and representativeness have not been established.
- Eligible cohort: 4,857 users. The dashboard restricts visits by calendar date instead (4,291 visitors).

## Results
95% Wilson score intervals, shown in percentages. These quantify binomial sampling uncertainty under independent-user assumptions, not bias from channel selection or dataset generation.

| Channel | Users | Add-to-cart users | Cart rate (95% CI) | Buyers | Purchase rate (95% CI) |
|---|---:|---:|---:|---:|---:|
| Email | 504 | 315 | 62.50% (58.19–66.62%) | 170 | 33.73% (29.74–37.97%) |
| Organic | 1,983 | 649 | 32.73% (30.70–34.83%) | 332 | 16.74% (15.16–18.45%) |
| Paid ads | 944 | 345 | 36.55% (33.53–39.67%) | 199 | 21.08% (18.60–23.80%) |
| Social | 1,426 | 194 | 13.60% (11.92–15.48%) | 98 | 6.87% (5.67–8.30%) |

### Exploratory hypothesis test
- Question: Is social traffic's 24-hour add-to-cart conversion rate different from organic traffic's?
- H0: p_social = p_organic. H1: p_social != p_organic. Two-sided pooled two-proportion z-test, nominal alpha 0.05. Expected cell counts exceed five.
- Social minus organic: **−19.12 percentage points** (Newcombe 95% CI −21.81 to −16.36 pp); z = −12.77; p = 2.53e−37.
The dashboard motivated this comparison, so the test is exploratory. Channel selection, product mix and purchase intent could all contribute to the difference.

## Purchase history

The event log lacks prior purchase history. All 4,857 users therefore have unknown customer status. With complete historical coverage, a purchase before the first observed view identifies a returning customer. The optional history file requires `user_id,purchase_date` columns.

```sh
python statistics/analyze.py user_events.csv --complete-purchase-history purchase_history.csv
```

## Proposed A/B experiment: social landing-page conversion
**Status: design only; no experiment assignment or treatment results exist.**

| Element | Prespecified design |
|---|---|
| Business hypothesis | A clearer product page with a more prominent add-to-cart action increases cart conversion for social traffic. |
| Control A | Existing product page. |
| Treatment B | Same page, but a more prominent add-to-cart CTA. Keep price, promotions, content and checkout unchanged. |
| Population | Social-acquired users visiting eligible product pages; exclude known bots/internal traffic using rules applied before randomization. |
| Randomization | 50:50 by stable user ID at first eligible view, sticky across visits. Record assignment and timestamp independently of subsequent clicks; log exposure separately. |
| Primary metric | Share of randomized eligible users who add to cart within 24 hours of assignment (intention-to-treat). |
| Baseline | 194/1,426 = 13.60%, from mature historical social cohort. |
| Minimum detectable effect | +3 absolute percentage points (16.60% target, ~22% relative lift). Proposed planning assumption, subject to business approval. |
| Statistical design | Two-sided alpha 0.05, 80% power, equal allocation; normal approximation. |
| Sample size | 2,236 users per arm; 4,472 total before any allowance for tracking loss. |
| Duration | At least two full weekly cycles and until sample target is reached; about 107 enrollment days at ~42 eligible social users/day, plus 24h maturation (about 108 days total). Recalculate with actual live eligible traffic. If impractical, choose a larger business-justified MDE or broader eligible population and recalculate before launch. |
| Guardrails | Purchase conversion, revenue per randomized user, page performance and error rate. Business owner must approve practical harm margins and guardrail inference plan before launch; cart-powered sample may be underpowered for these metrics. |
| Quality checks | Validate logging in an A/A or pilot; enforce one assignment per user; check 50:50 sample ratio with a chi-square test (flag p < .01), missing outcomes/tracking outages, cross-arm contamination and bot exclusions. Investigate failures before interpretation. |
| Analysis | Fixed horizon; no early significance stopping. After all follow-up matures, compute treatment minus control with the pooled two-proportion z-test and Newcombe CI (or exact inference if sparse). Report absolute and relative lift, counts, interval and p-value. Segment effects are exploratory unless prospectively powered and adjusted. |
| Decision | Consider rollout only if the primary CI is entirely above zero, effect is commercially worthwhile and agreed guardrails exclude unacceptable harm; otherwise iterate or gather additional evidence under a new design. Non-significance is not evidence of equivalence. |

This proposal assumes independent user outcomes, stable assignment, representative traffic and reliable instrumentation. The 3 pp MDE is a design choice, not an observed effect. No actual revenue uplift is claimed.

## Validation

The Python analysis reproduces [the saved results](historical_results.json) from the original CSV. Seven [unit tests](test_analyze.py) cover interval estimates, sample size, cohort selection, purchase history and channel counts. The cohort SQL was checked in DuckDB with dialect adjustments. Native BigQuery execution of that query remains unverified.
