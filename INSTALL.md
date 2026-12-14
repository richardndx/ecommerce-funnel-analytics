# Reproduce the funnel analysis

## Python

Use Python 3.10 or later. The analysis and tests use only the standard library. From the repository root, run

```sh
python statistics/analyze.py user_events.csv
python -m unittest discover -s statistics -v
```

The first command prints JSON without changing the [reference results](statistics/historical_results.json). The second runs seven tests.

Check the output against these values for the bundled CSV.

| Check | Expected result |
|---|---:|
| Unique events | 9,381 |
| Users with a full 24 hours of follow-up | 4,857 |
| Users excluded for incomplete follow-up | 143 |
| Social minus organic cart conversion | −19.12 percentage points |
| Required sample per arm for the proposed experiment | 2,236 |

The [experiment protocol](statistics/README.md) explains the sample size and rollout criteria.

## BigQuery

Load [user_events.csv](user_events.csv) into `ecommerce_project.user_events` or replace that table reference in both SQL files. Skip the header row. Use a UTC `TIMESTAMP` for `event_date`, `NUMERIC` for the nullable `amount`, `INT64` for the three ID columns and `STRING` for the event type and traffic source.

- [Funnel queries](funnel_analysis.sql) report on the window starting at midnight 30 days before the final event date. Expect 4,291 distinct visitors and 709 buyers.
- [Cohort query](statistics/cohort.sql) starts each user's 24-hour window at their first page view across the full log. Compare the resulting flags by user and channel with the Python analysis.

## Power BI

Download [ecommerce_funnel.pbix](ecommerce_funnel.pbix) and open it in Power BI Desktop. Clear the channel and product filters to compare totals with the [dashboard preview](dashboard_preview.png). The report covers the historical funnel. The proposed A/B test has no treatment results.
