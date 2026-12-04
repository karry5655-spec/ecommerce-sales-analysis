-- ============================================================
-- 05_product_analysis.sql
-- 商品分析：热销商品、贡献度、价格带分布、头部集中度
-- 口径：有效销售（v_valid_sales）
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. 营收 Top 10 商品
-- ------------------------------------------------------------
SELECT
    stock_code,
    MAX(description)                                                AS description,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    SUM(quantity)                                                   AS units,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2)      AS revenue_pct
FROM v_valid_sales
GROUP BY stock_code
ORDER BY revenue DESC
LIMIT 10;

-- ------------------------------------------------------------
-- 2. 销量 Top 10 商品
-- ------------------------------------------------------------
SELECT
    stock_code,
    MAX(description)                                                AS description,
    SUM(quantity)                                                   AS units,
    COUNT(DISTINCT invoice_no)                                      AS orders
FROM v_valid_sales
GROUP BY stock_code
ORDER BY units DESC
LIMIT 10;

-- ------------------------------------------------------------
-- 3. 尾部贡献：营收最低的 5 个商品（有销售的）
-- ------------------------------------------------------------
SELECT
    stock_code,
    MAX(description)                                                AS description,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    SUM(quantity)                                                   AS units
FROM v_valid_sales
GROUP BY stock_code
ORDER BY revenue ASC
LIMIT 5;

-- ------------------------------------------------------------
-- 4. 价格带分布（按单价区间聚合）
-- ------------------------------------------------------------
SELECT
    CASE
        WHEN unit_price <= 1   THEN '0-1'
        WHEN unit_price <= 5   THEN '1-5'
        WHEN unit_price <= 10  THEN '5-10'
        WHEN unit_price <= 20  THEN '10-20'
        WHEN unit_price <= 50  THEN '20-50'
        ELSE '>50'
    END                                                             AS price_band,
    COUNT(*)                                                        AS rows_cnt,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2)      AS revenue_pct
FROM v_valid_sales
GROUP BY price_band
ORDER BY MIN(unit_price);

-- ------------------------------------------------------------
-- 5. 头部集中度（Top N 商品贡献了多少营收）
-- ------------------------------------------------------------
WITH ranked AS (
    SELECT
        stock_code,
        SUM(revenue) AS revenue,
        ROW_NUMBER() OVER (ORDER BY SUM(revenue) DESC) AS rn,
        COUNT(*) OVER () AS total_products
    FROM v_valid_sales
    GROUP BY stock_code
)
SELECT
    'Top 1%'   AS cohort,
    ROUND(SUM(CASE WHEN rn <= GREATEST(1, FLOOR(total_products * 0.01)) THEN revenue END) * 100.0 / SUM(revenue), 2) AS revenue_pct
FROM ranked
UNION ALL
SELECT
    'Top 5%',
    ROUND(SUM(CASE WHEN rn <= GREATEST(1, FLOOR(total_products * 0.05)) THEN revenue END) * 100.0 / SUM(revenue), 2)
FROM ranked
UNION ALL
SELECT
    'Top 10%',
    ROUND(SUM(CASE WHEN rn <= GREATEST(1, FLOOR(total_products * 0.10)) THEN revenue END) * 100.0 / SUM(revenue), 2)
FROM ranked
UNION ALL
SELECT
    'Top 20%',
    ROUND(SUM(CASE WHEN rn <= GREATEST(1, FLOOR(total_products * 0.20)) THEN revenue END) * 100.0 / SUM(revenue), 2)
FROM ranked;
