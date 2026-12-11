# Final Data Analysis Report

## Project introduction

This project analyzes the supplied e-commerce order dataset to describe sales, category and region activity, customer purchasing patterns, payment mix, discount observations, and delivery experience. The work follows the agreed milestone scope and uses the actual CSV values. It supports descriptive business questions; it is not a forecast or causal evaluation.

## Business requirements and problem

Sales leadership, marketing, and operations need a shared view of the available sales and service measures. The project is intended to establish reproducible metrics, compare performance using the fields present, and identify areas for further investigation.

In scope are total recorded revenue, order and customer counts, average order value, category/region/payment comparisons, customer ID purchasing frequency, discounts, delivery duration, ratings, and date patterns. The business requirements and questions are documented in [business requirements](../business/business_requirements.md) and [business questions](../business/business_questions.md).

The source does not include verified definitions for currency, revenue, discount, or region mapping. It lacks product SKUs, cost/margin, returns, inventory, customer demographics, and campaign data. Recommendations therefore avoid claims about profit, real-world geography, demographics, or cause and effect.

## Dataset description

- **File:** `dataset/ecommerce_sales_analytics_5000.csv`
- **Size:** 5,000 rows and 12 columns.
- **Fields:** `order_id`, `order_date`, `customer_id`, `product_category`, `region`, `quantity`, `unit_price`, `discount`, `payment_method`, `delivery_days`, `customer_rating`, and `revenue`.
- **Distinct IDs:** 5,000 order IDs and 989 customer IDs.
- **Initial quality profile:** 0 missing values, 0 blank values, and 0 exact duplicate rows.
- **Observed categories:** Beauty, Clothing, Electronics, Home; regions East, North, South, West; payment methods COD, Card, Wallet.
- **Date span:** 2022-01-01 to 2035-09-09. With the 2026-12-10 reporting cutoff, most records are future-dated.

## Preprocessing summary

The raw dataset was not modified. The reusable pipeline trimmed text fields, removed exact duplicate rows, dropped rows only if required fields were missing, parsed dates/numeric fields, validated basic consistency constraints, screened IQR outliers, created calendar and future-date features, and exported `dataset/ecommerce_sales_cleaned.csv`.

| Processing result | Value |
|---|---:|
| Source rows | 5,000 |
| Exact duplicate rows removed | 0 |
| Rows missing required fields removed | 0 |
| Output rows | 5,000 |
| Future-dated rows preserved and flagged (as of 2026-12-10) | 3,195 (63.90%) |
| Revenue values outside 1.5-IQR bounds | 67 |
| Outliers removed or capped | 0 |

`revenue` and `discount` are preserved as supplied. The pipeline also adds order year/month, `is_future_dated`, and `gross_sales_before_discount`; the latter is a derived arithmetic measure, not a replacement for the supplied revenue.

## 1. Scope and dataset

This report analyzes the cleaned copy of `dataset/ecommerce_sales_analytics_5000.csv`, which contains 5,000 order records and 989 distinct customer IDs. Every record has a distinct order ID. The analysis treats each distinct order ID as an order for order counts and groups revenue by order ID for average order value.

The source does not specify a currency, whether the records represent real or synthetic transactions, the definition of the `revenue` field, or the units of `discount`. Monetary results below are therefore in **unspecified dataset units**. The preprocessed data preserves the source values. All descriptions are observational, not causal.

## 2. Overall measures

| Measure | Result |
|---|---:|
| Recorded total revenue | 5,109,775.74 unspecified units |
| Orders (distinct `order_id`) | 5,000 |
| Customers (distinct `customer_id`) | 989 |
| Average order value (mean of order-level recorded revenue) | 1,021.96 unspecified units |
| Median order-level recorded revenue | 796.65 unspecified units |
| Average customer rating | 2.974 / 5 |
| Average delivery duration | 6.119 days |

The AOV is provisional: it assumes the supplied `revenue` is an order-level amount. Although each ID is unique in this file, the source does not document row granularity or the revenue calculation.

