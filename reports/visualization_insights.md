# Visualization Insights

The eight charts below are generated from `dataset/ecommerce_sales_cleaned.csv` by `backend/data_visualization.py`. Monetary values are in unspecified dataset units. The revenue formula and discount units are unknown. The monthly chart separates future-dated records from records dated on or before **2026-12-10**; 3,195 of 5,000 rows are future-dated, so the complete timeline is not historical evidence.

## 1. Bar chart: recorded revenue by category

![Recorded revenue by product category](figures/category_revenue_bar.png)

Electronics has the highest total recorded revenue (**1,829,899.22**, 35.81% of the dataset total), followed by Clothing (**1,531,931.72**). Beauty has the lowest category total (**765,860.88**). These totals reflect both order counts and order values; they are not profit comparisons.

## 2. Pie chart: order share by payment method

![Order share by payment method](figures/payment_method_pie.png)

Card represents **45.40%** of order IDs, COD **35.48%**, and Wallet **19.12%**. Card is the most frequently recorded method. This describes this dataset only and does not establish a general customer preference.

## 3. Line chart: monthly revenue, future rows separated

![Monthly revenue with future-dated records separated](figures/monthly_revenue_line.png)

The blue series contains rows dated on or before the as-of date; the dashed orange series contains future-dated rows. The vertical marker identifies the last non-future order date in the data. Future values are retained as requested, but must not be interpreted as realized sales. The chart therefore supports checking date coverage, not making a full-period growth or seasonality claim.

## 4. Histogram: recorded revenue distribution

![Distribution of recorded revenue](figures/revenue_histogram.png)

The distribution has a long right tail: mean revenue is **1,021.96** while median revenue is **796.65**, and skewness is **1.002**. The previously calculated IQR screen flagged **67** revenue records for review. Outliers were not removed.

## 5. Box plot: revenue by category

![Revenue distribution by category](figures/revenue_by_category_box_plot.png)

Median order revenue is **785.22** for Clothing, **796.49** for Electronics, **802.83** for Home, and **821.64** for Beauty. The medians are closer together than the category revenue totals, which are also affected by order counts. All categories show upper-tail values; this plot does not establish category profitability.

## 6. Scatter plot: delivery days and customer rating

![Delivery days versus customer rating](figures/delivery_rating_scatter.png)

Ratings span the observed 1-to-5 range across delivery durations. Pearson correlation is **-0.018**, a near-zero linear association in these records. The scatter does not establish whether delivery affects satisfaction; other possible influences are not captured.

## 7. Heatmap: correlations among numeric measures

![Pearson correlation heatmap](figures/correlation_heatmap.png)

Recorded revenue has positive Pearson correlations with unit price (**0.68**) and quantity (**0.62**), and a weak negative correlation with discount (**-0.14**). Delivery days and rating have near-zero correlations with revenue (**0.01** each). Correlation is descriptive and does not verify the revenue formula or establish causality.

## 8. Distribution plot: customer ratings

![Empirical cumulative distribution of customer ratings](figures/customer_rating_distribution.png)

The empirical cumulative distribution reaches its midpoint at rating **3.0**; the mean rating is **2.974**. A total of **1,344** records (26.88%) have ratings at or below 2.0, while **1,269** (25.38%) are at or above 4.0. The rating scale is treated as 1–5 based on the observed values; its formal definition is not supplied.

## Reproducibility

From the project root, run:

```powershell
python -m backend.data_visualization
```

The script writes all eight PNG files to `reports/figures/`. Each chart includes a descriptive title, labels where applicable, and a legend or equivalent key (pie-slice labels and heatmap colorbar). Interpretations above are tied to the calculations reported in `data_analysis_report.md`.
