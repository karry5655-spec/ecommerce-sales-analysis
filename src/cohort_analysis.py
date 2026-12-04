# -*- coding: utf-8 -*-
"""
cohort_analysis.py
==================
客户留存 cohort 分析：按月将客户按「首单月份」分组，追踪其在后续月份的复购留存率，
输出留存矩阵（热力图）与关键留存指标。

口径：有效销售（Quantity>0 且 UnitPrice>0 且非取消订单）+ 已知 CustomerID。
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import load_clean, valid_sales, save_fig, BLUE, INK, SECONDARY


def build_cohort(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """构建留存矩阵：行=首单月份(cohort)，列=距离首单的第 N 个月(period)。"""
    vs = valid_sales(df).dropna(subset=["CustomerID"])
    orders = vs[["CustomerID", "InvoiceNo", "InvoiceDate"]].drop_duplicates(subset=["CustomerID", "InvoiceNo"])
    orders["order_month"] = orders["InvoiceDate"].dt.to_period("M").dt.to_timestamp()

    first = orders.groupby("CustomerID")["order_month"].min().rename("cohort")
    orders = orders.merge(first, on="CustomerID")

    orders["period"] = (
        (orders["order_month"].dt.year - orders["cohort"].dt.year) * 12
        + (orders["order_month"].dt.month - orders["cohort"].dt.month)
    )

    cohort_size = orders.groupby("cohort")["CustomerID"].nunique()
    active = orders.groupby(["cohort", "period"])["CustomerID"].nunique().unstack(fill_value=0)
    retention = active.div(cohort_size, axis=0)
    return retention, cohort_size


def chart_cohort(retention: pd.DataFrame) -> None:
    """留存热力图：颜色越深留存越高。"""
    # 只保留前 12 个月（观察窗）
    r = retention.iloc[:, :12]
    fig, ax = plt.subplots(figsize=(10, 6))
    im = ax.imshow(r.values, cmap="Blues", aspect="auto", vmin=0, vmax=1)
    ax.set_xticks(range(r.shape[1]))
    ax.set_xticklabels([f"M{i}" for i in range(r.shape[1])], fontsize=9)
    ax.set_yticks(range(r.shape[0]))
    ax.set_yticklabels([t.strftime("%Y-%m") for t in r.index], fontsize=9)
    ax.set_xlabel("距离首单的月份（M0 = 首单当月）")
    ax.set_ylabel("首单月份（cohort）")
    ax.set_title("客户月度留存矩阵（cohort retention）", fontsize=13, pad=12)
    # 单元格标注数值（只标非零，避免过密）
    for i in range(r.shape[0]):
        for j in range(r.shape[1]):
            v = r.values[i, j]
            if v > 0 and r.shape[1] <= 8 or (v > 0 and j % 2 == 0):
                ax.text(j, i, f"{v*100:.0f}", ha="center", va="center", fontsize=7.5,
                        color="white" if v > 0.55 else INK)
    fig.colorbar(im, ax=ax, label="留存率", fraction=0.03, pad=0.04)
    save_fig(fig, "cohort_retention.png")


def main() -> None:
    df = load_clean()
    retention, cohort_size = build_cohort(df)

    print("========== 各 cohort 首单客户数 ==========")
    print(cohort_size.to_string())

    # 关键留存指标：M1 / M3 / M6 平均留存
    m1 = retention[1].mean() * 100 if 1 in retention.columns else float("nan")
    m3 = retention[3].mean() * 100 if 3 in retention.columns else float("nan")
    m6 = retention[6].mean() * 100 if 6 in retention.columns else float("nan")
    print(f"\n平均留存率：M1={m1:.1f}%  M3={m3:.1f}%  M6={m6:.1f}%")

    chart_cohort(retention)
    print("\n留存矩阵已输出到 visualizations/cohort_retention.png")


if __name__ == "__main__":
    main()
