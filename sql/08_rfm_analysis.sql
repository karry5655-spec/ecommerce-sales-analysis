-- ============================================================
-- 08_rfm_analysis.sql
-- 客户 RFM 分析：Recency / Frequency / Monetary 打分与 8 类客户分层
-- 口径：有效销售（v_valid_sales）+ 已知 CustomerID；分析截止日 2011-12-09
-- 打分：R/F/M 各用 NTILE(4) 分四等分（1-4 分），与 src/rfm_analysis.py 一致
-- ============================================================

USE ecommerce_analysis;

-- ------------------------------------------------------------
-- 1. R/F/M 基础值 + 打分 + 分层
-- ------------------------------------------------------------
WITH base AS (
    SELECT
        customer_id,
        DATEDIFF(DATE('2011-12-09'), MAX(invoice_date)) AS recency,
        COUNT(DISTINCT invoice_no)                             AS frequency,
        ROUND(SUM(revenue), 2)                                 AS monetary
    FROM v_valid_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),
scored AS (
    SELECT
        customer_id, recency, frequency, monetary,
        NTILE(4) OVER (ORDER BY recency DESC, customer_id) AS r_score,  -- 越近（天数越小）分越高
        NTILE(4) OVER (ORDER BY frequency, customer_id)     AS f_score,  -- 越频繁分越高
        NTILE(4) OVER (ORDER BY monetary, customer_id)      AS m_score   -- 金额越高分越高
    FROM base
),
segmented AS (
    SELECT
        customer_id, recency, frequency, monetary, r_score, f_score, m_score,
        CASE
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN '重要价值客户'
            WHEN r_score <  3 AND f_score >= 3 AND m_score >= 3 THEN '重要保持客户'
            WHEN r_score >= 3 AND f_score <  3 AND m_score >= 3 THEN '重要发展客户'
            WHEN r_score <  3 AND f_score <  3 AND m_score >= 3 THEN '重要挽留客户'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score <  3 THEN '一般价值客户'
            WHEN r_score <  3 AND f_score >= 3 AND m_score <  3 THEN '一般保持客户'
            WHEN r_score >= 3 AND f_score <  3 AND m_score <  3 THEN '一般发展客户'
            ELSE '一般挽留客户'
        END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*)                                                        AS customers,
    ROUND(SUM(monetary), 2)                                         AS revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2)    AS revenue_pct,
    ROUND(AVG(monetary), 2)                                         AS avg_monetary,
    ROUND(AVG(frequency), 2)                                        AS avg_frequency,
    ROUND(AVG(recency), 1)                                          AS avg_recency
FROM segmented
GROUP BY segment
ORDER BY revenue DESC;

-- ------------------------------------------------------------
-- 2. 关键客户名单示例：需要重点挽留的「重要挽留客户」Top 20
--    （高价值但久未购买）
-- ------------------------------------------------------------
WITH base AS (
    SELECT
        customer_id,
        DATEDIFF(DATE('2011-12-09'), MAX(invoice_date)) AS recency,
        COUNT(DISTINCT invoice_no)                             AS frequency,
        ROUND(SUM(revenue), 2)                                 AS monetary
    FROM v_valid_sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),
scored AS (
    SELECT
        customer_id, recency, frequency, monetary,
        NTILE(4) OVER (ORDER BY recency DESC, customer_id) AS r_score,
        NTILE(4) OVER (ORDER BY frequency, customer_id)     AS f_score,
        NTILE(4) OVER (ORDER BY monetary, customer_id)      AS m_score
    FROM base
)
SELECT customer_id, recency, frequency, monetary
FROM scored
WHERE r_score < 3 AND f_score < 3 AND m_score >= 3
ORDER BY monetary DESC
LIMIT 20;
