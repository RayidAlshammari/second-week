from pathlib import Path
from dataclasses import dataclass


ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass(frozen=True)
class ETLConfig:
    root: Path
    raw_sales: Path
    out_sales_clean: Path
    out_analytics: Path
    run_meta: Path

    @classmethod
    def default(cls) -> "ETLConfig":
        root = ROOT
        data_dir = root / "data"

        return cls(
            root=root,
            raw_sales=data_dir / "raw" / "coffee_sales.csv",
            out_sales_clean=data_dir / "processed" / "sales_clean.parquet",
            out_analytics=data_dir / "processed" / "analytics_table.parquet",
            run_meta=data_dir / "processed" / "_run_meta.json",
        )


def get_config() -> ETLConfig:
    return ETLConfig.default()
