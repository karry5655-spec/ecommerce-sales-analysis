-- ============================================================
-- 01_database_setup.sql
-- 数据库搭建：创建 ecommerce_analysis 数据库与交易明细表
-- 目标数据库：MySQL 9.x
-- 执行方式：mysql -u root -p < 01_database_setup.sql
-- ============================================================

-- 1. 建库（若不存在）
--    utf8mb4 支持完整 Unicode（商品描述含欧元符号、多语言字符等）
CREATE DATABASE IF NOT EXISTS ecommerce_analysis
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE ecommerce_analysis;

-- 2. 建表：transactions（交易明细表）
--    表结构对应 UCI Online Retail 数据集的 8 个字段，
--    额外增加自增主键 id，避免 (invoice_no, stock_code) 在退货场景下不唯一。
DROP TABLE IF EXISTS transactions;

CREATE TABLE transactions (
    id            INT UNSIGNED  NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    invoice_no    VARCHAR(20)   NOT NULL                COMMENT '订单编号（C 开头为取消订单）',
    stock_code    VARCHAR(20)   NOT NULL                COMMENT '商品编号',
    description   VARCHAR(255)  NULL                    COMMENT '商品描述',
    quantity      INT           NOT NULL                COMMENT '购买数量（负数=退货）',
    invoice_date  DATETIME      NOT NULL                COMMENT '订单日期时间',
    unit_price    DECIMAL(10,3) NOT NULL                COMMENT '商品单价（英镑）',
    customer_id   VARCHAR(20)   NULL                    COMMENT '客户编号（可空）',
    country       VARCHAR(50)   NOT NULL                COMMENT '国家/地区',
    PRIMARY KEY (id),
    KEY idx_invoice_no   (invoice_no),
    KEY idx_customer_id  (customer_id),
    KEY idx_stock_code   (stock_code),
    KEY idx_invoice_date (invoice_date),
    KEY idx_country      (country)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci
  COMMENT = '在线零售交易明细表（UCI Online Retail）';

-- 3. 校验：查看表结构
DESCRIBE transactions;
