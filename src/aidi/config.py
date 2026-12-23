from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

RAW = ROOT / "data/raw"
BLOOMBERG_DIR = RAW / "bloomberg"
META_DIR = RAW / "reports_meta"
REPORTS_DIR = RAW / "reports/pdf"
ESEF_DIR = RAW / "reports/esef_xhtml"
INTERIM_DIR = ROOT / "data/interim"
PROCESSED_DIR = ROOT / "data/processed"
DATASET = PROCESSED_DIR / "analysis_dataset.csv"

RESULTS_DIR = ROOT / "results"
TABLES_DIR = ROOT / "tables"
FIGURES_DIR = ROOT / "figures"

CATALOGUE = ROOT / "catalogue/keywords.csv"

INDUCTIVE_MIN_BANKS = 3
