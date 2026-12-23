"""Step 1: extract and clean the text of every annual report in the sample.

Output: data/interim/text/<bank>.csv.gz (bank, file, page, text) and data/interim/text/manifest.csv.
The reports are not distributed (several GB); without data/raw/reports/ this step is skipped
and the shipped results/hits.csv and results/scores.csv are used.
"""
import hashlib

import pandas as pd

from aidi.config import INTERIM_DIR, META_DIR, REPORTS_DIR
from aidi.index import NARRATIVE_ONLY, report_files, sample_banks
from aidi.text import clean, pages_of


def warn_if_changed(files):
    """Warn if a report differs from the version used in the thesis (report_checksums.csv)."""
    reference = pd.read_csv(META_DIR / "report_checksums.csv").set_index("file").sha256
    for f in files:
        if f.name in reference and hashlib.sha256(f.read_bytes()).hexdigest() != reference[f.name]:
            print(f"  warning: {f.name} differs from the version used in the thesis")


def main():
    if not REPORTS_DIR.parent.exists():
        print(f"skipped: {REPORTS_DIR.parent} not found (annual reports are not distributed)")
        return
    out = INTERIM_DIR / "text"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for bank in sample_banks():
        files = report_files(bank)
        warn_if_changed(files)
        pages = [dict(bank=bank, file=f.name, page=i, text=clean(raw))
                 for f in files for i, raw in enumerate(pages_of(f), 1)]
        pd.DataFrame(pages, columns=["bank", "file", "page", "text"]).to_csv(out / f"{bank}.csv.gz", index=False)
        manifest.append(dict(bank=bank, files="+".join(f.name for f in files), narrative_only=bank in NARRATIVE_ONLY))
        print(f"{bank:10} {len(pages):>5} pages")
    pd.DataFrame(manifest).to_csv(out / "manifest.csv", index=False)


if __name__ == "__main__":
    main()
