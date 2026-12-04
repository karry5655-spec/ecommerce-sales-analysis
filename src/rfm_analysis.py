# -*- coding: utf-8 -*-
"""
rfm_analysis.py
===============
客户 RFM 分析：对已知 CustomerID 的客户按 Recency / Frequency / Monetary
各打 1-4 分（四分位），并映射为 8 类客户分层，输出分层汇总与可视化。

口径：有效销售（Quantity>0 且 UnitPrice>0 且非取消订单）+ 已知 CustomerID。
分析截止日 = 数据中最大订单日期（2011-12-09）。
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import load_clean, valid_sales, save_fig, BLUE, INK, SECONDARY, BLUE_RAMP

# (R高, F高, M高) -> 分层名称
SEGMENT_LABELS = {
    (True, True, True): "重要价值客户",
    (False, True, True): "重要保持客户",
    (True, False, True): "重要发展客户",
    (False, False, True): "重要挽留客户",
    (True, True, False): "一般价值客户",
    (False, True, False): "一般保持客户",
    (True, False, False): "一般发展客户",
    (False, False, False): "一般挽留客户",
}

SEGMENT_ORDER = [
    "重要价值客户", "重要保持客户", "重要发展客户", "重要挽留客户",
    "一般价值客户", "一般保持客户", "一般发展客户", "一般挽留客户",
]


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """计算每客户 R/F/M 及其 1-4 分与 8 类分层。"""
    vs = valid_sales(df)
    known = vs.dropna(subset=["CustomerID"])

    analysis_date = known["InvoiceDate"].max().normalize()

    rfm = (
        known.groupby("CustomerID")
        .agg(
            last_order=("InvoiceDate", "max"),
            frequency=("InvoiceNo", "nunique"),
            monetary=("Revenue", "sum"),
        )
        .reset_index()
    )
    rfm["recency"] = (analysis_date - rfm["last_order"].dt.normalize()).dt.days

    # 四分位打分（与 SQL 的 NTILE(4) 完全一致）：
    # R 越小越好（越近分越高），F/M 越大越好。
    # rank(method="first") 按 CustomerID 升序打破并列，与 SQL 的
    # `ORDER BY ... , customer_id` 保持一致，确保 Python / SQL 结果相同。
    n = len(rfm)

    def _ntile4(rank_col):
        return ((rank_col - 1) * 4 // n + 1).astype(int)

    rfm["r_score"] = _ntile4(rfm["recency"].rank(method="first", ascending=False))
    rfm["f_score"] = _ntile4(rfm["frequency"].rank(method="first"))
    rfm["m_score"] = _ntile4(rfm["monetary"].rank(method="first"))

    rfm["rfm"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)

    rfm["r_high"] = rfm["r_score"] >= 3
    rfm["f_high"] = rfm["f_score"] >= 3
    rfm["m_high"] = rfm["m_score"] >= 3

    def _segment(row) -> str:
        return SEGMENT_LABELS[(bool(row.r_high), bool(row.f_high), bool(row.m_high))]

    rfm["segment"] = rfm.apply(_segment, axis=1)
    return rfm


def segment_summary(rfm: pd.DataFrame) -> pd.DataFrame:
    """输出 8 类分层汇总（客户数、营收、占比、人均消费、人均频次）。"""
    total_rev = rfm["monetary"].sum()
    s = (
        rfm.groupby("segment")
        .agg(
            customers=("CustomerID", "count"),
            revenue=("monetary", "sum"),
            avg_monetary=("monetary", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_recency=("recency", "mean"),
        )
        .reindex(SEGMENT_ORDER)
    )
    s["revenue_pct"] = s["revenue"] / total_rev * 100
    s["customer_pct"] = s["customers"] / len(rfm) * 100
    return s


def chart_rfm_segments(s: pd.DataFrame) -> None:
    """客户分层条形图：客户数 + 营收占比。"""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    y = np.arange(len(s))
    colors = BLUE_RAMP[0:2] + BLUE_RAMP[2:4] + BLUE_RAMP[4:6] + BLUE_RAMP[6:8]
    bars = ax.barh(y, s["customers"].values, color=colors, height=0.6)
    for yi, (_, row) in zip(y, s.iterrows()):
        ax.text(
            row["customers"] + len(rfm) * 0.005, yi,
            f"{int(row['customers'])} 人 · 营收 {row['revenue_pct']:.1f}%",
            va="center", fontsize=8.5, color=INK,
        )
    ax.set_yticks(y)
    ax.set_yticklabels(s.index, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlabel("客户数")
    ax.set_title("客户 RFM 分层：客户数与营收占比", fontsize=13, pad=12)
    ax.set_xlim(0, s["customers"].max() * 1.28)
    save_fig(fig, "rfm_segments.png")


def main() -> None:
    df = load_clean()
    global rfm
    rfm = compute_rfm(df)
    s = segment_summary(rfm)

    print("========== RFM 分层汇总 ==========")
    cols = ["customers", "customer_pct", "revenue", "revenue_pct", "avg_monetary", "avg_frequency", "avg_recency"]
    out = s[cols].copy()
    out["revenue"] = out["revenue"].round(2)
    print(out.round(2).to_string())

    print(f"\n客户总数（已知 CustomerID）：{len(rfm)}")
    print(f"RFM 分值分布（R_F_M 组合数）：{rfm['rfm'].nunique()}")

    chart_rfm_segments(s)
    print("\nRFM 分层图已输出到 visualizations/rfm_segments.png")


if __name__ == "__main__":
    main()
