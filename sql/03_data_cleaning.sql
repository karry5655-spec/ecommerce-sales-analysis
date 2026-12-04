-- ============================================================
-- 03_data_cleaning.sql
-- SQL 数据清洗：量化各清洗规则的影响，并建立「有效销售」视图
-- 说明：实际清洗在 src/data_cleaning.py 中完成（已移除无描述行与非商品编码）。
--       本脚本在 SQL 侧进一步界定「有效销售」口径，供后续分析复用。
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. 各清洗规则影响行数（口径界定）
--    有效销售 = 数量>0 且 单价>0 且 非取消订单
-- ------------------------------------------------------------
SELECT
    COUNT(*)                                                          AS total_rows,
    SUM(invoice_no LIKE 'C%')                                         AS cancelled_rows,
    SUM(quantity < 0)                                                 AS return_rows,
    SUM(quantity <= 0)                                                AS qty_le_zero_rows,
    SUM(unit_price <= 0)                                              AS price_le_zero_rows,
    SUM(quantity > 0 AND unit_price > 0 AND invoice_no NOT LIKE 'C%') AS valid_sales_rows
FROM transactions;

-- ------------------------------------------------------------
-- 2. 有效销售视图（后续 04~07 复用）
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW v_valid_sales AS
SELECT
    id,
    invoice_no,
    stock_code,
    description,
    quantity,
    invoice_date,
    unit_price,
    quantity * unit_price AS revenue,
    customer_id,
    country
FROM transactions
WHERE quantity > 0
  AND unit_price > 0
  AND invoice_no NOT LIKE 'C%';

-- ------------------------------------------------------------
-- 3. 退货与冲销口径（反向交易，供退货率分析）
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW v_returns AS
SELECT *
FROM transactions
WHERE quantity < 0 OR invoice_no LIKE 'C%';

-- 验证视图
SELECT COUNT(*) AS valid_sales_rows FROM v_valid_sales;
SELECT COUNT(*) AS return_rows FROM v_returns;
