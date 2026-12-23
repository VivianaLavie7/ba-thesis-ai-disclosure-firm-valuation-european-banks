"""Robustness: the AIDI recounted with corrected counting rules, alone and combined.

1 an abbreviation in brackets after its long form is not counted again; 2 "A.I." does not match inside "A.I.E";
3 commas also end the context clause; 4 the context anchor "AI" is case-sensitive; 5 line-end hyphens are kept.
Needs the annual reports (data/raw/reports/) and the analysis dataset. Output: results/robustness_counting_rules.csv
"""
import re

import pandas as pd

from aidi import index, text
from aidi.config import DATASET, RESULTS_DIR
from aidi.models import BASE, fit

FIXES = [(), (1,), (2,), (3,), (4,), (5,), (1, 2, 3, 4, 5)]
ANCHOR_CASE_SENSITIVE = re.compile(r"\bAI\b|(?i:artificial intelligence|algorithm)")
BOUNDARY_WITH_COMMA = re.compile(index.CLAUSE_BOUNDARY.pattern + r"|,\s")


def clean_keep_hyphen(raw):
    return re.sub(r"\s+", " ", re.sub(r"(\w)-\n(\w)", r"\1-\2", raw))


def terms(fix_aie):
    """Catalogue terms; with fix_aie a term may not be followed by a letter (so "A.I." misses "A.I.E")."""
    end = r"(?!\w)" if fix_aie else r"\b"
    return [index.Term(r.term_id, r.category, re.compile(rf"\b(?:{r.pattern}){end}", 0 if r.case_sensitive else re.I),
                       r.needs_context) for r in index.read_catalogue().itertuples(index=False)]


def count(pages, fix, dropped=frozenset()):
    options = dict(skip_abbreviations=1 in fix,
                   boundary=BOUNDARY_WITH_COMMA if 3 in fix else index.CLAUSE_BOUNDARY,
                   anchor=ANCHOR_CASE_SENSITIVE if 4 in fix else index.ANCHOR)
    catalogue = terms(fix_aie=2 in fix)
    hits = pd.DataFrame([dict(bank=bank, term_id=h.term_id, category=h.category)
                         for bank, texts in pages.items() for t in texts
                         for h in index.hits_in(t, catalogue, dropped, **options)],
                        columns=["bank", "term_id", "category"])
    words = {bank: sum(text.count_words(t) for t in texts) for bank, texts in pages.items()}
    return hits, words


def estimate(raw_pages, files, fix):
    clean = clean_keep_hyphen if 5 in fix else text.clean
    pages = {bank: [clean(p) for p in raw] for bank, raw in raw_pages.items()}
    hits, words = count(pages, fix)
    _, dropped = index.term_stats(hits)
    if dropped:
        hits, words = count(pages, fix, frozenset(dropped))
    scores = index.score(hits, words, files)
    d = pd.read_csv(DATASET).rename(columns={"AIDI": "AIDI_orig"}).merge(scores[["bank", "AIDI"]], on="bank")
    r = fit(BASE, d)
    lo, hi = r.conf_int().loc["AIDI"]
    return dict(fixes="+".join(map(str, fix)) or "none", hits=len(hits), mean_aidi=scores.AIDI.mean(),
                corr_with_original=d.AIDI.corr(d.AIDI_orig), coef=r.params["AIDI"], se=r.bse["AIDI"],
                p=r.pvalues["AIDI"], ci_lo=lo, ci_hi=hi, roe=r.params["roe"], roe_p=r.pvalues["roe"],
                n=int(r.nobs), r2_adj=r.rsquared_adj)


def main():
    report_files = {bank: index.report_files(bank) for bank in index.sample_banks()}
    raw_pages = {bank: [p for f in fs for p in text.pages_of(f)] for bank, fs in report_files.items()}
    files = {bank: "+".join(f.name for f in fs) for bank, fs in report_files.items()}
    results = pd.DataFrame([estimate(raw_pages, files, fix) for fix in FIXES])
    results.to_csv(RESULTS_DIR / "robustness_counting_rules.csv", index=False)
    print(results.round(4).to_string())


if __name__ == "__main__":
    main()
