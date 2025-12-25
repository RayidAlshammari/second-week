from typing import List, Union
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def require_columns(df: pd.DataFrame, cols: List[str], name: str = "DataFrame") -> None:
    missing = set(cols) - set(df.columns)
    if missing:
        raise ValueError(
            f"{name} is missing required columns: {sorted(missing)}\n"
            f"Available columns: {sorted(df.columns.tolist())}"
        )
    logger.info(f"✓ {name} has all required columns ({len(cols)} checked)")


def assert_non_empty(df: pd.DataFrame, name: str = "df") -> None:
    
    if len(df) == 0:
        raise ValueError(f"{name} is empty (0 rows)")
    logger.info(f"✓ {name} is non-empty ({len(df):,} rows)")


def assert_unique_key(df: pd.DataFrame, key: Union[str, List[str]], name: str = "df") -> None:

    key_cols = [key] if isinstance(key, str) else key
    require_columns(df, key_cols, name)

    n_rows = len(df)
    n_unique = df[key_cols].drop_duplicates().shape[0]

    if n_rows != n_unique:
        duplicates = n_rows - n_unique
        raise ValueError(
            f"{name} key {key_cols} is not unique: "
            f"{duplicates:,} duplicate rows found ({duplicates/n_rows*100:.1f}%)"
        )
    logger.info(f"✓ {name} key {key_cols} is unique")


def assert_in_range(
    s: pd.Series,
    lo: float,
    hi: float,
    name: str = "series",
    allow_na: bool = True
) -> None:

    if not allow_na and s.isna().any():
        n_missing = s.isna().sum()
        raise ValueError(
            f"{name} contains {n_missing:,} missing values ({n_missing/len(s)*100:.1f}%) "
            f"but allow_na=False"
        )

    valid = s.dropna()
    if len(valid) == 0:
        logger.warning(f"⚠ {name} has no non-null values to check range")
        return

    out_of_range = (valid < lo) | (valid > hi)
    if out_of_range.any():
        n_bad = out_of_range.sum()
        bad_vals = valid[out_of_range]
        raise ValueError(
            f"{name} has {n_bad:,} values out of range [{lo}, {hi}] "
            f"({n_bad/len(valid)*100:.1f}%)\n"
            f"  Min: {bad_vals.min()}, Max: {bad_vals.max()}\n"
            f"  Examples: {bad_vals.head(5).tolist()}"
        )

    logger.info(f"✓ {name} all values in range [{lo}, {hi}] (n={len(valid):,})")


def missingness_report(df: pd.DataFrame, name: str = "DataFrame") -> pd.DataFrame:
    missing_counts = df.isna().sum()
    missing_pct = (missing_counts / len(df) * 100).round(2)

    report = pd.DataFrame({
        "column": df.columns,
        "n_missing": missing_counts.values,
        "pct_missing": missing_pct.values,
        "dtype": df.dtypes.values
    })

    report = report[report["n_missing"] > 0].sort_values("n_missing", ascending=False)

    if len(report) == 0:
        logger.info(f"✓ {name} has no missing values")
    else:
        logger.info(f"Missing values in {name}:")
        for _, row in report.iterrows():
            logger.info(
                f"  {row['column']}: {row['n_missing']:,} ({row['pct_missing']:.1f}%)"
            )

    return report


def log_basic_stats(df: pd.DataFrame, name: str = "DataFrame") -> None:
    logger.info(f"\n{'='*60}")
    logger.info(f"{name} Summary")
    logger.info(f"{'='*60}")
    logger.info(f"  Shape: {len(df):,} rows × {len(df.columns)} columns")
    logger.info(f"  Memory: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    logger.info(f"  Columns: {', '.join(df.columns.tolist())}")

    # Data types
    dtype_counts = df.dtypes.value_counts()
    logger.info(f"  Dtypes:")
    for dtype, count in dtype_counts.items():
        logger.info(f"    {dtype}: {count}")

    # Missing values
    total_missing = df.isna().sum().sum()
    if total_missing > 0:
        logger.info(f"  Total missing values: {total_missing:,}")
    else:
        logger.info(f"  ✓ No missing values")

    logger.info(f"{'='*60}\n")
