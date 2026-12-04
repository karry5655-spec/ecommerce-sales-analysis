# -*- coding: utf-8 -*-
"""
build_notebooks.py
==================
程序化生成 5 个 Jupyter Notebook（notebooks/*.ipynb），
内容复用 src/ 中的清洗与分析模块，保证与 Python/SQL 结果一致。

用法：在项目根目录执行  python scripts/build_notebooks.py
"""

from __future__ import annotations

import nbformat as nbf
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NB_DIR = PROJECT_ROOT / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)

# 每个 notebook 首个代码单元：把 src/ 加入 sys.path（兼容从根目录或 notebooks/ 启动）
SETUP = """\
import sys
from pathlib import Path

_root = Path.cwd().resolve()
sys.path.insert(0, str(_root / "src" if (_root / "src").exists() else _root.parent / "src"))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)
sns.set_theme(style="whitegrid")
print("环境就绪：pandas", pd.__version__, "| numpy", np.__version__)
"""


def nb(cells):
    return nbf.v4.new_notebook(cells=cells)


def md(s):
    return nbf.v4.new_markdown_cell(s)


def code(s):
    return nbf.v4.new_code_cell(s)


# ============================================================
# 01 数据理解
# ============================================================
nb01 = nb([
    md("# 01 数据理解（Data Understanding）\n\n加载 UCI Online Retail 原始数据，摸清规模、字段、缺失值与分布。"),
    code(SETUP),
    code("""\
from data_loader import load_raw_data, RAW_DIR

df = load_raw_data()
print("原始数据形状：", df.shape)
print("字段列表：", list(df.columns))
df.head()"""),
    code("""\
print("===== 数据类型 =====")
print(df.dtypes)
print()
print("===== 缺失值 =====")
missing = df.isna().sum()
print(missing[missing > 0])
print()
print("CustomerID 缺失占比：{:.2f}%".format(df['CustomerID'].isna().mean() * 100))"""),
    code("""\
print("===== 去重计数 =====")
for col in ['InvoiceNo', 'StockCode', 'CustomerID', 'Country']:
    print(f"{col:12s}: {df[col].nunique()}")

print()
print("===== 日期范围 =====")
print(df['InvoiceDate'].min(), "->", df['InvoiceDate'].max())"""),
    code("""\
print("===== Quantity 分布 =====")
print(df['Quantity'].describe().round(2))
print("负数量行数：", (df['Quantity'] < 0).sum())
print("零数量行数：", (df['Quantity'] == 0).sum())
print()
print("===== UnitPrice 分布 =====")
print(df['UnitPrice'].describe().round(2))
print("零单价行数：", (df['UnitPrice'] == 0).sum())
print("负单价行数：", (df['UnitPrice'] < 0).sum())"""),
    code("""\
print("===== 取消订单（InvoiceNo 以 C 开头）=====")
cancel = df[df['InvoiceNo'].str.startswith('C', na=False)]
print("取消订单行数：", len(cancel), "| 去重订单数：", cancel['InvoiceNo'].nunique())
print("取消订单数量是否全为负：", (cancel['Quantity'] < 0).all())"""),
    code("""\
print("===== 国家 Top 10 =====")
print(df['Country'].value_counts().head(10))"""),
    md("**小结**：541,909 行 × 8 列；`Description` 缺 1,454、`CustomerID` 缺 24.93%；存在取消订单、退货（负数量）、零/负单价、非商品编码等数据质量问题，进入清洗阶段。"),
])

# ============================================================
# 02 数据清洗
# ============================================================
nb02 = nb([
    md("# 02 数据清洗（Data Cleaning）\n\n复现清洗流水线，量化每一步移除的行数，并输出干净数据。"),
    code(SETUP),
    code("""\
from data_loader import load_raw_data
from data_cleaning import clean, summarize, NON_PRODUCT_STOCK_CODES

raw = load_raw_data()
print("清洗前：", raw.shape)
print("非商品/行政性 StockCode：", sorted(NON_PRODUCT_STOCK_CODES))"""),
    code("""\
# 执行完整清洗（类型规范化 -> 去缺失 Description -> 去非商品编码）
df = clean(raw)
print("清洗后：", df.shape)"""),
    code("""\
print("===== 清洗后数据质量概况 =====")
print(summarize(df).to_string(index=False))"""),
    code("""\
# 演示 StockCode 规范化前后对比
demo = raw[['StockCode']].copy()
demo['规范化后'] = demo['StockCode'].map(lambda x: str(int(x)) if isinstance(x, (int, np.integer)) else str(x).strip().upper())
demo.head(8)"""),
    code("""\
from data_cleaning import save_clean
out = save_clean(df)
print("已保存：", out)"""),
    md("**小结**：541,909 → 532,467 行（移除 9,442 行，-1.74%），其中完全重复 5,268 行、缺描述 1,454 行、非商品编码 2,720 行。StockCode 统一为大写字符串，保证与 MySQL 的 `utf8mb4_unicode_ci` 口径一致。"),
])

