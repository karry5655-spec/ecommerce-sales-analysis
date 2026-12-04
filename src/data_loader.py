# -*- coding: utf-8 -*-
"""
data_loader.py
==============
数据加载模块：负责读取 UCI Online Retail 原始 Excel 数据。

设计原则：
1. 只读取原始数据，不做任何修改（原始文件只读）。
2. 提供统一的加载入口，供 Notebook 与清洗流水线复用。
3. 保留原始列名与数据，不做隐式类型转换（清洗在 data_cleaning.py 中统一进行）。
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# 路径配置：项目根目录 / data / raw
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# 原始文件名（与 UCI 官方一致，请勿改名）
RAW_FILE_NAME = "Online Retail.xlsx"

# 原始数据字段（与官方 schema 一致）
RAW_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def get_raw_file_path() -> Path:
    """返回原始 Excel 文件的绝对路径（若不存在会报错提示）。"""
    path = RAW_DIR / RAW_FILE_NAME
    if not path.exists():
        raise FileNotFoundError(
            f"未找到原始数据文件：{path}\n"
            "请按 data/README.md 的说明，从 UCI 下载 Online Retail.xlsx 并放入 data/raw/ 目录。"
        )
    return path


def load_raw_data(file_path: str | Path | None = None) -> pd.DataFrame:
    """
    读取原始 Excel 数据。

    Parameters
    ----------
    file_path : str | Path | None
        原始数据文件路径；默认使用 data/raw/Online Retail.xlsx。

    Returns
    -------
    pd.DataFrame
        原始数据 DataFrame，保留原始列名与值，不做清洗。
    """
    if file_path is None:
        file_path = get_raw_file_path()

    df = pd.read_excel(file_path, dtype={"CustomerID": "str"})

    # 规范化：去除列名首尾空白，保留内容不变
    df.columns = [str(c).strip() for c in df.columns]

    return df


if __name__ == "__main__":
    # 快速自检：加载并打印基本信息（不修改数据）
    df = load_raw_data()
    print(f"原始数据形状：{df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"字段列表：{list(df.columns)}")
    print(df.head())
