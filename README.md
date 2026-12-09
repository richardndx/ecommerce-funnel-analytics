# E-Commerce Sales Funnel & Channel Efficiency Analysis (BigQuery + Power BI)

## Executive Summary
An end-to-end funnel, channel attribution, and product revenue analysis of **4,291 unique visitors**, **709 buyers**, and **$76,191.82 in gross revenue** across a 30-day window. Built using **Google BigQuery (SQL)** for event deduplication, time-to-conversion tracking, and funnel aggregation, and **Microsoft Power BI** for interactive executive reporting.

![Dashboard Preview](dashboard_preview.png)

---

## Key Business Insights

* **Primary Funnel Bottleneck (View-to-Cart):** Out of **4,291** unique visitors, **1,338 (31.2%)** added an item to their cart. However, once users reached the payment stage (**770**), **92.1% (709)** completed their purchase—indicating that conversion friction occurs upstream during product discovery and cart addition rather than during checkout or payment processing.
* **Channel Efficiency vs. Volume:** **Organic** generated the highest traffic volume (**1,757** visitors, **17.1%** conversion), while **Email** delivered the strongest conversion efficiency (**33.9%** conversion across **449** visitors). **Social** drove high top-of-funnel volume (**1,261** visitors) but converted at only **6.7%**, signaling a high-impact opportunity to audit social landing pages and reallocate budget toward email capture and retargeting.
* **Unit Economics & Product Mix:** Average Order Value (AOV) held steady at **$107.46** across **709** completed orders, with overall site conversion at **16.5%**. Top-performing SKU **`205`** led revenue at **$13,427.02** (**18.1%** conversion), followed closely by SKU **`101`** (**$13,127.79**, **16.5%** conversion).

---

## Tech Stack & Methodology

* **Data Warehouse & Transformation (Google BigQuery):**
  * Deduplicated multi-stage user event logs (`page_view`, `add_to_cart`, `begin_checkout`, `add_payment_info`, `purchase`) using Common Table Expressions (CTEs) and conditional distinct aggregation (`COUNT(DISTINCT CASE WHEN ...)`).
  * Built rolling 30-day window filters anchored to the maximum dataset timestamp (`DATE_SUB` / `TIMESTAMP_DIFF`) to measure stage-to-stage conversion rates, average view-to-cart and cart-to-purchase journey times, and SKU-level unit economics.
* **Business Intelligence & Visualization (Power BI):**
  * Authored custom DAX measures (`Visitors`, `Buyers`, `Overall Conversion %`, `Total Revenue`, and `Average Order Value`) with explicit `CALCULATE` and `DISTINCTCOUNT` filters.
  * Designed a clean executive layout featuring KPI summary cards, a 5-stage conversion funnel, a dual-axis channel volume vs. conversion combo chart, a 30-day revenue trend line, and interactive `traffic_source` and `product_id` slicers.

---

## Repository Structure

```text
ecommerce-funnel-analytics/
├── README.md                   # Project overview, executive findings, and methodology
├── dashboard_preview.png       # Static preview of the Power BI executive dashboard
├── ecommerce_funnel.pbix       # Interactive Power BI Desktop report file
├── sql/
│   └── funnel_analysis.sql     # Complete BigQuery SQL suite (funnel, timing, revenue, SKU)
└── data/
    └── user_events.csv         # Anonymized source event log dataset
```

---

## How to Explore This Project
1. **View the SQL Logic:** Open `sql/funnel_analysis.sql` to review the BigQuery CTEs for channel attribution, journey duration, and SKU conversion rates.
2. **Interact with the Dashboard:** Download `ecommerce_funnel.pbix` and open it in **Power BI Desktop** to filter dynamically by `traffic_source` (`organic`, `social`, `paid_ads`, `email`) or individual `product_id`s.