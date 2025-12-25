from datetime import datetime, timezone
from pathlib import Path
import json
import logging
import pandas as pd

from .config import ETLConfig
from .io import read_csv, write_parquet
from .quality import (
    require_columns,
    assert_non_empty,
    assert_in_range,
    missingness_report,
    log_basic_stats,
)
from .transforms import (
    enforce_schema,
    add_missing_flags,
    normalize_text,
    parse_datetime,
    add_time_parts,
    add_outlier_flag,
    winsorize,
)

logger = logging.getLogger(__name__)



def load_inputs(cfg: ETLConfig) -> pd.DataFrame:
    logger.info("\n" + "="*70)
    logger.info("EXTRACT: Loading raw data")
    logger.info("="*70)

    sales_raw = read_csv(cfg.raw_sales)

    # Log input stats
    log_basic_stats(sales_raw, "Raw Sales Data")

    return sales_raw



def transform(sales_raw: pd.DataFrame) -> pd.DataFrame:

    logger.info("\n" + "="*70)
    logger.info("TRANSFORM: Cleaning and feature engineering")
    logger.info("="*70)

    df = sales_raw.copy()

    logger.info("\n[1/7] Running quality checks...")

    required_cols = [
        "Date",
        "Customer_ID",
        "City",
        "Category",
        "Product",
        "Unit Price",
        "Quantity",
        "Sales Amount",
        "Used_Discount",
        "Discount_Amount",
        "Final Sales",
    ]
    require_columns(df, required_cols, "sales_raw")
    assert_non_empty(df, "sales_raw")

    logger.info("  Checking value ranges...")
    assert_in_range(df["Unit Price"], lo=0, hi=10000, name="Unit Price", allow_na=True)
    assert_in_range(df["Quantity"], lo=0, hi=1000, name="Quantity", allow_na=True)
    assert_in_range(df["Final Sales"], lo=0, hi=100000, name="Final Sales", allow_na=True)

    logger.info("\n[2/7] Enforcing schema...")

    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace(r"[^a-z0-9_]", "", regex=True)
    )
    logger.info(f"  ✓ Normalized column names: {', '.join(df.columns)}")

    numeric_schema = {
        "unit_price": "float64",
        "quantity": "float64",
        "sales_amount": "float64",
        "discount_amount": "float64",
        "final_sales": "float64",
    }
    df = enforce_schema(df, numeric_schema)

    if df["used_discount"].dtype == object:

        df["used_discount"] = (
            df["used_discount"]
            .astype(str)
            .str.lower()
            .str.strip()
            .map({"true": True, "false": False, "1": True, "0": False, "yes": True, "no": False})
        )
    df["used_discount"] = df["used_discount"].astype(bool)

    logger.info("\n[3/7] Adding missing value flags...")

    miss_report = missingness_report(df, "sales_raw")

    flag_cols = ["date", "customer_id", "city", "product", "final_sales"]
    df = add_missing_flags(df, flag_cols)

    logger.info("\n[4/7] Normalizing text columns...")

    if "customer_id" in df.columns:
        df["customer_id"] = df["customer_id"].astype(str)
        logger.info(f"  ✓ Converted customer_id to string")

    text_cols = ["city", "category", "product", "customer_id"]
    for col in text_cols:
        if col in df.columns:
            df[col] = normalize_text(df[col], strip=True, lower=True)
            logger.info(f"  ✓ Normalized {col}")

    logger.info("\n[5/7] Parsing dates and extracting time features...")

    df = parse_datetime(df, "date", utc=True, errors="coerce")
    df = add_time_parts(df, "date")

    logger.info("\n[6/7] Detecting outliers and winsorizing...")

    numeric_cols_for_outliers = ["final_sales", "quantity", "unit_price"]
    for col in numeric_cols_for_outliers:
        if col in df.columns:
            df = add_outlier_flag(df, col, k=1.5)

    df["final_sales_winsorized"] = winsorize(df["final_sales"], lower=0.01, upper=0.99)
    df["quantity_winsorized"] = winsorize(df["quantity"], lower=0.01, upper=0.99)

    logger.info("\n[7/7] Creating final analytics table...")

    analytics_cols = [
        # Identifiers
        "date",
        "customer_id",
        # Dimensions
        "city",
        "category",
        "product",
        # Time features
        "year",
        "month",
        "day",
        "day_of_week",
        "hour",
        "quarter",
        # Metrics
        "unit_price",
        "quantity",
        "sales_amount",
        "used_discount",
        "discount_amount",
        "final_sales",
        # Winsorized versions
        "final_sales_winsorized",
        "quantity_winsorized",
        # Flags
        "date_isna",
        "customer_id_isna",
        "city_isna",
        "product_isna",
        "final_sales_isna",
        "final_sales_is_outlier",
        "quantity_is_outlier",
        "unit_price_is_outlier",
    ]

    analytics_cols_present = [c for c in analytics_cols if c in df.columns]
    analytics = df[analytics_cols_present].copy()

    n_before_date_filter = len(analytics)
    analytics = analytics[~analytics["date_isna"]].copy()
    n_after_date_filter = len(analytics)
    n_dropped_bad_dates = n_before_date_filter - n_after_date_filter

    if n_dropped_bad_dates > 0:
        logger.warning(
            f"  ⚠ Dropped {n_dropped_bad_dates:,} rows with invalid dates "
            f"({n_dropped_bad_dates/n_before_date_filter*100:.1f}%)"
        )

    log_basic_stats(analytics, "Analytics Table")

    logger.info("\n" + "="*70)
    logger.info("✓ TRANSFORM COMPLETE")
    logger.info("="*70)

    return analytics



