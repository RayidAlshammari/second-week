from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)


def enforce_schema(df: pd.DataFrame, schema: Dict[str, str]) -> pd.DataFrame:
    df = df.copy()

    for col, dtype in schema.items():
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found in DataFrame")

        try:
            df[col] = df[col].astype(dtype)
            logger.debug(f"  ✓ Cast {col} to {dtype}")
        except Exception as e:
            raise ValueError(f"Failed to cast {col} to {dtype}: {e}")

    logger.info(f"✓ Enforced schema for {len(schema)} columns")
    return df



def add_missing_flags(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    df = df.copy()

    for col in cols:
        if col not in df.columns:
            logger.warning(f"Column '{col}' not found, skipping missing flag")
            continue

        flag_col = f"{col}_isna"
        df[flag_col] = df[col].isna()
        n_missing = df[flag_col].sum()

        if n_missing > 0:
            logger.info(f"  {col}: {n_missing:,} missing ({n_missing/len(df)*100:.1f}%)")

    logger.info(f"✓ Added missing flags for {len(cols)} columns")
    return df


def normalize_text(s: pd.Series, strip: bool = True, lower: bool = True) -> pd.Series:

    result = s.copy()

    if strip:
        result = result.str.strip()

    if lower:
        result = result.str.lower()

    return result


def apply_mapping(
    s: pd.Series,
    mapping: Dict[str, str],
    default: Optional[str] = None
) -> pd.Series:
    
    if default is None:
        result = s.map(mapping).fillna(s)
    else:
        result = s.map(mapping).fillna(default)

    n_mapped = (result != s).sum()
    logger.info(f"  Mapped {n_mapped:,} values using provided mapping")

    return result


def dedupe_keep_latest(
    df: pd.DataFrame,
    keys: List[str],
    ts_col: str
) -> pd.DataFrame:


    n_before = len(df)

    df_sorted = df.sort_values(ts_col, ascending=False)
    df_deduped = df_sorted.drop_duplicates(subset=keys, keep="first")

    n_after = len(df_deduped)
    n_removed = n_before - n_after

    if n_removed > 0:
        logger.info(
            f"  Removed {n_removed:,} duplicates on {keys} "
            f"({n_removed/n_before*100:.1f}%), kept latest by {ts_col}"
        )
    else:
        logger.info(f"  No duplicates found on {keys}")

    return df_deduped.reset_index(drop=True)



def parse_datetime(
    df: pd.DataFrame,
    col: str,
    utc: bool = True,
    errors: str = "coerce"
) -> pd.DataFrame:


    df = df.copy()

    n_before_missing = df[col].isna().sum()

    df[col] = pd.to_datetime(df[col], utc=utc, errors=errors)

    n_after_missing = df[col].isna().sum()
    n_failed = n_after_missing - n_before_missing

    if n_failed > 0:
        logger.warning(
            f"  ⚠ Failed to parse {n_failed:,} dates in {col} "
            f"({n_failed/len(df)*100:.1f}%)"
        )
    else:
        logger.info(f"  ✓ Parsed {col} to datetime (all valid)")

    return df


def add_time_parts(df: pd.DataFrame, ts_col: str) -> pd.DataFrame:
    df = df.copy()

    if not pd.api.types.is_datetime64_any_dtype(df[ts_col]):
        raise ValueError(f"Column '{ts_col}' must be datetime type")

    dt = df[ts_col].dt

    df["year"] = dt.year
    df["month"] = dt.month
    df["day"] = dt.day
    df["day_of_week"] = dt.dayofweek  # Monday=0, Sunday=6
    df["hour"] = dt.hour
    df["quarter"] = dt.quarter

    logger.info(f"✓ Added time parts from {ts_col}: year, month, day, day_of_week, hour, quarter")

    return df


def iqr_bounds(s: pd.Series, k: float = 1.5) -> Tuple[float, float]:
    valid = s.dropna()

    if len(valid) == 0:
        logger.warning("  Series has no valid values for IQR calculation")
        return (np.nan, np.nan)

    q1 = valid.quantile(0.25)
    q3 = valid.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - k * iqr
    upper = q3 + k * iqr

    return (lower, upper)


def add_outlier_flag(
    df: pd.DataFrame,
    col: str,
    k: float = 1.5,
    flag_col: Optional[str] = None
) -> pd.DataFrame:

    df = df.copy()

    if flag_col is None:
        flag_col = f"{col}_is_outlier"

    lower, upper = iqr_bounds(df[col], k=k)

    if pd.isna(lower) or pd.isna(upper):
        df[flag_col] = False
        logger.warning(f"  Could not calculate outliers for {col}")
        return df

    df[flag_col] = (df[col] < lower) | (df[col] > upper)
    n_outliers = df[flag_col].sum()

    logger.info(
        f"  {col}: {n_outliers:,} outliers detected "
        f"({n_outliers/len(df)*100:.1f}%) [bounds: {lower:.2f}, {upper:.2f}]"
    )

    return df


def winsorize(
    s: pd.Series,
    lower: float = 0.01,
    upper: float = 0.99
) -> pd.Series:
   
    result = s.copy()

    lower_val = s.quantile(lower)
    upper_val = s.quantile(upper)

    n_lower = (result < lower_val).sum()
    n_upper = (result > upper_val).sum()

    result = result.clip(lower=lower_val, upper=upper_val)

    if n_lower + n_upper > 0:
        logger.info(
            f"  Winsorized {n_lower:,} values at lower bound ({lower_val:.2f}) "
            f"and {n_upper:,} values at upper bound ({upper_val:.2f})"
        )

    return result



def create_categorical(df: pd.DataFrame, col: str, ordered: bool = False) -> pd.DataFrame:

    df = df.copy()
    df[col] = df[col].astype("category")

    n_categories = df[col].nunique()
    logger.info(f"  ✓ Converted {col} to categorical ({n_categories} categories)")

    return df
