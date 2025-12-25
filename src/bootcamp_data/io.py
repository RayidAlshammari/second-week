from pathlib import Path
from typing import Union
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def read_csv(path: Union[str, Path], **kwargs) -> pd.DataFrame:
    
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    logger.info(f"Reading CSV from {path}")
    df = pd.read_csv(path, **kwargs)
    logger.info(f"  ✓ Loaded {len(df):,} rows × {len(df.columns)} columns")

    return df


def write_parquet(df: pd.DataFrame, path: Union[str, Path], **kwargs) -> None:

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    logger.info(f"Writing Parquet to {path}")
    logger.info(f"  Shape: {len(df):,} rows × {len(df.columns)} columns")

    df.to_parquet(path, index=False, **kwargs)
    logger.info(f"  ✓ Written successfully")


def read_parquet(path: Union[str, Path], **kwargs) -> pd.DataFrame:

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Parquet file not found: {path}")

    logger.info(f"Reading Parquet from {path}")
    df = pd.read_parquet(path, **kwargs)
    logger.info(f"  ✓ Loaded {len(df):,} rows × {len(df.columns)} columns")

    return df
