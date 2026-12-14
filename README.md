# E-Commerce Funnel Analytics & Experimentation

**Stack** · [BigQuery (SQL)](funnel_analysis.sql) · [Power BI (DAX)](ecommerce_funnel.pbix) · [Python 3.10+ (standard library)](statistics/analyze.py)

## Executive Summary

Of **4,291 visitors** in the 30-day reporting window, **1,338 (31.2%)** added a product to their cart. Of the 770 who reached payment, **709 (92.1%)** completed a purchase. The largest drop came before shoppers added an item, particularly among social visitors. **Test a more visible add-to-cart button for social visitors before redesigning checkout.**

## 30-Day Dashboard Snapshot

BigQuery counts distinct users at each funnel stage from midnight 30 days before the last event date through the partial final day. The Power BI report supports filtering by channel and product.

| Visitors | Buyers | Overall conversion | Gross revenue | Average order value |
|---:|---:|---:|---:|---:|
| 4,291 | 709 | 16.5% | $76,191.82 | $107.46 |

Organic search drove the most traffic (**1,757 visitors**), and email had the highest purchase conversion (**33.9%**). Social brought in **1,261 visitors** and converted at **6.7%**.

![Power BI report showing the purchase funnel, conversion by traffic source, and daily revenue](dashboard_preview.png)

## 24-Hour Cohort Analysis & A/B Test Design

The full [event log](user_events.csv) contains **9,381 events** from **5,000 users**. To avoid right censoring, the [cohort analysis](statistics/cohort.sql) includes only the **4,857 users** with 24 hours of observable follow-up after their first page view. This population differs from the 30-day dashboard audience.

| First-touch channel | Added to cart within 24 hours | Add-to-cart rate |
|---|---:|---:|
| Social | 194 / 1,426 | 13.60% |
| Organic | 649 / 1,983 | 32.73% |

Social visitors were **19.1 percentage points** less likely to add an item to their cart than organic visitors (95% CI for social minus organic, −21.81 to −16.36 pp). Differences in purchase intent could explain part of the gap. A [randomized test](statistics/README.md) would isolate the button’s effect. **The experiment has not run.**

- **Design.** Randomly assign **4,472 eligible social visitors** (2,236 per arm) to the current page or a version with a more prominent add-to-cart button. The design uses **80% power** and a two-sided α of 0.05.
- **Primary target.** Detect a **3.0 percentage point lift** in 24-hour cart conversion, from 13.6% to 16.6%. That would mean 30 additional shoppers adding an item per 1,000 eligible visitors.
- **Rollout rule.** Expand only if the lift is statistically credible and commercially worthwhile and the results rule out unacceptable declines in **purchase conversion** and **revenue per user**. If more shoppers add items but fewer buy, investigate downstream drop-off first.

## Reproduce the Analysis

See the [setup guide](INSTALL.md) for BigQuery and Power BI. Run these Python commands from the repository root to reproduce the [saved results](statistics/historical_results.json) and run the [tests](statistics/test_analyze.py).

```bash
python statistics/analyze.py user_events.csv
python -m unittest discover -s statistics -v
```
