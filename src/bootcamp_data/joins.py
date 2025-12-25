from typing import Union, List, Tuple, Optional
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def safe_left_join(
    left: pd.DataFrame,
    right: pd.DataFrame,
    on: Union[str, List[str]],
    validate: str = "many_to_one",
    suffixes: Tuple[str, str] = ("", "_right")
) -> pd.DataFrame:

    n_left = len(left)
    n_right = len(right)

    logger.info(f"Left joining {n_left:,} rows with {n_right:,} rows on {on}")
    logger.info(f"  Validation: {validate}")

    result = left.merge(
        right,
        on=on,
        how="left",
        validate=validate,
        suffixes=suffixes
    )

    n_result = len(result)

    if n_result != n_left:
        logger.warning(
            f"  ⚠ Row count changed: {n_left:,} → {n_result:,} "
            f"(possible cartesian product)"
        )
    else:
        logger.info(f"  ✓ Row count preserved: {n_result:,}")

    if "_merge" not in result.columns:
        right_cols = [c for c in right.columns if c not in on]
        if right_cols:
            sample_col = right_cols[0] + suffixes[1] if right_cols[0] in left.columns else right_cols[0]
            if sample_col in result.columns:
                n_unmatched = result[sample_col].isna().sum()
                if n_unmatched > 0:
                    logger.warning(
                        f"  ⚠ {n_unmatched:,} rows from left had no match in right "
                        f"({n_unmatched/n_left*100:.1f}%)"
                    )

    logger.info(f"  ✓ Join complete: {len(result):,} rows × {len(result.columns)} columns")

    return result


def safe_inner_join(
    left: pd.DataFrame,
    right: pd.DataFrame,
    on: Union[str, List[str]],
    validate: str = "many_to_one",
    suffixes: Tuple[str, str] = ("", "_right")
) -> pd.DataFrame:
    
    n_left = len(left)
    n_right = len(right)

    logger.info(f"Inner joining {n_left:,} rows with {n_right:,} rows on {on}")

    result = left.merge(
        right,
        on=on,
        how="inner",
        validate=validate,
        suffixes=suffixes
    )

    n_result = len(result)
    pct_kept = n_result / n_left * 100

    logger.info(
        f"  ✓ Join complete: {n_result:,} rows ({pct_kept:.1f}% of left retained)"
    )

    return result