## 3. Descriptive statistics

The table uses sample standard deviation and sample variance. For `unit_price`, four values tie as modes. For `revenue`, 60 values tie as modes, so there is no single representative mode.

| Measure | Mean | Median | Mode(s) | Std. dev. | Variance | Min | Q1 | Q3 | Max |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| Quantity | 4.045 | 4 | 7 | 2.020 | 4.082 | 1 | 2 | 6 | 7 |
| Unit price | 308.419 | 309.89 | 124.05, 157.42, 290.88, 473.59 | 169.259 | 28,648.734 | 15.15 | 161.895 | 455.558 | 599.96 |
| Discount (as recorded) | 0.180 | 0.18 | 0.25 | 0.101 | 0.010 | 0 | 0.09 | 0.27 | 0.35 |
| Delivery days | 6.119 | 6 | 10 | 3.153 | 9.943 | 1 | 3 | 9 | 11 |
| Customer rating | 2.974 | 3 | 2.2 | 1.158 | 1.340 | 1 | 2 | 4 | 5 |
| Revenue (unspecified units) | 1,021.955 | 796.65 | 60 tied modes | 825.584 | 681,589.303 | 11.21 | 354.528 | 1,515.690 | 4,119.33 |

## 4. Revenue by category and region

### Product category

| Category | Orders | Revenue (unspecified units) | Share of total revenue |
|---|---:|---:|---:|
| Electronics | 1,777 | 1,829,899.22 | 35.81% |
| Clothing | 1,531 | 1,531,931.72 | 29.98% |
| Home | 969 | 982,083.92 | 19.22% |
| Beauty | 723 | 765,860.88 | 14.99% |

Electronics has the highest recorded category revenue and order count. This is a descriptive result; product-level identifiers and margins are unavailable, so it does not establish product profitability.

### Region

| Region | Orders | Revenue (unspecified units) | Average delivery days | Average rating |
|---|---:|---:|---:|---:|
| West | 1,289 | 1,345,582.16 | 6.082 | 2.962 |
| North | 1,276 | 1,281,508.45 | 6.118 | 2.993 |
| South | 1,208 | 1,246,640.90 | 6.173 | 2.968 |
| East | 1,227 | 1,236,044.23 | 6.104 | 2.973 |

West has the highest recorded revenue and order count. Region names are generic labels, not confirmed geographic locations.

## 5. Customer purchasing pattern

- 950 of 989 customers have more than one recorded order (**96.06%**).
- 39 customers have one recorded order.
- Customers have a mean of **5.06** and median of **5** distinct orders; the observed range is **1–14**.

This describes repeat IDs within this file, not a validated retention or loyalty rate. Customer IDs may not represent unique real-world people.

## 6. Payment methods

| Payment method | Orders | Order share | Revenue (unspecified units) |
|---|---:|---:|---:|
| Card | 2,270 | 45.40% | 2,366,248.20 |
| COD | 1,774 | 35.48% | 1,788,408.44 |
| Wallet | 956 | 19.12% | 955,119.10 |

Card is the most frequently recorded payment method. This is a count of supplied records, not evidence about payment preference in a larger customer population.

## 7. Discount and revenue

Discount values are grouped in raw numeric bands, without converting them to percentages. Average recorded revenue per order decreases across these bands:

| Recorded discount band | Orders | Average revenue per order |
|---|---:|---:|
| <= 0.10 | 1,401 | 1,159.46 |
| > 0.10–0.20 | 1,401 | 1,057.96 |
| > 0.20–0.30 | 1,502 | 943.94 |
| > 0.30 | 696 | 841.07 |

Pearson correlation between recorded discount and revenue is **-0.139**; Spearman rank correlation is **-0.111**. These are weak negative associations in this dataset and do not show that discounts cause lower revenue. Order value, product mix, field definitions, and the discount calculation need validation before business interpretation.

## 8. Delivery and customer ratings

