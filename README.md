# E-Commerce Funnel Analytics & Experimentation

[Power BI report](ecommerce_funnel.pbix) · [BigQuery queries](funnel_analysis.sql) · [Statistical analysis and A/B test design](statistics/README.md)

**Where do shoppers leave the funnel?** Of 4,291 visitors, 1,338 added a product to their cart (31.2%). By the payment step, 709 of 770 shoppers completed a purchase (92.1%). The largest drop came before shoppers added an item.

![Power BI report showing the purchase funnel, conversion by traffic source and daily revenue](dashboard_preview.png)

## Dashboard results

| Visitors | Buyers | Conversion | Gross revenue | Average order value |
|---:|---:|---:|---:|---:|
| 4,291 | 709 | 16.5% | $76,191.82 | $107.46 |

Organic search brought in the most visitors (1,757). Email had the highest purchase rate (33.9%). Social traffic brought in 1,261 visitors and converted at 6.7%.

The BigQuery queries count distinct users at each stage. The reporting window starts at midnight 30 days before the last event date and includes the partial final day. The Power BI report uses DAX measures and filters by channel and product.

## Why test the social landing page?

The [event log](user_events.csv) contains 9,381 events from 5,000 users. To give each visitor the same opportunity to convert, the analysis follows users for 24 hours after their first page view. That leaves 4,857 users with complete follow-up across the full dataset, a different population from the dashboard.

| First-touch channel | Added to cart within 24 hours | Rate |
|---|---:|---:|
| Social | 194 of 1,426 | 13.60% |
| Organic | 649 of 1,983 | 32.73% |

Social visitors added items to their carts **19.1 percentage points less often** than organic visitors (95% CI for social minus organic, −21.81 to −16.36 points). The channels may attract shoppers with different purchase intent. A randomized test can isolate the effect of a page change.

**Proposed A/B test.** Randomly assign 4,472 eligible social visitors to the current page or a version with a more prominent add-to-cart button. With 2,236 users per arm, the design has 80% power to detect a 3 percentage point increase at a two-sided 5% significance level. Monitor purchase conversion and revenue per user alongside cart conversion. The experiment has not run.

## Reproduce the analysis

Run from the repository root with Python 3.10 or later. The analysis uses the standard library.

```sh
python statistics/analyze.py user_events.csv
python -m unittest discover -s statistics -v
```

[Python analysis](statistics/analyze.py) · [Cohort SQL](statistics/cohort.sql) · [Saved results](statistics/historical_results.json) · [Test cases](statistics/test_analyze.py)
