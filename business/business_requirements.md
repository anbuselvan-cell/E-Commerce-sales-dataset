# Business Requirements Document

## 1. Purpose

Define the business need, users, scope, and expected outcomes for an e-commerce sales analysis using the supplied dataset. This document covers Milestone 1 (Business Understanding) only; it does not report analytical findings.

## 2. Business context

- **Domain:** Generic e-commerce; no company or market is specified.
- **Currency:** Not provided. Monetary values must be described as unspecified currency units unless a trusted source confirms the currency.
- **Primary stakeholders:** Sales leadership, marketing, and operations.
- **Priority:** Balanced coverage across sales, products, customers, and delivery.

## 3. Dataset-informed context

The supplied file is `dataset/ecommerce_sales_analytics_5000.csv`. Initial inspection found 5,000 records and 12 columns, with no blank fields or exact duplicate rows. Each row has a distinct `order_id` in this initial check; there are 989 distinct `customer_id` values.

| Field | Business interpretation |
|---|---|
| `order_id` | Order identifier |
| `order_date` | Order date |
| `customer_id` | Customer identifier |
| `product_category` | Product category |
| `region` | Broad region label |
| `quantity` | Units in the order |
| `unit_price` | Unit price, currency unspecified |
| `discount` | Discount value or rate; encoding must be validated |
| `payment_method` | Payment method |
| `delivery_days` | Delivery duration in days |
| `customer_rating` | Customer rating |
| `revenue` | Supplied revenue amount; calculation and currency must be validated |

Observed categories are Beauty, Clothing, Electronics, and Home; regions are East, North, South, and West; payment methods are COD, Card, and Wallet. The parsed order dates range from 2022-01-01 to 2035-09-09. Since some dates are later than the current project date, their meaning must be checked before interpreting time-based results.

## 4. Business problem and opportunity

Stakeholders need a consistent, evidence-based view of sales, category and regional performance, customer purchasing activity, payment mix, discounting, and delivery experience. The analysis should make it easier to identify patterns and areas that warrant investigation, without presenting correlations or descriptive trends as proof of causation.

The source does not identify a company, currency, specific geography, product SKUs, customer demographics, costs, returns, inventory, or marketing campaign spend. Conclusions and recommendations must respect those limits.

## 5. Business objectives

1. Establish a trustworthy description of the supplied sales data and its limitations.
2. Measure overall revenue, order volume, customer count, average order value, and customer rating using clearly documented definitions.
3. Compare sales and revenue across available categories, regions, payment methods, and time periods.
4. Describe customer purchasing patterns using the available customer and order identifiers.
5. Examine how recorded discounts and delivery durations relate to revenue and customer ratings.
6. Translate validated analysis into practical, appropriately qualified recommendations for sales, marketing, and operations.

## 6. Stakeholders and information needs

| Stakeholder | Information need |
|---|---|
| Sales leadership | Overall sales performance and changes over time; areas of relative strength or weakness |
| Marketing | Customer activity, category mix, payment preferences, and observed discount patterns |
| Operations | Regional order activity, delivery duration, and its relationship with customer ratings |

These are intended users for the analysis, not confirmed representatives of a specific organization.

## 7. Business requirements

| ID | Requirement | Priority |
|---|---|---|
| BR-01 | Use the supplied dataset as the source for analysis and document its structure, coverage, and quality limitations. | Must |
| BR-02 | Report the requested business measures with explicit definitions and reproducible calculations. | Must |
| BR-03 | Compare performance by the available date, category, region, customer, and payment dimensions where supported by the data. | Must |
| BR-04 | Analyze discount, delivery duration, and ratings without claiming causation from association alone. | Must |
| BR-05 | Ensure all findings and recommendations are traceable to observed data and disclose relevant limitations. | Must |
| BR-06 | Treat currency as unspecified until verified; do not imply a currency symbol or market. | Must |
| BR-07 | Investigate the future-dated portion of `order_date` before drawing time-based conclusions. | Must |
| BR-08 | Keep subsequent technical implementation and dashboard work separate from this business-understanding milestone. | Must |

## 8. Scope

### In scope

- Business framing, stakeholders, objectives, business questions, and expected outcomes.
- Analysis of fields present in the supplied dataset.
- Descriptive and relationship-based analysis of sales, customers, categories, regions, payment methods, discounts, delivery, ratings, and dates.

### Out of scope for this milestone

- Data cleaning or transformation, statistical calculations, charts, and findings.
- Dashboard, API, backend, and notebook implementation.
- Profitability, inventory, returns, customer demographics, campaign attribution, or geographic interpretation beyond the supplied labels.
- Setting targets or making causal claims not supported by the data.

## 9. Expected outcomes

- A documented understanding of business needs and data-supported questions.
- Validated, reproducible measures and analysis in later milestones.
- Evidence-based findings and recommendations, with limitations clearly stated.
- A later interactive dashboard and technical documentation, subject to approval at each milestone.

## 10. Success criteria

Milestone 1 is complete when the business problem, objectives, stakeholders, requirements, scope, dataset caveats, and business questions are documented. At project completion, analysis should answer the in-scope questions using actual dataset values, and every reported metric should have a defined calculation and traceable evidence.
