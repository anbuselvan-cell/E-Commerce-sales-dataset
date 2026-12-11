# Business Questions

These questions define the analysis scope for later milestones. They are questions to investigate, not findings. Any measure involving revenue, discount, or date must first be checked against the source definitions and data quality.

## Sales performance

1. What total revenue is recorded, and how is the `revenue` field defined?
2. How many orders and customers are represented?
3. What is the average order value, and is revenue recorded at order level?
4. How do recorded sales and order volumes change over time?
5. Are there seasonal or other recurring time patterns supported by the date coverage?

## Product and regional performance

6. Which product category has the highest recorded revenue and order volume?
7. Which region has the highest recorded sales and order volume?
8. How do product categories perform within each region?
9. Which product categories or regions show comparatively low recorded performance?

## Customer behavior

10. How frequently do customers purchase, and what does the distribution of orders per customer look like?
11. What share of customers appears once versus more than once in the available records?
12. What purchasing patterns can be described using customer IDs and order dates alone?

## Payment and discounts

13. Which payment method is used most frequently, and how does its revenue compare with other methods?
14. How are recorded discounts distributed across orders and categories?
15. How do discounts relate to order revenue and quantity? Does the dataset support a clear association?

## Delivery and customer ratings

16. What are the typical delivery durations, and how do they vary by region?
17. What is the relationship between delivery days and customer ratings?
18. Do ratings vary across regions, categories, or delivery-duration groups?

## Interpretation guardrails

- Validate the date range before making time-based comparisons, especially for dates beyond the current project date.
- Confirm discount encoding and revenue calculation before interpreting either measure.
- Use “associated with” or “varies with” for observed relationships; do not infer causation.
- No profit, customer demographic, SKU-level, campaign-effect, or real-location questions can be answered from the listed fields alone.
