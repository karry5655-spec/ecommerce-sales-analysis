-- ============================================================
-- 07_time_analysis.sql
-- 时间分析：月度趋势、星期分布、小时分布、增长表现
-- 口径：有效销售（v_valid_sales）
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. 月度营收与订单趋势
-- ------------------------------------------------------------
SELECT
    DATE_FORMAT(invoice_date, '%Y-%m')                              AS month,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    COUNT(DISTINCT invoice_no)                                      AS orders,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS aov
FROM v_valid_sales
GROUP BY month
ORDER BY month;

-- ------------------------------------------------------------
-- 2. 月度环比增长（营收）
-- ------------------------------------------------------------
WITH monthly AS (
    SELECT
        DATE_FORMAT(invoice_date, '%Y-%m') AS month,
        SUM(revenue)                       AS revenue
    FROM v_valid_sales
    GROUP BY month
)
SELECT
    month,
    ROUND(revenue, 2)                                                 AS revenue,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) * 100.0
          / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2)         AS mom_growth_pct
FROM monthly
ORDER BY month;

-- ------------------------------------------------------------
-- 3. 星期分布（1=周日 … 7=周六）
-- ------------------------------------------------------------
SELECT
    DAYOFWEEK(invoice_date)                                         AS dow,
    DAYNAME(invoice_date)                                           AS day_name,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    COUNT(DISTINCT invoice_no)                                      AS orders
FROM v_valid_sales
GROUP BY dow, day_name
ORDER BY dow;

-- ------------------------------------------------------------
-- 4. 小时分布
-- ------------------------------------------------------------
SELECT
    HOUR(invoice_date)                                              AS hour_of_day,
    COUNT(DISTINCT invoice_no)                                      AS orders,
    ROUND(SUM(revenue), 2)                                          AS revenue
FROM v_valid_sales
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- ------------------------------------------------------------
-- 5. 2010-12 vs 2011-12 关键日期对比（前 9 天，对齐口径）
-- ------------------------------------------------------------
SELECT
    DATE_FORMAT(invoice_date, '%m-%d')                              AS mmdd,
    ROUND(SUM(CASE WHEN YEAR(invoice_date) = 2010 THEN revenue END), 2) AS revenue_2010,
    ROUND(SUM(CASE WHEN YEAR(invoice_date) = 2011 THEN revenue END), 2) AS revenue_2011
FROM v_valid_sales
WHERE MONTH(invoice_date) = 12 AND DAY(invoice_date) <= 9
GROUP BY mmdd
ORDER BY mmdd;
