# -*- coding: utf-8 -*-
"""
analysis.py
===========
分析函数与可视化：基于清洗后数据（data/processed/online_retail_clean.csv）计算核心指标，
并生成 business-ready 的可视化 PNG（输出到 visualizations/）。

口径与 SQL 一致：
    有效销售 = Quantity > 0 且 UnitPrice > 0 且 InvoiceNo 不以 'C' 开头（非取消订单）。
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # 无界面后端，直接写文件
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data_loader import PROCESSED_DIR, PROJECT_ROOT

# ---------------------------------------------------------------------------
# 样式：遵循 dataviz 参考调色板（light 模式）
# ---------------------------------------------------------------------------
BLUE = "#257de0"
ORANGE = "#f47230"
INK = "#191919"
SECONDARY = "#666666"
GRID = "#e7e7e7"
BASELINE = "#c2c2c2"
SURFACE = "#ffffff"

# 顺序色阶（blue ramp，250~600）
BLUE_RAMP = ["#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac"]

VIZ_DIR = PROJECT_ROOT / "visualizations"

plt.rcParams.update({
    "font.family": "Microsoft YaHei",
    "axes.unicode_minus": False,
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "axes.edgecolor": BASELINE,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": SECONDARY,
    "ytick.color": SECONDARY,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def load_clean() -> pd.DataFrame:
    """加载清洗后数据，并解析日期。"""
    df = pd.read_csv(PROCESSED_DIR / "online_retail_clean.csv", dtype={"CustomerID": "str"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    return df


def valid_sales(df: pd.DataFrame) -> pd.DataFrame:
    """有效销售口径（与 SQL 的 v_valid_sales 一致）。"""
    return df[
        (df["Quantity"] > 0)
        & (df["UnitPrice"] > 0)
        & (~df["InvoiceNo"].str.startswith("C", na=False))
    ].copy()


def save_fig(fig, name: str) -> Path:
    """保存图片并关闭，返回路径。"""
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    path = VIZ_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"已生成：{path}")
    return path


def key_metrics(df: pd.DataFrame) -> dict:
    """整体核心指标（供报告引用）。"""
    vs = valid_sales(df)
    total_revenue = vs["Revenue"].sum()
    orders = vs["InvoiceNo"].nunique()
    order_value = vs.groupby("InvoiceNo")["Revenue"].sum()

    known = vs.dropna(subset=["CustomerID"])
    customers = known["CustomerID"].nunique()
    known_revenue = known["Revenue"].sum()
    known_orders = known["InvoiceNo"].nunique()
    repeat = known.groupby("CustomerID")["InvoiceNo"].nunique()
    repeat_rate = (repeat > 1).mean() * 100

    return {
        "total_revenue": total_revenue,
        "total_orders": orders,
        "mean_aov": total_revenue / orders,
        "median_aov": order_value.median(),
        "total_units": int(vs["Quantity"].sum()),
        "customers": customers,
        "products": vs["StockCode"].nunique(),
        "countries": vs["Country"].nunique(),
        "repeat_rate": repeat_rate,
        "known_revenue": known_revenue,
        "orders_per_customer": known_orders / customers,
        "revenue_per_customer": known_revenue / customers,
    }


# ---------------------------------------------------------------------------
# 图表
# ---------------------------------------------------------------------------
def chart_monthly_trend(vs: pd.DataFrame) -> None:
    monthly = (
        vs.assign(month=vs["InvoiceDate"].dt.to_period("M").dt.to_timestamp())
        .groupby("month")["Revenue"]
        .sum()
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(monthly.index, monthly.values, color=BLUE, linewidth=2, marker="o", markersize=5)
    ax.fill_between(monthly.index, monthly.values, color=BLUE, alpha=0.08)
    # 直接标注峰值与年末
    peak_idx = monthly.idxmax()
    ax.annotate(
        f"峰值 {monthly.max()/1e6:.2f}M",
        xy=(peak_idx, monthly.max()),
        xytext=(peak_idx, monthly.max() * 0.86),
        ha="center", fontsize=9, color=INK,
        arrowprops=dict(arrowstyle="-", color=SECONDARY, lw=0.8),
    )
    ax.set_title("月度销售额趋势（2010-12 ~ 2011-12）", fontsize=13, pad=12)
    ax.set_ylabel("销售额（百万英镑）")
    ax.set_xlabel("")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x/1e6:.1f}")
    ax.set_ylim(0, monthly.max() * 1.15)
    save_fig(fig, "monthly_revenue_trend.png")


def chart_top_countries(vs: pd.DataFrame) -> None:
    top = vs.groupby("Country")["Revenue"].sum().sort_values(ascending=True).tail(10)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    colors = [BLUE if c != "United Kingdom" else "#1757ac" for c in top.index]
    bars = ax.barh(top.index, top.values, color=colors)
    for b, v in zip(bars, top.values):
        ax.text(b.get_width() + top.max() * 0.01, b.get_y() + b.get_height() / 2,
                f"{v/1e6:.2f}M", va="center", fontsize=8.5, color=INK)
    ax.set_title("营收 Top 10 国家/地区", fontsize=13, pad=12)
    ax.set_xlabel("销售额（百万英镑）")
    ax.xaxis.set_major_formatter(lambda x, _: f"{x/1e6:.0f}")
    ax.set_xlim(0, top.max() * 1.18)
    save_fig(fig, "top10_countries_revenue.png")


def chart_weekday(vs: pd.DataFrame) -> None:
    dow = vs.copy()
    dow["weekday"] = dow["InvoiceDate"].dt.day_name()
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Sunday"]
    rev = dow.groupby("weekday")["Revenue"].sum().reindex(order)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    colors = [BLUE if d != "Thursday" else "#1757ac" for d in rev.index]
    bars = ax.bar(rev.index, rev.values, color=colors)
    for b, v in zip(bars, rev.values):
        ax.text(b.get_x() + b.get_width() / 2, v + rev.max() * 0.02,
                f"{v/1e6:.2f}M", ha="center", fontsize=9, color=INK)
    ax.set_title("星期分布：周四营收最高，周六无销售", fontsize=13, pad=12)
    ax.set_ylabel("销售额（百万英镑）")
    ax.set_xlabel("")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x/1e6:.0f}")
    ax.set_ylim(0, rev.max() * 1.2)
    save_fig(fig, "revenue_by_weekday.png")


def chart_hour(vs: pd.DataFrame) -> None:
    hour = vs.groupby(vs["InvoiceDate"].dt.hour)["Revenue"].sum()
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.bar(hour.index.astype(str), hour.values, color=BLUE)
    ax.set_title("小时分布：交易集中在 9:00–15:00，12:00 为峰值", fontsize=13, pad=12)
    ax.set_ylabel("销售额（百万英镑）")
    ax.set_xlabel("小时")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x/1e6:.0f}")
    save_fig(fig, "revenue_by_hour.png")


def chart_customer_spend(vs: pd.DataFrame) -> None:
    cust = vs.dropna(subset=["CustomerID"]).groupby("CustomerID")["Revenue"].sum()
    bins = [0, 100, 500, 1000, 5000, 10000, np.inf]
    labels = ["0-100", "100-500", "500-1k", "1k-5k", "5k-10k", ">10k"]
    dist = pd.cut(cust, bins=bins, labels=labels, right=True).value_counts().reindex(labels)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.bar(dist.index, dist.values, color=BLUE_RAMP[2::1][:len(dist)])
    for i, v in enumerate(dist.values):
        ax.text(i, v + dist.max() * 0.02, str(int(v)), ha="center", fontsize=9, color=INK)
    ax.set_title("客户累计消费金额分布（已知 CustomerID）", fontsize=13, pad=12)
    ax.set_ylabel("客户数")
    ax.set_xlabel("累计消费（英镑）")
    save_fig(fig, "customer_spend_distribution.png")


def chart_price_band(vs: pd.DataFrame) -> None:
    bands = [0, 1, 5, 10, 20, 50, np.inf]
    labels = ["0-1", "1-5", "5-10", "10-20", "20-50", ">50"]
    vs2 = vs.copy()
    vs2["band"] = pd.cut(vs2["UnitPrice"], bins=bands, labels=labels, right=True)
    rev = vs2.groupby("band", observed=True)["Revenue"].sum().reindex(labels)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.bar(rev.index, rev.values, color=BLUE_RAMP[2::1][:len(rev)])
    for i, v in enumerate(rev.values):
        ax.text(i, v + rev.max() * 0.02, f"{v/1e6:.2f}M", ha="center", fontsize=9, color=INK)
    ax.set_title("单价区间营收贡献：1–5 英镑贡献 66% 营收", fontsize=13, pad=12)
    ax.set_ylabel("销售额（百万英镑）")
    ax.set_xlabel("单价区间（英镑）")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x/1e6:.0f}")
    save_fig(fig, "price_band_revenue.png")


def chart_product_concentration(vs: pd.DataFrame) -> None:
    prod = vs.groupby("StockCode")["Revenue"].sum().sort_values(ascending=False)
    share = (prod.cumsum() / prod.sum()) * 100
    x = np.linspace(0, 100, len(share))
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.plot(x, share.values, color=BLUE, linewidth=2)
    for pct in [20, 50, 80]:
        ax.axhline(pct, color=GRID, lw=0.8, ls="--")
    ax.axvline(20, color=SECONDARY, lw=0.8, ls=":")
    ax.set_title("商品营收集中度：前 20% 商品贡献 78% 营收", fontsize=13, pad=12)
    ax.set_xlabel("商品累计占比（%）")
    ax.set_ylabel("营收累计占比（%）")
    ax.set_ylim(0, 105)
    save_fig(fig, "product_concentration.png")


def main() -> None:
    df = load_clean()
    vs = valid_sales(df)

    print("========== 核心指标 ==========")
    m = key_metrics(df)
    for k, v in m.items():
        if isinstance(v, float):
            print(f"{k:24s}: {v:,.2f}")
        else:
            print(f"{k:24s}: {v:,}")

    print("\n========== 生成图表 ==========")
    chart_monthly_trend(vs)
    chart_top_countries(vs)
    chart_weekday(vs)
    chart_hour(vs)
    chart_customer_spend(vs)
    chart_price_band(vs)
    chart_product_concentration(vs)
    print("\n全部图表已输出到 visualizations/ 目录。")


if __name__ == "__main__":
    main()
