"""Step 2: count AI keywords and compute the AI Disclosure Index per bank.

Input:  data/interim/text/ (step 1)
Output: results/{hits,scores,term_stats}.csv (main index) and results/ci/ (case-insensitive variant)
Inductive terms found in fewer than INDUCTIVE_MIN_BANKS banks are dropped after a first pass, then
everything is counted again, because dropping a term can change which of two overlapping matches wins.
"""
import pandas as pd

from aidi.config import INTERIM_DIR, RESULTS_DIR
from aidi.index import hits_in, load_catalogue, score, term_stats
from aidi.text import count_words

HIT_COLUMNS = ["bank", "file", "page", "term_id", "keyword", "category", "context"]


def count(manifest, terms, dropped=frozenset()):
    rows, words = [], {}
    for bank in manifest.bank:
        pages = pd.read_csv(INTERIM_DIR / "text" / f"{bank}.csv.gz", keep_default_na=False)
        words[bank] = 0
        for page in pages.itertuples(index=False):
            words[bank] += count_words(page.text)
            rows += [dict(bank=bank, file=page.file, page=page.page, term_id=h.term_id, keyword=h.keyword,
                          category=h.category, context=h.sentence) for h in hits_in(page.text, terms, dropped)]
    return pd.DataFrame(rows, columns=HIT_COLUMNS), words


def build(manifest, out, case_insensitive=False):
    out.mkdir(parents=True, exist_ok=True)
    terms = load_catalogue(case_insensitive)
    hits, words = count(manifest, terms)
    stats, dropped = term_stats(hits)
    if dropped:
        print("dropped (inductive, below threshold):", sorted(dropped))
        hits, words = count(manifest, terms, frozenset(dropped))
    hits.to_csv(out / "hits.csv", index=False)
    score(hits, words, dict(zip(manifest.bank, manifest.files))).to_csv(out / "scores.csv", index=False)
    stats.to_csv(out / "term_stats.csv", index=False)
    print(f"{out.relative_to(RESULTS_DIR.parent)}: {len(hits)} hits, {len(words)} banks")


def main():
    manifest_file = INTERIM_DIR / "text" / "manifest.csv"
    if not manifest_file.exists():
        print("skipped: no extracted text (run step 1 with the reports); using shipped results/")
        return
    manifest = pd.read_csv(manifest_file)
    build(manifest, RESULTS_DIR)
    build(manifest, RESULTS_DIR / "ci", case_insensitive=True)


if __name__ == "__main__":
    main()
