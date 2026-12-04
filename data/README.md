# data 目录说明

本目录用于存放项目的数据文件，按「原始数据 / 清洗后数据 / 分析数据」严格分离。

## 目录结构

```
data/
├── raw/            # 原始数据（只读，绝不修改）
├── processed/      # 清洗后数据（供 SQL 导入与后续分析）
└── README.md       # 本说明文件
```

## 数据文件约定

| 目录 | 文件 | 说明 |
|------|------|------|
| `raw/` | `Online Retail.xlsx` | UCI 原始数据，下载后放入此目录，**不做任何修改** |
| `processed/` | `online_retail_clean.csv` | 清洗后的数据，由 `src/data_cleaning.py` 生成 |

## 数据来源

- **数据集名称**：Online Retail（英国在线零售交易数据）
- **来源**：UCI Machine Learning Repository
- **官方地址**：<https://archive.ics.uci.edu/dataset/352/online+retail>
- **原始文件**：`Online Retail.xlsx`（约 54 万行，8 个字段）
- **许可**：该数据集在 UCI 上公开提供，用于教学与研究；商业用途请查阅 UCI 数据集页面的许可说明。

## 如何获取原始数据

### 方式一：手动下载（推荐）

1. 打开 <https://archive.ics.uci.edu/dataset/352/online+retail>
2. 点击页面上的 `Online Retail.xlsx` 下载
3. 将文件放入 `data/raw/` 目录，并保持文件名为 `Online Retail.xlsx`

### 方式二：命令行下载

在项目根目录执行（Windows PowerShell）：

```powershell
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/352/online+retail.zip" -OutFile "data\raw\online_retail.zip"
Expand-Archive -Path "data\raw\online_retail.zip" -DestinationPath "data\raw"
```

## 注意事项

- `raw/` 与 `processed/` 目录中的实际数据文件**不会提交到 GitHub**（见 `.gitignore`）。
- 请勿在项目中写入任何个人隐私数据、数据库密码或 API Key。
- 所有数据清洗操作都会在 `src/data_cleaning.py` 与 `notebooks/02_data_cleaning.ipynb` 中留有完整记录。
