# Week 2: Coffee Sales ETL + Advanced EDA

**SDAIA AI Bootcamp - Week 2 Project**

Production-ready offline-first ETL pipeline with advanced exploratory data analysis for Saudi coffee sales data.

---

## 📋 Project Overview

This project implements a complete data engineering workflow:

1. **Automated Data Download** from Kaggle
2. **Production ETL Pipeline** with quality checks, transformations, and feature engineering
3. **Advanced Business Intelligence** with 15+ visualizations and statistical analysis
4. **Customer Segmentation** using RFM analysis
5. **Statistical Testing** using bootstrap confidence intervals

---

## 🏗️ Project Structure

```
.
├── data/
│   ├── raw/                    # Downloaded from Kaggle (auto-download)
│   ├── cache/                  # Future API data cache
│   ├── processed/              # ETL outputs (Parquet files)
│   └── external/               # External data sources
│
├── src/
│   └── bootcamp_data/
│       ├── __init__.py
│       ├── config.py           # Paths configuration
│       ├── io.py               # Read/Write helpers
│       ├── quality.py          # Data quality checks (fail-fast)
│       ├── transforms.py       # Cleaning & feature engineering
│       ├── joins.py            # Safe join helpers
│       └── etl.py              # Main ETL pipeline
│
├── scripts/
│   └── run_etl.py              # CLI entry point
│
├── notebooks/
│   └── eda.ipynb               # Advanced EDA notebook
│
├── reports/
│   ├── figures/                # Exported PNG charts (15+)
│   └── summary.md              # Written findings
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Run ETL Pipeline

```bash
python scripts/run_etl.py
```

This will:
1. ✅ Download dataset from Kaggle automatically
2. ✅ Run quality checks (columns, non-empty, ranges)
3. ✅ Clean and transform data
4. ✅ Engineer time-based features
5. ✅ Detect and flag outliers
6. ✅ Output processed data to `data/processed/`

**Outputs:**
- `data/processed/analytics_table.parquet` - Final analytics table
- `data/processed/sales_clean.parquet` - Cleaned sales data
- `data/processed/_run_meta.json` - Run metadata with stats

### 3. Run Advanced EDA

```bash
jupyter notebook notebooks/eda.ipynb
```

Run all cells to generate:
- 15+ business intelligence visualizations
- Bootstrap confidence interval analysis
- RFM customer segmentation
- Product/geographic benchmarking
- Revenue optimization insights

All figures are auto-exported to `reports/figures/`

---

## 📊 Dataset

**Source:** [Kaggle - Coffee Bean Sales Dataset](https://www.kaggle.com/datasets/halaturkialotaibi/coffee-bean-sales-dataset)

**Automatic Download:** The ETL script downloads the dataset automatically using `kagglehub`

**Columns:**
- `Date` - Transaction date
- `Customer_ID` - Unique customer identifier
- `City` - Saudi city
- `Category` - Product category
- `Product` - Coffee product name
- `Unit Price` - Price per unit
- `Quantity` - Number of units
- `Sales Amount` - Subtotal before discount
- `Used_Discount` - Boolean flag
- `Discount_Amount` - Discount value
- `Final Sales` - Final transaction value

---

## 🔧 ETL Pipeline Components

### **quality.py** - Data Quality Checks
```python
require_columns(df, cols)           # Check columns exist
assert_non_empty(df, name="df")     # Check has rows
assert_unique_key(df, key)          # Check key unique
assert_in_range(s, lo, hi, name)    # Range checks
missingness_report(df)              # Missing values table
```

### **transforms.py** - Data Transformations

**Day 1 - Schema:**
```python
enforce_schema(df, schema)          # Cast dtypes safely
```

**Day 2 - Cleaning:**
```python
add_missing_flags(df, cols)         # *_isna flags
normalize_text(s)                   # .strip().lower()
apply_mapping(s, mapping)           # Map categories
dedupe_keep_latest(df, keys, ts)    # Remove duplicates
```

**Day 3 - Time & Features:**
```python
parse_datetime(df, col, utc=True)   # Parse dates
add_time_parts(df, ts_col)          # year, month, dow, hour
iqr_bounds(s, k=1.5)                # Outlier bounds
add_outlier_flag(df, col, k=1.5)    # is_outlier flag
winsorize(s, lower=0.01, upper=0.99) # Cap extremes
```

### **etl.py** - Main Pipeline

```python
@dataclass(frozen=True)
class ETLConfig:
    root: Path
    raw_sales: Path              # Kaggle CSV
    out_sales_clean: Path        # Cleaned sales
    out_analytics: Path          # Final analytics table
    run_meta: Path               # _run_meta.json

