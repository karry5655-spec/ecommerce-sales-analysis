# -*- coding: utf-8 -*-
"""
db_import.py
============
将 data/processed/online_retail_clean.csv 导入 MySQL 的 transactions 表。

前置：已执行 sql/01_database_setup.sql 建库建表。
"""

from __future__ import annotations

import sys

import pandas as pd

from data_loader import PROCESSED_DIR
from db import get_engine

# CSV 列名 -> 数据库列名
COLUMN_MAP = {
    "InvoiceNo": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "UnitPrice": "unit_price",
    "CustomerID": "customer_id",
    "Country": "country",
}


def main() -> None:
    csv_path = PROCESSED_DIR / "online_retail_clean.csv"
    if not csv_path.exists():
        sys.exit(f"未找到清洗数据：{csv_path}\n请先运行 src/data_cleaning.py")

    df = pd.read_csv(csv_path, dtype={"CustomerID": "str"})
    df = df.rename(columns=COLUMN_MAP)
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    # 缺失 CustomerID 保持 NaN，导入时为 NULL
    engine = get_engine()
    with engine.begin() as conn:
        # 幂等：清空旧数据再导入，避免重复
        conn.exec_driver_sql("TRUNCATE TABLE transactions")
    print(f"开始导入 {len(df)} 行 ...")

    df.to_sql(
        "transactions",
        engine,
        if_exists="append",
        index=False,
        chunksize=20000,
        method="multi",
    )

    with engine.connect() as conn:
        n = conn.exec_driver_sql("SELECT COUNT(*) FROM transactions").scalar()
        print(f"导入完成，transactions 表现有 {n} 行")


if __name__ == "__main__":
    main()
