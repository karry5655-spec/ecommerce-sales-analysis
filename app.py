# -*- coding: utf-8 -*-
"""
app.py — E-commerce Sales Data Analysis 交互式 Dashboard（Streamlit）

运行：  streamlit run app.py
数据：  data/processed/online_retail_clean.csv（清洗后 532,467 行）
说明：  复用 src/analysis.py 的有效销售口径与 src/rfm_analysis.py 的 RFM 分层，
        可视化改用 Plotly（可交互、自带 hover）。
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# 让 app 能 import src/ 下的模块（RFM 复用）
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

st.set_page_config(page_title="电商销售分析 Dashboard", page_icon="📊", layout="wide")

# 品牌蓝（与 src/analysis.py 保持一致）
BLUE = "#257de0"
BLUE_RAMP = ["#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac"]
INK = "#191919"
SECONDARY = "#666666"
GRID = "#e7e7e7"

CSV = Path(__file__).resolve().parent / "data" / "processed" / "online_retail_clean.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(CSV, dtype={"CustomerID": "str"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    return df


def valid_sales(df: pd.DataFrame) -> pd.DataFrame:
    """有效销售口径（与 SQL v_valid_sales / src/analysis.py 一致）。"""
    return df[
        (df["Quantity"] > 0)
        & (df["UnitPrice"] > 0)
        & (~df["InvoiceNo"].str.startswith("C", na=False))
    ].copy()


def _axis_layout(fig, title: str):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=INK)),
        font=dict(family="Microsoft YaHei", color=INK),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=48, b=32, l=8, r=8),
        coloraxis_showscale=False,
        hoverlabel=dict(bgcolor="white", font_color=INK),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, ticks="outside")
    fig.update_yaxes(gridcolor=GRID, linecolor=GRID)
    return fig


# ============================================================
# 数据加载与筛选
# ============================================================
df = load_data()

st.sidebar.title("🔍 筛选器")
min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()
date_range = st.sidebar.date_input("日期范围", value=(min_date, max_date), min_value=min_date, max_value=max_date)

top_countries = df.groupby("Country")["Revenue"].sum().sort_values(ascending=False).head(15).index.tolist()
countries = st.sidebar.multiselect("国家/地区", options=top_countries, default=top_countries[:10])

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    mask = (df["InvoiceDate"].dt.date >= start) & (df["InvoiceDate"].dt.date <= end)
    df_f = df[mask]
else:
    df_f = df
if countries:
    df_f = df_f[df_f["Country"].isin(countries)]

vs = valid_sales(df_f)

# ============================================================
# KPI 指标卡
# ============================================================
st.title("📊 E-commerce Sales Data Analysis")
st.caption("英国在线零售 · 2010-12 ~ 2011-12 交易流水 | 有效销售口径（Quantity>0 且 UnitPrice>0 且非取消）")

order_value = vs.groupby("InvoiceNo")["Revenue"].sum()
known = vs.dropna(subset=["CustomerID"])
repeat = known.groupby("CustomerID")["InvoiceNo"].nunique()

total_revenue = vs["Revenue"].sum()
orders = vs["InvoiceNo"].nunique()
customers = known["CustomerID"].nunique()
repeat_rate = (repeat > 1).mean() * 100

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("总销售额", f"£{total_revenue:,.0f}")
c2.metric("有效订单数", f"{orders:,}")
c3.metric("客单价（中位数）", f"£{order_value.median():,.0f}")
c4.metric("可识别客户数", f"{customers:,}")
c5.metric("复购率", f"{repeat_rate:.1f}%")

st.markdown("---")

# ============================================================
# 图表
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs(["📈 市场与趋势", "🛍 商品分析", "👥 客户分析", "⏰ 时间分布"])

# ---------- Tab 1：市场与趋势 ----------
with tab1:
    col_a, col_b = st.columns(2)

    monthly = vs.assign(month=vs["InvoiceDate"].dt.to_period("M").dt.to_timestamp()).groupby("month")["Revenue"].sum().reset_index()
    fig = px.area(monthly, x="month", y="Revenue", color_discrete_sequence=[BLUE])
    fig.update_traces(line=dict(width=2), fillcolor="rgba(37,125,224,0.12)")
    fig.update_yaxes(tickprefix="£", tickformat="~s")
    _axis_layout(fig, "月度销售额趋势")
    col_a.plotly_chart(fig, use_container_width=True)

    by_country = vs.groupby("Country")["Revenue"].sum().sort_values(ascending=True).tail(10).reset_index()
    fig = px.bar(by_country, x="Revenue", y="Country", orientation="h", color_discrete_sequence=[BLUE])
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_xaxes(tickprefix="£", tickformat="~s")
    _axis_layout(fig, "营收 Top 10 国家/地区")
    col_b.plotly_chart(fig, use_container_width=True)

    st.markdown("**市场解读**：英国本土贡献约 85% 营收；荷兰、澳大利亚、日本客单价是英国的 4–6 倍（高价值跨境客户）。")

# ---------- Tab 2：商品分析 ----------
with tab2:
    col_a, col_b = st.columns(2)

    bands = [0, 1, 5, 10, 20, 50, np.inf]
    labels = ["0-1", "1-5", "5-10", "10-20", "20-50", ">50"]
    vs2 = vs.copy()
    vs2["band"] = pd.cut(vs2["UnitPrice"], bins=bands, labels=labels, right=True)
    band_rev = vs2.groupby("band", observed=True)["Revenue"].sum().reindex(labels).reset_index()
    fig = px.bar(band_rev, x="band", y="Revenue", color_discrete_sequence=[BLUE])
    fig.update_yaxes(tickprefix="£", tickformat="~s")
    _axis_layout(fig, "单价区间营收贡献")
    col_a.plotly_chart(fig, use_container_width=True)

    prod = vs.groupby("StockCode")["Revenue"].sum().sort_values(ascending=False)
    share = (prod.cumsum() / prod.sum()) * 100
    x = np.linspace(0, 100, len(share))
    fig = go.Figure(go.Scatter(x=x, y=share, mode="lines", line=dict(color=BLUE, width=2), fill="tozeroy", fillcolor="rgba(37,125,224,0.10)"))
    fig.add_hline(y=78, line_dash="dash", line_color=SECONDARY)
    fig.add_vline(x=20, line_dash="dot", line_color=SECONDARY)
    _axis_layout(fig, "商品营收集中度（帕累托）")
    col_b.plotly_chart(fig, use_container_width=True)

    top_prod = vs.groupby(["StockCode", "Description"])["Revenue"].sum().sort_values(ascending=False).head(10).reset_index()
    st.markdown("**热销商品 Top 10**")
    st.dataframe(top_prod.style.format({"Revenue": "£{:,.0f}"}), use_container_width=True)

# ---------- Tab 3：客户分析 ----------
with tab3:
    from rfm_analysis import compute_rfm, SEGMENT_ORDER

    rfm = compute_rfm(df_f)
    seg = (
        rfm.groupby("segment")["monetary"]
        .agg(customers="count", revenue="sum")
        .reindex(SEGMENT_ORDER)
        .reset_index()
    )
    seg["revenue_pct"] = seg["revenue"] / seg["revenue"].sum() * 100

    col_a, col_b = st.columns(2)
    fig = px.bar(seg, x="customers", y="segment", orientation="h", color_discrete_sequence=BLUE_RAMP[2::1][:8])
    fig.update_yaxes(categoryorder="array", categoryarray=list(reversed(SEGMENT_ORDER)))
    _axis_layout(fig, "客户 RFM 分层（客户数）")
    col_a.plotly_chart(fig, use_container_width=True)

    cust_spend = known.groupby("CustomerID")["Revenue"].sum()
    bins = [0, 100, 500, 1000, 5000, 10000, np.inf]
    slab = ["0-100", "100-500", "500-1k", "1k-5k", "5k-10k", ">10k"]
    spend = pd.cut(cust_spend, bins=bins, labels=slab, right=True).value_counts().reindex(slab).reset_index()
    spend.columns = ["累计消费", "客户数"]
    fig = px.bar(spend, x="累计消费", y="客户数", color_discrete_sequence=[BLUE])
    _axis_layout(fig, "客户累计消费金额分布")
    col_b.plotly_chart(fig, use_container_width=True)

    st.markdown(f"**RFM 解读**：30% 的「重要价值客户」贡献 73% 营收；「重要保持 + 重要挽留」客户（{int(seg.loc[seg.segment.isin(['重要保持客户','重要挽留客户']), 'customers'].sum())} 人）是高价值流失风险，应优先召回。")

# ---------- Tab 4：时间分布 ----------
with tab4:
    col_a, col_b = st.columns(2)

    dow = vs.copy()
    dow["weekday"] = dow["InvoiceDate"].dt.day_name()
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Sunday"]
    wd = dow.groupby("weekday")["Revenue"].sum().reindex(order).reset_index()
    fig = px.bar(wd, x="weekday", y="Revenue", color_discrete_sequence=[BLUE])
    fig.update_yaxes(tickprefix="£", tickformat="~s")
    _axis_layout(fig, "星期分布（周六无销售）")
    col_a.plotly_chart(fig, use_container_width=True)

    hr = vs.groupby(vs["InvoiceDate"].dt.hour)["Revenue"].sum().reset_index()
    hr.columns = ["hour", "Revenue"]
    fig = px.bar(hr, x="hour", y="Revenue", color_discrete_sequence=[BLUE])
    fig.update_yaxes(tickprefix="£", tickformat="~s")
    _axis_layout(fig, "小时分布（9:00–15:00 高峰）")
    col_b.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption("数据来源：UCI Online Retail | 口径与 reports/final_analysis_report.md 一致 | 仅用于学习与作品集展示")