def load_outputs(*, analytics: pd.DataFrame, cfg: ETLConfig) -> None:

    logger.info("\n" + "="*70)
    logger.info("LOAD: Writing outputs")
    logger.info("="*70)

    write_parquet(analytics, cfg.out_analytics)

    write_parquet(analytics, cfg.out_sales_clean)

    logger.info("\n✓ All outputs written successfully")


def write_run_meta(cfg: ETLConfig, sales_raw: pd.DataFrame, analytics: pd.DataFrame) -> None:

    logger.info("\nWriting run metadata...")

    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "rows_in": len(sales_raw),
        "rows_out": len(analytics),
        "missing_date_after_parse": int(analytics["date_isna"].sum()) if "date_isna" in analytics else 0,
        "outliers_detected": {
            "final_sales": int(analytics["final_sales_is_outlier"].sum()) if "final_sales_is_outlier" in analytics else 0,
            "quantity": int(analytics["quantity_is_outlier"].sum()) if "quantity_is_outlier" in analytics else 0,
            "unit_price": int(analytics["unit_price_is_outlier"].sum()) if "unit_price_is_outlier" in analytics else 0,
        },
        "config": {
            "raw_sales": str(cfg.raw_sales),
            "out_analytics": str(cfg.out_analytics),
            "out_sales_clean": str(cfg.out_sales_clean),
        },
    }

    cfg.run_meta.parent.mkdir(parents=True, exist_ok=True)
    with open(cfg.run_meta, "w") as f:
        json.dump(meta, f, indent=2)

    logger.info(f"  ✓ Metadata written to {cfg.run_meta}")



def run_etl(cfg: ETLConfig) -> None:

    logger.info("\n" + "╔" + "="*68 + "╗")
    logger.info("║" + " "*15 + "COFFEE SALES ETL PIPELINE" + " "*28 + "║")
    logger.info("╚" + "="*68 + "╝")

    sales_raw = load_inputs(cfg)

    analytics = transform(sales_raw)

    load_outputs(analytics=analytics, cfg=cfg)

    write_run_meta(cfg, sales_raw, analytics)

    logger.info("\n" + "╔" + "="*68 + "╗")
    logger.info("║" + " "*20 + "ETL PIPELINE COMPLETE ✓" + " "*25 + "║")
    logger.info("╚" + "="*68 + "╝\n")
