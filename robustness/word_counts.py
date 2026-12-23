"""Robustness: word counts of the PDF reports recounted with a second extraction tool (pdftotext, Poppler).

The keyword hits stay unchanged; only the word count, the denominator of the AIDI, is replaced for banks whose
report is a PDF. Banks with an XHTML report keep their word count.
Needs the annual reports (data/raw/reports/), the analysis dataset and the command pdftotext.
Output: results/word_counts.csv (one row per PDF report), results/robustness_word_counts.csv
"""
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from aidi import index, text
from aidi.config import DATASET, RESULTS_DIR
from aidi.models import BASE, fit

THRESHOLD = 2  # difference in per cent that is reported in Section 4.2


def pdftotext_words(path):
    raw = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True, check=True).stdout
    return text.count_words(text.clean(raw.decode("utf-8", errors="ignore")))


def compare(scores):
    """Word counts of both tools for the banks whose report consists of PDF files only."""
    files = {bank: index.report_files(bank) for bank in scores.bank}
    pdf = scores[[all(f.suffix == ".pdf" for f in files[b]) for b in scores.bank]]
    with ThreadPoolExecutor(6) as pool:
        words = list(pool.map(lambda b: sum(pdftotext_words(f) for f in files[b]), pdf.bank))
    out = pdf[["bank", "words"]].rename(columns={"words": "words_pypdf"}).assign(words_pdftotext=words)
    return out.assign(diff_pct=(100 * (out.words_pdftotext / out.words_pypdf - 1)).round(2))


def estimate(counts):
    d = pd.read_csv(DATASET)
    ratio = d.bank.map(counts.set_index("bank").eval("words_pypdf / words_pdftotext")).fillna(1)
    original = d.AIDI
    r = fit(BASE, d.assign(AIDI=original * ratio))
    lo, hi = r.conf_int().loc["AIDI"]
    return dict(spec="Word counts from pdftotext", pdf_reports=len(counts),
                n_above_threshold=int((counts.diff_pct.abs() > THRESHOLD).sum()),
                corr_with_original=original.corr(original * ratio), coef=r.params["AIDI"], se=r.bse["AIDI"],
                p=r.pvalues["AIDI"], ci_lo=lo, ci_hi=hi, n=int(r.nobs))


def main():
    counts = compare(pd.read_csv(RESULTS_DIR / "scores.csv"))
    counts.to_csv(RESULTS_DIR / "word_counts.csv", index=False)
    result = pd.DataFrame([estimate(counts)])
    result.to_csv(RESULTS_DIR / "robustness_word_counts.csv", index=False)
    print(counts[counts.diff_pct.abs() > THRESHOLD].sort_values("diff_pct").to_string(index=False))
    print(result.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
