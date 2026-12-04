-- ============================================================
-- 06_customer_analysis.sql
-- 客户分析：客单价与消费分布、复购率、RFM 分层、Top 客户
-- 口径：有效销售 + 已知 CustomerID（非空）
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. 客户消费概览
-- ------------------------------------------------------------
SELECT
    COUNT(DISTINCT customer_id)                                     AS customers,
    ROUND(SUM(revenue), 2)                                          AS total_revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT customer_id), 2)            AS revenue_per_customer,
    COUNT(DISTINCT invoice_no) / COUNT(DISTINCT customer_id)        AS orders_per_customer
FROM v_valid_sales
WHERE customer_id IS NOT NULL;

-- ------------------------------------------------------------
-- 2. 客户消费金额分布（每客户累计消费）
-- ------------------------------------------------------------
SELECT
    CASE
        WHEN cust_rev < 100   THEN '0-100'
        WHEN cust_rev < 500   THEN '100-500'
        WHEN cust_rev < 1000  THEN '500-1000'
        WHEN cust_rev < 5000  THEN '1000-5000'
        WHEN cust_rev < 10000 THEN '5000-10000'
        ELSE '>10000'
    END                                                             AS spend_band,
    COUNT(*)                                                        AS customers,
    ROUND(SUM(cust_rev), 2)                                         AS revenue
FROM (
    SELECT customer_id, SUM(revenue) AS cust_rev
    FROM v_valid_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
) c
GROUP BY spend_band
ORDER BY MIN(cust_rev);

-- ------------------------------------------------------------
-- 3. 复购率：购买 2 次及以上的客户占比
-- ------------------------------------------------------------
SELECT
    SUM(purchase_count = 1)                                         AS one_time_customers,
    SUM(purchase_count > 1)                                         AS repeat_customers,
    ROUND(SUM(purchase_count > 1) * 100.0 / COUNT(*), 2)            AS repeat_rate_pct
FROM (
    SELECT customer_id, COUNT(DISTINCT invoice_no) AS purchase_count
    FROM v_valid_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
) c;

-- ------------------------------------------------------------
-- 4. 购买频次分布
-- ------------------------------------------------------------
SELECT
    purchase_count                                                  AS orders_bucket,
    COUNT(*)                                                        AS customers
FROM (
    SELECT customer_id, COUNT(DISTINCT invoice_no) AS purchase_count
    FROM v_valid_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
) c
GROUP BY purchase_count
ORDER BY purchase_count;

-- ------------------------------------------------------------
-- 5. RFM 分层（以 2011-12-09 为分析截止日）
-- ------------------------------------------------------------
SELECT
    customer_id,
    DATEDIFF('2011-12-09', MAX(invoice_date))                       AS recency_days,
    COUNT(DISTINCT invoice_no)                                      AS frequency,
    ROUND(SUM(revenue), 2)                                          AS monetary
FROM v_valid_sales
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY monetary DESC
LIMIT 20;

-- ------------------------------------------------------------
-- 6. RFM 分层汇总（R/F/M 各按中位数分高/低）
-- ------------------------------------------------------------
WITH rfm AS (
    SELECT
        customer_id,
        DATEDIFF('2011-12-09', MAX(invoice_date)) AS recency,
        COUNT(DISTINCT invoice_no)                 AS frequency,
        ROUND(SUM(revenue), 2)                     AS monetary
    FROM v_valid_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN recency <= (SELECT AVG(recency) FROM rfm) THEN 'R_高(近期活跃)'
        ELSE 'R_低(久未购买)'
    END AS recency_group,
    COUNT(*) AS customers,
    ROUND(AVG(monetary), 2) AS avg_monetary
FROM rfm
GROUP BY recency_group;

-- ------------------------------------------------------------
-- 7. Top 10 客户（按累计消费）
-- ------------------------------------------------------------
SELECT
    customer_id,
    COUNT(DISTINCT invoice_no)                                      AS orders,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2)      AS revenue_pct
FROM v_valid_sales
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY revenue DESC
LIMIT 10;
