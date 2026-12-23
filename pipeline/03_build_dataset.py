"""Step 3: merge the Bloomberg FY2025 financials with the AI Disclosure Index.

Output: data/processed/analysis_dataset.csv. Skipped without the licensed Bloomberg files (see data/README.md).
"""
from aidi import dataset
from aidi.config import BLOOMBERG_DIR, DATASET, ROOT


def main():
    if not BLOOMBERG_DIR.exists():
        print(f"skipped: {BLOOMBERG_DIR.relative_to(ROOT)} not found (licensed Bloomberg data, see data/README.md)")
        return
    d = dataset.build()
    DATASET.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(DATASET, index=False)
    missing = d.isna().sum()
    print(f"{len(d)} banks -> {DATASET.relative_to(ROOT)}; missing values: {missing[missing > 0].to_dict()}")


if __name__ == "__main__":
    main()
