#!/usr/bin/env python3
"""
CLI entry points for Coffee Sales ETL + EDA

This module provides command-line interfaces for:
- Running the full ETL pipeline (coffee-etl)
- Launching the EDA Jupyter notebook (coffee-eda)
"""

import sys
import logging
import subprocess
from pathlib import Path

from .config import ETLConfig
from .etl import run_etl


def setup_logging() -> None:
    """Configure logging for CLI commands."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def download_kaggle_data(root: Path) -> None:
    """
    Download Coffee Sales dataset from Kaggle.

    Args:
        root: Project root directory
    """
    import kagglehub
    import shutil

    print("\n" + "="*70)
    print("Downloading dataset from Kaggle...")
    print("="*70)

    try:
        kaggle_path = kagglehub.dataset_download(
            "halaturkialotaibi/coffee-bean-sales-dataset"
        )
        print(f"✓ Downloaded to: {kaggle_path}")

        raw_dir = root / "data" / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)

        sales_file = Path(kaggle_path) / "DatasetForCoffeeSales2.csv"
        if not sales_file.exists():
            raise FileNotFoundError(
                f"Sales file not found in {kaggle_path}\n"
                f"Expected: DatasetForCoffeeSales2.csv"
            )

        target_file = raw_dir / "coffee_sales.csv"
        shutil.copy(sales_file, target_file)
        print(f"✓ Dataset copied to {target_file}")

        geo_file = Path(kaggle_path) / "saudi_cities_geocoding.csv"
        if geo_file.exists():
            target_geo = raw_dir / "saudi_cities_geocoding.csv"
            shutil.copy(geo_file, target_geo)
            print(f"✓ Geocoding data copied to {target_geo}")

        print("="*70 + "\n")

    except ImportError:
        print("\n❌ Error: kagglehub not installed")
        print("Install with: pip install kagglehub")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error downloading from Kaggle: {e}")
        print("\nPlease ensure:")
        print("  1. You have kagglehub installed: pip install kagglehub")
        print("  2. Your Kaggle credentials are configured")
        print("  3. You have internet connection")
        sys.exit(1)


def run_etl_cli() -> None:
    """
    CLI entry point for running the full ETL pipeline.

    Usage:
        coffee-etl              # Run with default config
        uvx coffee-etl          # Run via uvx
    """
    setup_logging()

    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "SDAIA Week 2 - Coffee Sales ETL Pipeline" + " "*17 + "║")
    print("╚" + "="*68 + "╝\n")

    # Use current working directory for uvx compatibility
    root = Path.cwd()
    cfg = ETLConfig(
        root=root,
        raw_sales=root / "data" / "raw" / "coffee_sales.csv",
        out_sales_clean=root / "data" / "processed" / "sales_clean.parquet",
        out_analytics=root / "data" / "processed" / "analytics_table.parquet",
        run_meta=root / "data" / "processed" / "_run_meta.json",
    )

    # Download data if not present
    if not cfg.raw_sales.exists():
        print("📥 Raw data not found. Downloading from Kaggle...")
        download_kaggle_data(cfg.root)

    # Run ETL pipeline
    try:
        run_etl(cfg)
    except Exception as e:
        logging.error(f"ETL pipeline failed: {e}", exc_info=True)
        sys.exit(1)

    print("\n✅ ETL pipeline completed successfully!")
    print(f"\n📊 Outputs:")
    print(f"  • Analytics table: {cfg.out_analytics}")
    print(f"  • Clean sales:     {cfg.out_sales_clean}")
    print(f"  • Run metadata:    {cfg.run_meta}")
    print("\n📈 Next steps:")
    print("  1. Review the processed data in data/processed/")
    print("  2. Run the EDA notebook: coffee-eda")
    print("     or: jupyter notebook notebooks/eda.ipynb")
    print()


def run_eda_cli() -> None:
    """
    CLI entry point for launching the EDA Jupyter notebook.

    Usage:
        coffee-eda              # Launch notebook
        uvx coffee-eda          # Launch via uvx
    """
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "Coffee Sales - EDA Notebook" + " "*26 + "║")
    print("╚" + "="*68 + "╝\n")

    # Use current working directory for uvx compatibility
    root = Path.cwd()
    cfg = ETLConfig(
        root=root,
        raw_sales=root / "data" / "raw" / "coffee_sales.csv",
        out_sales_clean=root / "data" / "processed" / "sales_clean.parquet",
        out_analytics=root / "data" / "processed" / "analytics_table.parquet",
        run_meta=root / "data" / "processed" / "_run_meta.json",
    )
    notebook_path = root / "notebooks" / "eda.ipynb"

    # Check if processed data exists
    if not cfg.out_analytics.exists():
        print("⚠️  Warning: Processed data not found!")
        print(f"   Expected: {cfg.out_analytics}")
        print("\n💡 Run the ETL pipeline first:")
        print("   coffee-etl")
        print()

        response = input("Do you want to run the ETL pipeline now? [y/N]: ").strip().lower()
        if response == 'y':
            run_etl_cli()
        else:
            print("\n❌ Cancelled. Run 'coffee-etl' first.")
            sys.exit(1)

    # Check if notebook exists
    if not notebook_path.exists():
        print(f"❌ Error: Notebook not found at {notebook_path}")
        sys.exit(1)

    # Launch Jupyter notebook
    print(f"📓 Launching notebook: {notebook_path}")
    print("   Press Ctrl+C to stop the notebook server\n")

    try:
        subprocess.run(
            ["jupyter", "notebook", str(notebook_path)],
            cwd=str(cfg.root),
            check=True
        )
    except KeyboardInterrupt:
        print("\n\n✅ Notebook server stopped.")
    except FileNotFoundError:
        print("\n❌ Error: Jupyter not installed")
        print("Install with: pip install jupyter")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error launching notebook: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Allow running as script for testing
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "eda":
        run_eda_cli()
    else:
        run_etl_cli()