def run_etl(cfg: ETLConfig) -> None:
    # EXTRACT
    sales_raw = load_inputs(cfg)

    # TRANSFORM
    analytics = transform(sales_raw)

    # LOAD
    load_outputs(analytics=analytics, cfg=cfg)
    write_run_meta(cfg, sales_raw, analytics)
```

---

## 📈 Advanced EDA Components

### 1. **Temporal Analysis**
- Daily revenue trends
- Monthly seasonality patterns
- Day-of-week analysis

### 2. **Geographic Benchmarking**
- Revenue by city
- City performance matrix (AOV vs Volume)
- Geographic concentration risk

### 3. **Product Performance**
- Revenue by product
- Pareto analysis (80/20 rule)
- Product mix optimization

### 4. **⭐ Discount Effectiveness**
- Bootstrap confidence intervals (10,000 iterations)
- Statistical significance testing
- ROI calculation

### 5. **⭐ Customer Segmentation (RFM)**
- Recency, Frequency, Monetary scoring
- 5 customer segments:
  - Champions
  - Loyal
  - Potential Loyalist
  - At Risk
  - Lost
- Segment-based revenue analysis

### 6. **Outlier Analysis**
- IQR-based outlier detection
- Impact on revenue
- Geographic distribution of outliers

### 7. **KPI Dashboard**
- Total Revenue
- Average Order Value (AOV)
- Customer Lifetime Value (CLV)
- Retention Rate
- Discount Usage Rate

---

## 📝 Key Findings Preview

> Full findings in [reports/summary.md](reports/summary.md)

1. **Geographic Concentration Risk**: Top 3 cities account for XX% of revenue
2. **Discount Strategy Ineffective**: Bootstrap CI shows no significant uplift
3. **Product Portfolio Limited**: Only 5 products - expansion opportunity
4. **Strong Customer Loyalty**: 30%+ repeat customers
5. **Clear Seasonality**: Peak months identified for campaign planning

---

## 🔍 Code Quality Features

- ✅ **Type hints** on all functions
- ✅ **Fail-fast** quality checks with clear error messages
- ✅ **Idempotent** pipeline (safe to rerun)
- ✅ **Comprehensive logging** with row counts at each step
- ✅ **No hardcoded paths** (uses config.py)
- ✅ **Parquet outputs** for efficient storage
- ✅ **Run metadata** tracking for reproducibility

---

## 📦 Dependencies

```txt
pandas>=2.0.0
pyarrow>=12.0.0
plotly>=5.14.0
kaleido>=0.2.1
kagglehub>=0.2.0
scipy>=1.11.0
numpy>=1.24.0
jupyter>=1.0.0
```

---

## 🎯 Validation Checklist

**ETL Pipeline:**
- [x] `python scripts/run_etl.py` runs without errors
- [x] `data/processed/analytics_table.parquet` created
- [x] `data/processed/_run_meta.json` contains all required fields
- [x] Logging shows row counts at each step

**Code Quality:**
- [x] All functions have type hints
- [x] All quality checks have clear error messages
- [x] No hardcoded paths (uses config.py)
- [x] Idempotent outputs (safe to rerun)

**EDA Notebook:**
- [x] 15+ visualizations exported
- [x] Bootstrap CI analysis complete
- [x] RFM segmentation implemented
- [x] KPI benchmarks calculated
- [x] All cells run top-to-bottom without errors

**Documentation:**
- [x] README explains setup + run
- [x] summary.md has findings + caveats
- [x] All figures have descriptive filenames

---

## 🤝 Contributing

This is a bootcamp project. For questions or suggestions, please reach out to the course instructors.

---

## 📄 License

Educational project for SDAIA AI Bootcamp - Week 2

---

## 🙏 Acknowledgments

- **SDAIA** for the AI Bootcamp curriculum
- **Kaggle** for the Coffee Bean Sales Dataset
- **Hala Turkialotaibi** for dataset creation

---

**Built with ❤️ for SDAIA Week 2**
