"""
bootcamp_data - Coffee Sales ETL + EDA Package

Production-ready data engineering workflow for SDAIA Bootcamp Week 2.
"""

__version__ = "1.0.0"

from .config import ETLConfig
from .etl import run_etl, load_inputs, transform, load_outputs
from .cli import run_etl_cli, run_eda_cli

__all__ = [
    "ETLConfig",
    "run_etl",
    "load_inputs",
    "transform",
    "load_outputs",
    "run_etl_cli",
    "run_eda_cli",
]