# ============================================================
# 03 探索性分析
# ============================================================
nb03 = nb([
    md("# 03 探索性分析（Exploratory Analysis）\n\n基于有效销售口径，回答「卖得怎么样、卖给谁、卖什么」。"),
    code(SETUP),
    code("""\
from data_loader import PROCESSED_DIR

df = pd.read_csv(PROCESSED_DIR / "online_retail_clean.csv", dtype={"CustomerID": "str"})
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
df.head()"""),
    code("""\
# 有效销售口径（与 SQL v_valid_sales 一致）
vs = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0) & (~df['InvoiceNo'].str.startswith('C', na=False))].copy()
print("有效销售行数：", len(vs))
print("总销售额：£{:,.2f}".format(vs['Revenue'].sum()))
print("订单数：", vs['InvoiceNo'].nunique())
print("客单价均值：£{:,.2f} | 中位数：£{:,.2f}".format(
    vs['Revenue'].sum() / vs['InvoiceNo'].nunique(),
    vs.groupby('InvoiceNo')['Revenue'].sum().median()))"""),
    code("""\
# 国家营收 Top 10
country = vs.groupby('Country')['Revenue'].sum().sort_values(ascending=False)
country.head(10)"""),
    code("""\
# 商品营收 Top 10
product = vs.groupby('StockCode').agg(营收=('Revenue', 'sum'), 销量=('Quantity', 'sum'))
product.sort_values('营收', ascending=False).head(10)"""),
    code("""\
# 单价区间营收占比
vs2 = vs.copy()
vs2['band'] = pd.cut(vs2['UnitPrice'], bins=[0, 1, 5, 10, 20, 50, np.inf],
                    labels=['0-1', '1-5', '5-10', '10-20', '20-50', '>50'], right=True)
(vs2.groupby('band', observed=True)['Revenue'].sum() / vs2['Revenue'].sum() * 100).round(2)"""),
    md("**小结**：总营收约 £1025 万，英国贡献 85%；1–5 英镑价位带贡献 66% 营收。"),
])

# ============================================================
# 04 客户分析
# ============================================================
nb04 = nb([
    md("# 04 客户分析（Customer Analysis）\n\n客户消费结构、复购率、RFM 分层与头部客户。"),
    code(SETUP),
    code("""\
from data_loader import PROCESSED_DIR

df = pd.read_csv(PROCESSED_DIR / "online_retail_clean.csv", dtype={"CustomerID": "str"})
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
vs = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0) & (~df['InvoiceNo'].str.startswith('C', na=False))]
known = vs.dropna(subset=['CustomerID'])
print("可识别客户数：", known['CustomerID'].nunique())
print("已知客户营收：£{:,.2f}".format(known['Revenue'].sum()))"""),
    code("""\
# 复购率
orders_per_cust = known.groupby('CustomerID')['InvoiceNo'].nunique()
repeat_rate = (orders_per_cust > 1).mean() * 100
print("人均下单次数：{:.2f}".format(orders_per_cust.mean()))
print("复购率（>=2 次）：{:.2f}%".format(repeat_rate))
print("一次性客户：", (orders_per_cust == 1).sum())
print("复购客户：", (orders_per_cust > 1).sum())"""),
    code("""\
# 客户累计消费金额分布
cust_rev = known.groupby('CustomerID')['Revenue'].sum()
dist = pd.cut(cust_rev, bins=[0, 100, 500, 1000, 5000, 10000, np.inf],
              labels=['0-100', '100-500', '500-1k', '1k-5k', '5k-10k', '>10k'], right=True)
dist.value_counts().reindex(['0-100', '100-500', '500-1k', '1k-5k', '5k-10k', '>10k'])"""),
    code("""\
# RFM
rfm = known.groupby('CustomerID').agg(
    recency=('InvoiceDate', lambda s: (pd.Timestamp('2011-12-09') - s.max()).days),
    frequency=('InvoiceNo', 'nunique'),
    monetary=('Revenue', 'sum'),
)
rfm.sort_values('monetary', ascending=False).head(10)"""),
    code("""\
# 头部客户集中度
rfm_sorted = rfm.sort_values('monetary', ascending=False)
top10 = rfm_sorted.head(10)['monetary'].sum()
total = rfm_sorted['monetary'].sum()
print("Top 10 客户营收占比：{:.2f}%".format(top10 / total * 100))"""),
    md("**小结**：复购率 65.28%；101 位「鲸鱼客户」（>£10k）贡献约 41% 已知客户营收，头部集中度高，需重点维护。"),
])

# ============================================================
# 05 数据可视化
# ============================================================
nb05 = nb([
    md("# 05 数据可视化（Data Visualization）\n\n用统一调色板与排版生成报告级图表，输出到 `visualizations/`。"),
    code(SETUP),
    code("""\
from data_loader import PROCESSED_DIR

df = pd.read_csv(PROCESSED_DIR / "online_retail_clean.csv", dtype={"CustomerID": "str"})
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
vs = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0) & (~df['InvoiceNo'].str.startswith('C', na=False))]
print("有效销售行数：", len(vs))"""),
    code("""\
# 调用 src/analysis.py 中的图表函数，生成 7 张 PNG
from analysis import (
    chart_monthly_trend, chart_top_countries, chart_weekday, chart_hour,
    chart_customer_spend, chart_price_band, chart_product_concentration,
)

chart_monthly_trend(vs)
chart_top_countries(vs)
chart_weekday(vs)
chart_hour(vs)
chart_customer_spend(vs)
chart_price_band(vs)
chart_product_concentration(vs)
print("图表已生成")"""),
    code("""\
# 内嵌预览已生成的月度趋势图
from IPython.display import Image, display
from data_loader import PROJECT_ROOT
display(Image(filename=str(PROJECT_ROOT / "visualizations" / "monthly_revenue_trend.png")))"""),
    md("**小结**：7 张图表覆盖趋势、国家、商品、客户、时间维度，样式统一（单蓝色阶、弱化网格、直接标注），可直接用于报告。"),
])

notebooks = {
    "01_data_understanding.ipynb": nb01,
    "02_data_cleaning.ipynb": nb02,
    "03_exploratory_analysis.ipynb": nb03,
    "04_customer_analysis.ipynb": nb04,
    "05_data_visualization.ipynb": nb05,
}

for name, notebook in notebooks.items():
    nbf.write(notebook, NB_DIR / name)
    print("已生成：", NB_DIR / name)
