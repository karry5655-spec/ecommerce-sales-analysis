-- ============================================================
-- 04_sales_analysis.sql
-- 整体销售分析：总营收、订单量、客单价、按国家/月份拆解
-- 口径：有效销售（v_valid_sales）
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. 整体销售表现
-- ------------------------------------------------------------
SELECT
    ROUND(SUM(revenue), 2)                                          AS total_revenue,
    COUNT(DISTINCT invoice_no)                                      AS total_orders,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS avg_order_value,
    SUM(quantity)                                                   AS total_units,
    ROUND(SUM(revenue) / NULLIF(SUM(quantity), 0), 3)               AS avg_unit_price,
    COUNT(DISTINCT customer_id)                                     AS customers,
    COUNT(DISTINCT stock_code)                                      AS products,
    ROUND(SUM(CASE WHEN customer_id IS NOT NULL THEN revenue END)
          / NULLIF(COUNT(DISTINCT customer_id), 0), 2)              AS revenue_per_customer
FROM v_valid_sales;

-- ------------------------------------------------------------
-- 2. 按国家/地区：营收、订单、客单价（Top 15）
-- ------------------------------------------------------------
SELECT
    country,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    COUNT(DISTINCT invoice_no)                                      AS orders,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS aov,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2)      AS revenue_pct
FROM v_valid_sales
GROUP BY country
ORDER BY revenue DESC
LIMIT 15;

-- ------------------------------------------------------------
-- 3. 英国 vs 海外
-- ------------------------------------------------------------
SELECT
    CASE WHEN country = 'United Kingdom' THEN 'United Kingdom' ELSE 'International' END AS market,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    COUNT(DISTINCT invoice_no)                                      AS orders,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2)      AS revenue_pct
FROM v_valid_sales
GROUP BY market
ORDER BY revenue DESC;

-- ------------------------------------------------------------
-- 4. 客单价分布（每张订单金额的分布）
-- ------------------------------------------------------------
SELECT
    MIN(order_rev)                                                  AS min_order_value,
    MAX(order_rev)                                                  AS max_order_value,
    ROUND(AVG(order_rev), 2)                                        AS avg_order_value,
    ROUND(STDDEV(order_rev), 2)                                     AS stddev_order_value
FROM (
    SELECT invoice_no, SUM(revenue) AS order_rev
    FROM v_valid_sales
    GROUP BY invoice_no
) t;

-- ------------------------------------------------------------
-- 5. 客单价分位（用窗口函数 ROW_NUMBER 计算精确分位）
-- ------------------------------------------------------------
WITH orders AS (
    SELECT invoice_no, SUM(revenue) AS order_rev
    FROM v_valid_sales
    GROUP BY invoice_no
),
ranked AS (
    SELECT order_rev,
           ROW_NUMBER() OVER (ORDER BY order_rev) AS rn,
           COUNT(*) OVER ()                        AS n
    FROM orders
)
SELECT
    ROUND(MAX(CASE WHEN rn = CEIL(n * 0.25) THEN order_rev END), 2) AS p25,
    ROUND(MAX(CASE WHEN rn = CEIL(n * 0.50) THEN order_rev END), 2) AS p50_median,
    ROUND(MAX(CASE WHEN rn = CEIL(n * 0.75) THEN order_rev END), 2) AS p75,
    ROUND(MAX(CASE WHEN rn = CEIL(n * 0.90) THEN order_rev END), 2) AS p90,
    ROUND(MAX(CASE WHEN rn = CEIL(n * 0.95) THEN order_rev END), 2) AS p95,
    ROUND(MAX(CASE WHEN rn = CEIL(n * 0.99) THEN order_rev END), 2) AS p99
FROM ranked;
