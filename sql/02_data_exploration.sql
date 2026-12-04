-- ============================================================
-- 02_data_exploration.sql
-- 数据探索：数据概览、字段分布、缺失与异常情况
-- 前置：已导入清洗后数据（transactions 表，537,729 行）
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. 整体概览
-- ------------------------------------------------------------
SELECT
    COUNT(*)                                                        AS total_rows,
    COUNT(DISTINCT invoice_no)                                      AS invoices,
    COUNT(DISTINCT stock_code)                                      AS products,
    COUNT(DISTINCT customer_id)                                     AS customers,
    COUNT(DISTINCT country)                                         AS countries,
    MIN(invoice_date)                                               AS min_date,
    MAX(invoice_date)                                               AS max_date
FROM transactions;

-- ------------------------------------------------------------
-- 2. 缺失值统计
-- ------------------------------------------------------------
SELECT
    SUM(description IS NULL OR description = '')                    AS missing_description,
    SUM(customer_id IS NULL OR customer_id = '')                    AS missing_customer_id,
    ROUND(SUM(customer_id IS NULL OR customer_id = '') / COUNT(*) * 100, 2) AS missing_customer_pct
FROM transactions;

-- ------------------------------------------------------------
-- 3. 数量（Quantity）分布
-- ------------------------------------------------------------
SELECT
    MIN(quantity)                                                   AS min_qty,
    MAX(quantity)                                                   AS max_qty,
    ROUND(AVG(quantity), 2)                                         AS avg_qty,
    SUM(quantity < 0)                                               AS negative_qty_rows,
    SUM(quantity = 0)                                               AS zero_qty_rows
FROM transactions;

-- ------------------------------------------------------------
-- 4. 单价（UnitPrice）分布
-- ------------------------------------------------------------
SELECT
    MIN(unit_price)                                                 AS min_price,
    MAX(unit_price)                                                 AS max_price,
    ROUND(AVG(unit_price), 2)                                       AS avg_price,
    SUM(unit_price < 0)                                             AS negative_price_rows,
    SUM(unit_price = 0)                                             AS zero_price_rows
FROM transactions;

-- ------------------------------------------------------------
-- 5. 取消订单（InvoiceNo 以 C 开头）
-- ------------------------------------------------------------
SELECT
    SUM(invoice_no LIKE 'C%')                                       AS cancel_rows,
    COUNT(DISTINCT CASE WHEN invoice_no LIKE 'C%' THEN invoice_no END) AS cancel_invoices,
    SUM(invoice_no LIKE 'C%' AND quantity >= 0)                     AS cancel_with_nonneg_qty
FROM transactions;

-- ------------------------------------------------------------
-- 6. 国家/地区分布（Top 10）
-- ------------------------------------------------------------
SELECT
    country,
    COUNT(*)                                                        AS rows_cnt,
    COUNT(DISTINCT invoice_no)                                      AS invoices
FROM transactions
GROUP BY country
ORDER BY rows_cnt DESC
LIMIT 10;

-- ------------------------------------------------------------
-- 7. 商品（StockCode）行数 Top 10
-- ------------------------------------------------------------
SELECT
    stock_code,
    MAX(description)                                                AS description,
    COUNT(*)                                                        AS rows_cnt
FROM transactions
GROUP BY stock_code
ORDER BY rows_cnt DESC
LIMIT 10;
