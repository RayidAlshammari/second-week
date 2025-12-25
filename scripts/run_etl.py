import sys
import logging
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bootcamp_data.config import ETLConfig
from bootcamp_data.etl import run_etl


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def download_kaggle_data() -> None:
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

        raw_dir = ROOT / "data" / "raw"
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

    except Exception as e:
        print(f"\n❌ Error downloading data from Kaggle: {e}")
        print("\nPlease ensure:")
        print("  1. You have kagglehub installed: pip install kagglehub")
        print("  2. Your Kaggle credentials are configured")
        print("  3. You have internet connection")
        sys.exit(1)


def main() -> None:
    setup_logging()

    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*10 + "SDAIA Week 2 - Coffee Sales ETL Pipeline" + " "*17 + "║")
    print("╚" + "="*68 + "╝\n")

    download_kaggle_data()

    cfg = ETLConfig.default()

    if not cfg.raw_sales.exists():
        print(f"❌ Error: Raw sales file not found at {cfg.raw_sales}")
        print("Please run the download step or check your data directory.")
        sys.exit(1)

    try:
        run_etl(cfg)
    except Exception as e:
        logging.error(f"ETL pipeline failed: {e}", exc_info=True)
        sys.exit(1)

    print("\nETL pipeline completed successfully!")
    print(f"\nOutputs:")
    print(f"Analytics table: {cfg.out_analytics}")
    print(f"Clean sales:     {cfg.out_sales_clean}")
    print(f"Run metadata:    {cfg.run_meta}")
    print("\nNext steps:")
    print("  1. Review the processed data in data/processed/")
    print("  2. Run the EDA notebook: jupyter notebook notebooks/eda.ipynb")
    print()


if __name__ == "__main__":
    main()
