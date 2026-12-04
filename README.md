# 📊 E-commerce Sales Data Analysis

**基于 SQL 与 Python 的电商销售数据分析** · 从数据清洗到商业洞察的完整数据闭环

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](#)
[![MySQL](https://img.shields.io/badge/MySQL-9.2-4479A1?logo=mysql&logoColor=white)](#)
[![pandas](https://img.shields.io/badge/pandas-2.2-150458?logo=pandas&logoColor=white)](#)
[![NumPy](https://img.shields.io/badge/NumPy-1.26-013243?logo=numpy&logoColor=white)](#)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-3.9-11557c)](#)
[![Seaborn](https://img.shields.io/badge/Seaborn-0.13-2C8EBB)](#)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)](#)

> 一个完整的企业级数据分析作品集项目：对英国在线零售平台 **约 54 万笔真实交易流水**（2010-12 ~ 2011-12）进行 数据理解 → 数据清洗 → SQL 建模分析 → Python 探索性分析 → 数据可视化 → 商业分析报告 的全流程分析。

---

## 📌 项目简介

本项目使用 UCI Machine Learning Repository 公开的 **Online Retail**（英国在线零售）交易数据集，对一家英国礼品零售商的真实交易流水进行分析，回答以下核心业务问题：

- 整体销售表现如何？（销售额、订单量、客单价）
- 哪些商品、哪些国家贡献了主要营收？
- 用户消费行为特征如何？（消费金额、购买频次、复购率）
- 销售随时间呈现怎样的趋势与季节规律？

> ⚠️ **重要口径声明**：原始数据集**只有销售金额相关字段（Quantity、UnitPrice），没有成本与利润字段**。因此本项目中「销售额」为 `Quantity × UnitPrice` 计算所得，**不构成利润结论**，全文不做任何利润推断。

---

## 💡 核心结论速览

> 完整分析见 [`reports/final_analysis_report.md`](reports/final_analysis_report.md)，以下为核心结论（均为真实运行结果，未做任何编造）。

| 指标 | 数值 |
|------|------|
| 总销售额（有效销售） | **£10,255,121.13**（约 1025 万英镑） |
| 有效订单数 | 19,787 笔 |
| 客单价（中位数 / 均值） | £302.25 / £518.28 |
| 可识别客户数 | 4,335 位 |
| 客户复购率（≥2 次购买） | **65.28%** |
| 英国营收占比 | **85.10%** |

**一句话结论**：这是一门以**英国本土为核心、强依赖高频复购客户、并在圣诞季（11 月）集中爆发**的礼品零售生意。

- **市场**：英国贡献 85% 营收；荷兰、澳大利亚、日本客单价是英国的 4–6 倍（高价值跨境客户）。
- **商品**：1–5 英镑价位带贡献 66% 营收；前 20% 商品贡献 78% 营收（典型「二八」）。
- **客户**：65% 复购率、人均 4.25 次下单；RFM 分层中 30% 的「重要价值客户」贡献 73% 营收。
- **时间**：9–11 月连续增长、11 月达峰值 £145.3 万；**周六零销售**；工作日上午为交易高峰。

---

## 📈 数据可视化

> 点击图片可查看大图；所有图表由 `src/analysis.py` 生成，与报告数据同源。

### 营收随时间趋势

<p align="center">
  <img src="visualizations/monthly_revenue_trend.png" alt="月度营收趋势" width="72%">
</p>

> **洞察**：营收呈明显的圣诞季节性，9–11 月连续攀升，11 月达全年峰值 £145.3 万（约为 2 月淡季的 2.9 倍）。

### 市场 / 国家

<p align="center">
  <img src="visualizations/top10_countries_revenue.png" alt="营收Top10国家" width="72%">
</p>

> **洞察**：英国一家独大（85%），海外市场客单价显著更高——荷兰、澳大利亚、日本是「高价值跨境客户」聚集地。

### 商品与价格

<table align="center">
  <tr>
    <td align="center"><img src="visualizations/price_band_revenue.png" alt="单价区间营收贡献" width="100%"></td>
    <td align="center"><img src="visualizations/product_concentration.png" alt="商品营收集中度" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><b>单价区间营收贡献</b>：1–5 英镑价位带贡献 66% 营收，低客单、高复购的礼品杂货生意。</td>
    <td align="center"><b>商品营收集中度（帕累托）</b>：前 20% 商品贡献 78% 营收，符合典型二八法则。</td>
  </tr>
</table>

### 客户消费行为

<p align="center">
  <img src="visualizations/customer_spend_distribution.png" alt="客户累计消费分布" width="72%">
</p>

> **洞察**：消费结构呈「金字塔 + 头部鲸鱼」——1,620 位客户累计消费落在 £100–500 区间，同时 101 位鲸鱼客户（>£10k）贡献约 41% 已知客户营收。

### 客户 RFM 分层

<p align="center">
  <img src="visualizations/rfm_segments.png" alt="客户 RFM 分层" width="72%">
</p>

> **洞察**：30% 的「重要价值客户」贡献 73% 营收；「重要保持 + 重要挽留」客户（720 人、15.5% 营收）是高价值流失风险，应优先召回。

### 客户留存 cohort 分析

<p align="center">
  <img src="visualizations/cohort_retention.png" alt="客户月度留存矩阵" width="72%">
</p>

> **洞察**：月度留存偏低（M1≈19%），但「终身复购率」高达 65%——客户会复购、只是购买周期较长，符合礼品零售的节日驱动节奏。

### 时间分布（星期 / 小时）

<table align="center">
  <tr>
    <td align="center"><img src="visualizations/revenue_by_weekday.png" alt="星期分布" width="100%"></td>
    <td align="center"><img src="visualizations/revenue_by_hour.png" alt="小时分布" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><b>星期分布</b>：<b>周六零销售</b>，周四为交易高峰，符合工作日批发采购模式。</td>
    <td align="center"><b>小时分布</b>：交易集中在 9:00–15:00，12:00 达峰值，非晚间/周末消费。</td>
  </tr>
</table>

---

## 🧰 技术栈

| 层 | 技术 |
|----|------|
| 语言 | Python 3.12、SQL |
| 数据处理 | Pandas、NumPy |
| 数据可视化 | Matplotlib、Seaborn |
| 数据库 | MySQL 9.2 |
| 数据库连接 | SQLAlchemy + PyMySQL |
| 交互式分析 | Jupyter Notebook |
| 交互式 Dashboard | Streamlit + Plotly |

---

## 🗂 项目目录结构

```
ecommerce-sales-analysis/
├── README.md                        # 项目说明（本文件）
├── requirements.txt                 # Python 依赖清单
├── .gitignore                       # Git 忽略规则
├── app.py                           # 交互式 Dashboard（Streamlit）
├── data/
│   ├── raw/                         # 原始数据（不提交）
│   ├── processed/                   # 清洗后数据（不提交）
│   └── README.md                    # 数据说明与下载指引
├── sql/
│   ├── 01_database_setup.sql        # 建库建表
│   ├── 02_data_exploration.sql      # 数据探索
│   ├── 03_data_cleaning.sql         # SQL 数据清洗
│   ├── 04_sales_analysis.sql        # 销售分析
│   ├── 05_product_analysis.sql      # 商品分析
│   ├── 06_customer_analysis.sql     # 用户分析
│   └── 07_time_analysis.sql         # 时间分析
├── notebooks/
│   ├── 01_data_understanding.ipynb  # 数据理解
│   ├── 02_data_cleaning.ipynb       # 数据清洗
│   ├── 03_exploratory_analysis.ipynb# 探索性分析
│   ├── 04_customer_analysis.ipynb   # 用户分析
│   └── 05_data_visualization.ipynb  # 数据可视化
├── src/
│   ├── data_loader.py               # 数据加载
│   ├── data_cleaning.py             # 数据清洗流水线
│   ├── db.py                        # MySQL 连接封装
│   ├── db_import.py                 # 清洗后数据导入 MySQL
│   └── analysis.py                  # 分析函数 + 可视化
├── scripts/
│   └── build_notebooks.py           # 程序化生成 notebooks
├── visualizations/                  # 可视化 PNG 输出
├── reports/
│   └── final_analysis_report.md     # 最终商业分析报告
└── docs/
    ├── data_dictionary.md           # 数据字典
    └── data_analyst_interview_questions.md  # 面试准备文档
```

---

## 📁 数据来源

- **数据集**：Online Retail
- **来源**：UCI Machine Learning Repository
- **地址**：<https://archive.ics.uci.edu/dataset/352/online+retail>
- **原始文件**：`Online Retail.xlsx`（约 54 万行，8 个字段）

**字段**：`InvoiceNo`（订单号）、`StockCode`（商品编号）、`Description`（商品描述）、`Quantity`（数量）、`InvoiceDate`（订单日期）、`UnitPrice`（单价）、`CustomerID`（客户编号）、`Country`（国家）。

---

## 🚀 快速开始

### 1. 环境准备

```powershell
pip install -r requirements.txt
```

### 2. 下载数据

按 `data/README.md` 的说明，将 `Online Retail.xlsx` 放入 `data/raw/` 目录。

### 3. 运行清洗流水线

```powershell
python src/data_cleaning.py
```

### 4. MySQL 建库与导入

```powershell
# 建库建表
mysql -u root -p < sql/01_database_setup.sql
# 导入清洗后数据（幂等：先清空再导入）
python src/db_import.py
# 建有效销售视图 + 运行分析 SQL
mysql -u root -p < sql/03_data_cleaning.sql
mysql -u root -p < sql/04_sales_analysis.sql
```

### 5. 生成可视化与报告

```powershell
python src/analysis.py                # 输出核心指标 + 可视化 PNG
python scripts/build_notebooks.py     # 生成 notebooks
```

### 6. 启动 Jupyter 分析

```powershell
jupyter notebook notebooks/
```

### 7. 启动交互式 Dashboard（Streamlit）

```powershell
streamlit run app.py
```

浏览器打开后，可通过左侧筛选器（日期范围、国家）交互式探索：KPI 指标卡、市场趋势、商品分析、客户 RFM 分层、时间分布等。

---

## 📚 相关文档

| 文档 | 说明 |
|------|------|
| [`reports/final_analysis_report.md`](reports/final_analysis_report.md) | 完整商业分析报告（含数据质量与业务建议） |
| [`docs/data_dictionary.md`](docs/data_dictionary.md) | 数据字段字典 |
| [`docs/data_analyst_interview_questions.md`](docs/data_analyst_interview_questions.md) | 数据分析岗面试准备题 |
| [`sql/`](sql/) | 全部分析 SQL（建表、清洗、销售/商品/客户/时间分析） |
| [`notebooks/`](notebooks/) | 5 个可交互 Jupyter Notebook |

---

## 📄 许可与声明

- 数据集版权归 UCI 与原作者所有，本项目仅用于学习与求职作品集展示，不用于商业用途。
- 本项目所有分析结论均来自真实运行结果，未做任何数据伪造或结果编造。