- Mean delivery duration is **6.119 days**; mean ratings by region range from **2.962** to **2.993**.
- Pearson correlation between delivery days and customer rating is **-0.018**; Spearman correlation is **-0.018**.

The correlations are close to zero in these records. This does not establish that delivery performance has no effect on satisfaction; ratings may be influenced by factors not included in the dataset.

## 9. Distribution, correlations, and outliers

- Revenue is right-skewed (skewness **1.002**); its mean exceeds its median.
- Quantity, unit price, discount, delivery days, and rating have skewness values close to zero in this dataset.
- Revenue has **67** observations outside the 1.5-IQR bounds. No observations in the other five screened fields were outside their calculated bounds.
- Pearson correlations of revenue with quantity (**0.624**) and unit price (**0.678**) are positive. This is consistent with revenue being related to order size and price, but does not validate the revenue formula.

Outliers were identified for investigation, not removed.

## 10. Time coverage and interpretation

The order dates span **2022-01-01 to 2035-09-09**. Using **2026-12-10** as the as-of date, **3,195 of 5,000 records (63.90%)** are future-dated. Annual aggregation is available from the computed EDA outputs, but the future-dated portion prevents interpreting the full series as observed historical sales. No seasonal or growth conclusion is asserted here.

## 11. Method and reproducibility

Run the analysis from the project root:

```powershell
python -m backend.exploratory_data_analysis
```

Reusable functions are in `backend/exploratory_data_analysis.py` and `backend/statistical_analysis.py`. Numeric summaries, Pearson/Spearman matrices, and IQR calculations are computed from the cleaned dataset; Spearman correlation is computed from ranked values and does not require SciPy.

## 12. Limitations

- Currency and revenue formula are unknown.
- Discount units and meaning are unknown.
- Most of the date range is future-dated relative to the project date.
- There are no costs, returns, inventory, product SKUs, customer demographics, or campaign details.
- Relationships are descriptive and cannot establish causation.

## 13. Important findings and business insights

1. **Category:** Electronics leads recorded revenue (1,829,899.22 unspecified units; 35.81%) and order count (1,777). This does not establish profitability.
2. **Region:** West has the highest recorded regional revenue (1,345,582.16 unspecified units) and order count (1,289). Region names are generic.
3. **Customers:** 950 of 989 customer IDs have multiple recorded orders (96.06%); this is not a verified retention rate.
4. **Payment:** Card is recorded for 2,270 orders (45.40%), the largest payment-method count.
5. **Discount:** Discount and revenue have weak negative associations (Pearson -0.139; Spearman -0.111). Average recorded revenue decreases across raw discount bands, but this is not evidence that discounting causes the difference.
6. **Delivery and rating:** Delivery duration and rating correlations are near zero (Pearson -0.018; Spearman -0.018); the average rating is 2.974/5.
7. **Distribution:** Revenue is right-skewed (skewness 1.002); the 1.5-IQR screen identifies 67 records for review, none automatically removed.
8. **Time coverage:** 3,195 rows are future-dated at the reporting cutoff. The full time series cannot be interpreted as realized historical sales.

The eight rendered charts and their individual interpretations are in [visualization insights](visualization_insights.md).

## 14. Business recommendations

Resolve the future-date issue and confirm currency, revenue formula, discount units, and customer/region identifier semantics before using these figures for operational decisions. Then validate category economics with cost and margin data, evaluate promotions using a controlled design, and enrich delivery/customer measures with promised dates and verified identifiers. The evidence and limits for each action are detailed in [business recommendations](business_recommendations.md).

## 15. Conclusion

The project establishes a reproducible descriptive baseline from the supplied data and delivers a local interactive dashboard plus static visualizations. The dataset supports comparisons across its recorded dimensions, but its future dates and undocumented business definitions limit decision use. Confirming source semantics and adding margin, conversion, inventory, and delivery-context fields are the highest-value next steps before drawing broader business conclusions.

