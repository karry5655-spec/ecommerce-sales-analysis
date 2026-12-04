# -*- coding: utf-8 -*-
"""
data_cleaning.py
================
数据清洗流水线：将 UCI Online Retail 原始数据清洗为可供 SQL 导入与分析的数据集。

清洗策略（可复现、可追溯，每一步都打印真实统计）：

1. 类型规范化
   - StockCode：Excel 中部分为数字（如 71053）、部分为文本（如 85123A），统一转为字符串。
   - CustomerID：统一转为字符串（缺失保持 NaN）。
   - 所有文本字段去除首尾空白。
2. 移除完全重复的行（8 个字段完全一致，属数据编译时的重复录入）。
3. 移除无商品描述的行（Description 为空，无法识别商品）。
4. 移除非商品/行政性记录（邮费、手续费、手工调整、折扣、样品、坏账、佣金等）。
   这些记录的 StockCode 不是真实商品编码，会污染销售/商品分析。
5. 保留取消订单（InvoiceNo 以 C 开头）与退货（Quantity < 0），交由 SQL/Python 分析时过滤，
   以便后续做退货率、冲销等分析。

输出：data/processed/online_retail_clean.csv（仅保留原始 8 个字段，统一类型与取值）。
"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from data_loader import load_raw_data, PROCESSED_DIR

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 非商品/行政性 StockCode：邮费、手续费、手工调整、折扣、样品、坏账、佣金
# 依据：这些编码对应的 Description 分别为 POSTAGE / DOTCOM POSTAGE / Manual /
#       AMAZON FEE / Adjust bad debt / Discount / SAMPLES / CRUK Commission。
# 注意：PADS、DCGSSBOY、DCGSSGIRL 虽为纯字母编码，但对应真实商品（垫子、派对袋），保留。
# ---------------------------------------------------------------------------
NON_PRODUCT_STOCK_CODES = {
    "POST",       # 邮费
    "DOT",        # 网店邮费
    "M",          # 手工调整（含小写 m 变体）
    "S",          # 样品
    "D",          # 折扣
    "AMAZONFEE",  # 亚马逊费用
    "B",          # 坏账调整
    "CRUK",       # 慈善佣金
}

CLEAN_FILE_NAME = "online_retail_clean.csv"


def normalize_stock_code(value) -> str:
    """把 StockCode 统一成字符串：数字编码 int -> str（如 71053 -> '71053'），并统一为大写。

    StockCode 为大小写不敏感的商品编码（如 '15056bl' 与 '15056BL' 是同一商品），
    统一大写可避免重复计数，并与 MySQL utf8mb4_unicode_ci 排序规则保持一致。
    """
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    return str(value).strip().upper()


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """对原始数据执行清洗，返回清洗后的 DataFrame。"""
    df = raw.copy()

    n0 = len(df)

    # 1. 类型与文本规范化
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].map(normalize_stock_code)
    df["Description"] = df["Description"].astype("string").str.strip()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    df["CustomerID"] = df["CustomerID"].astype("string").str.strip()
    df["Country"] = df["Country"].astype(str).str.strip()

    # 2. 移除完全重复的行（8 个字段完全一致，属数据编译时的重复录入）
    n_dup = int(df.duplicated().sum())
    df = df.drop_duplicates()
    logger.info("移除完全重复的行：%d 行", n_dup)

    # 3. 移除无商品描述的行
    n_missing_desc = int(df["Description"].isna().sum())
    df = df.dropna(subset=["Description"])
    logger.info("移除缺少 Description 的行：%d 行", n_missing_desc)

    # 4. 移除非商品/行政性记录
    n_non_product = int(df["StockCode"].isin(NON_PRODUCT_STOCK_CODES).sum())
    df = df[~df["StockCode"].isin(NON_PRODUCT_STOCK_CODES)]
    logger.info("移除非商品/行政性 StockCode：%d 行", n_non_product)

    # 5. 统一列顺序（与原始 schema 一致，仅 8 个字段）
    columns = [
        "InvoiceNo",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "UnitPrice",
        "CustomerID",
        "Country",
    ]
    df = df[columns]

    n1 = len(df)
    logger.info("清洗完成：%d -> %d 行（移除 %d 行，%.2f%%）",
                n0, n1, n0 - n1, (n0 - n1) / n0 * 100)

    return df


def save_clean(df: pd.DataFrame, file_name: str = CLEAN_FILE_NAME) -> Path:
    """保存清洗结果到 data/processed/，返回输出文件路径。"""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out = PROCESSED_DIR / file_name
    # 日期统一为 'YYYY-MM-DD HH:MM:SS'，便于 SQL 导入
    df["InvoiceDate"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df.to_csv(out, index=False, encoding="utf-8")
    logger.info("已写出清洗数据：%s（%d 行）", out, len(df))
    return out


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """打印清洗后数据的质量概况，供数据理解阶段回填。"""
    cancel = df["InvoiceNo"].str.startswith("C", na=False)
    neg_qty = df["Quantity"] < 0
    zero_price = df["UnitPrice"] == 0
    neg_price = df["UnitPrice"] < 0
    missing_cid = df["CustomerID"].isna()

    summary = {
        "行数": len(df),
        "订单数(去重InvoiceNo)": df["InvoiceNo"].nunique(),
        "商品数(去重StockCode)": df["StockCode"].nunique(),
        "客户数(去重CustomerID,非空)": df.loc[~missing_cid, "CustomerID"].nunique(),
        "国家/地区数": df["Country"].nunique(),
        "日期范围起": df["InvoiceDate"].min(),
        "日期范围止": df["InvoiceDate"].max(),
        "取消订单行数(C开头)": int(cancel.sum()),
        "退货行数(Quantity<0)": int(neg_qty.sum()),
        "零单价行数": int(zero_price.sum()),
        "负单价行数": int(neg_price.sum()),
        "CustomerID缺失行数": int(missing_cid.sum()),
        "CustomerID缺失占比": f"{missing_cid.mean()*100:.2f}%",
    }
    return pd.DataFrame(summary.items(), columns=["指标", "值"])


def main() -> None:
    raw = load_raw_data()
    df = clean(raw)
    save_clean(df)
    print("\n========== 清洗后数据概况 ==========")
    print(summarize(df).to_string(index=False))


if __name__ == "__main__":
    main()
