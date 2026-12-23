"""AI Disclosure Index: keyword matching, context rule and scores per bank.

The rules are described in the thesis (Section 3.2, Appendix A); the terms are in catalogue/keywords.csv.
"""
import re
from functools import lru_cache
from typing import NamedTuple

import pandas as pd

from aidi.config import CATALOGUE, ESEF_DIR, INDUCTIVE_MIN_BANKS, META_DIR, REPORTS_DIR

CATEGORIES = ("ai_core", "gen_ai", "ai_governance", "ai_risk_reg")

# A context term counts only if one of these appears in the same clause.
ANCHOR = re.compile(r"\bAI\b|artificial intelligence|algorithm", re.I)
# Clause boundaries: sentence end, semicolon, colon, bullet, spaced dash, "(i)" numbering.
# \uf0b7 and \uf0a7 are Symbol/Wingdings bullets, written as escapes because editors do not display them.
CLAUSE_BOUNDARY = re.compile(r"[.!?;:]\s|[•▪■●◦\uf0b7\uf0a7]|\s[–—]\s|\(\s?[ivx]{1,4}\s?\)")
CLAUSE_MAX_CHARS = 250
SENTENCE_MAX_CHARS = 300

# A35: for these two banks the annual report has no financial statements, so the English ESEF
# consolidated accounts are counted as well; two others publish only a narrative report.
EXTRA_FILES = {"ISBIR": ["ISBIR_AR2025.xhtml"], "ARIONIR": ["ARIONIR_AR2025.xhtml"]}
NARRATIVE_ONLY = {"TLVRO", "CREDIAGA"}


class Term(NamedTuple):
    term_id: str
    category: str
    regex: re.Pattern
    needs_context: bool


class Hit(NamedTuple):
    category: str
    keyword: str
    sentence: str
    term_id: str


def read_catalogue(path=CATALOGUE):
    return pd.read_csv(path, keep_default_na=False)


def load_catalogue(case_insensitive=False, path=CATALOGUE):
    """Compiled terms. Terms match as whole words; case_insensitive=True ignores the
    per-term case_sensitive flag (robustness variant)."""
    terms = []
    for r in read_catalogue(path).itertuples(index=False):
        flags = 0 if r.case_sensitive and not case_insensitive else re.I
        terms.append(Term(r.term_id, r.category, re.compile(rf"\b(?:{r.pattern})\b", flags), r.needs_context))
    return terms


def clause_around(text, start, end, boundary=CLAUSE_BOUNDARY):
    """The clause containing text[start:end], at most CLAUSE_MAX_CHARS on each side."""
    left = max(0, start - CLAUSE_MAX_CHARS)
    before = list(boundary.finditer(text[left:start]))
    after = boundary.search(text[end:end + CLAUSE_MAX_CHARS])
    clause_start = left + before[-1].end() if before else left
    clause_end = end + after.start() if after else end + CLAUSE_MAX_CHARS
    return text[clause_start:clause_end]


def sentence_around(text, start, end):
    sentence_start = max(text.rfind(". ", 0, start), 0)
    sentence_end = text.find(". ", end)
    sentence = text[sentence_start: sentence_end if sentence_end > 0 else end + SENTENCE_MAX_CHARS]
    return sentence.strip(". ")[:SENTENCE_MAX_CHARS]


def is_abbreviation_of_previous(text, previous_end, start, end):
    """True for the "AI" in "artificial intelligence (AI)": a match directly in brackets after the previous hit."""
    return (previous_end >= 0 and re.fullmatch(r"\s?\(\s?", text[previous_end:start]) is not None
            and text[end:end + 2].lstrip().startswith(")"))


def hits_in(text, terms, dropped=frozenset(), anchor=ANCHOR, boundary=CLAUSE_BOUNDARY, skip_abbreviations=False):
    """All hits in one page. Overlapping matches: the earliest start wins, and among equal starts
    the longest match. anchor, boundary and skip_abbreviations allow the corrected counting rules."""
    matches = sorted(((m.start(), m.end(), m.group(0), term) for term in terms if term.term_id not in dropped
                      for m in term.regex.finditer(text)), key=lambda x: (x[0], -(x[1] - x[0])))
    hits, previous_end = [], -1
    for start, end, keyword, term in matches:
        if start < previous_end:
            continue
        if skip_abbreviations and is_abbreviation_of_previous(text, previous_end, start, end):
            continue
        if term.needs_context and not anchor.search(clause_around(text, start, end, boundary).replace(keyword, "")):
            continue
        hits.append(Hit(term.category, keyword, sentence_around(text, start, end), term.term_id))
        previous_end = end
    return hits


def score(hits, words, files, narrative_only=NARRATIVE_ONLY):
    """Scores per bank. hits: DataFrame with bank and category; words, files: dicts keyed by
    bank, in output order. D_* = hits per 10,000 words; AIDI = sum of the four D_*."""
    rows = []
    for bank, n_words in words.items():
        counts = hits.category[hits.bank == bank].value_counts()
        row = dict(bank=bank, words=n_words, narrative_only=bank in narrative_only, files=files[bank])
        for c in CATEGORIES:
            row[f"C_{c}"] = int(counts.get(c, 0))
            row[f"D_{c}"] = round(counts.get(c, 0) / n_words * 10000, 3) if n_words else None
        row["AIDI"] = round(sum(row[f"D_{c}"] for c in CATEGORIES), 3)
        row["D_opportunities"] = round(row["D_ai_core"] + row["D_gen_ai"], 3)
        row["D_gov_risk"] = round(row["D_ai_governance"] + row["D_ai_risk_reg"], 3)
        rows.append(row)
    return pd.DataFrame(rows)


def term_stats(hits, catalogue=None, min_banks=INDUCTIVE_MIN_BANKS):
    """Hits and banks per term. Inductive terms (basis I) found in fewer than min_banks
    banks are dropped. Returns (table, set of dropped term ids)."""
    catalogue = read_catalogue() if catalogue is None else catalogue
    counts = hits.groupby("term_id").agg(hits=("bank", "size"), banks=("bank", "nunique"))
    meta = catalogue.rename(columns={"needs_context": "context_rule"})[
        ["term_id", "category", "pattern", "context_rule", "basis"]].set_index("term_id")
    stats = meta.join(counts).fillna({"hits": 0, "banks": 0})
    stats["kept"] = ~((stats.basis == "I") & (stats.banks < min_banks))
    return stats.reset_index(), set(stats.index[~stats.kept])


@lru_cache(maxsize=None)
def banks_with_english_esef():
    status = pd.read_csv(META_DIR / "report_status.csv", dtype=str).fillna("")
    tickers = status.bbg_ticker[status.english_file.str.startswith("esef")]
    return {t.replace("Equity", "").replace(" ", "") for t in tickers}


def find_report(bank):
    """The bank's FY2025 report: a PDF if there is one, otherwise its English ESEF filing."""
    pdfs = sorted(REPORTS_DIR.glob(f"{bank}_AR2025.*"))
    if pdfs:
        return pdfs[0]
    esef = ESEF_DIR / f"{bank}_AR2025.xhtml"
    return esef if bank in banks_with_english_esef() and esef.exists() else None


def report_files(bank):
    return [find_report(bank)] + [ESEF_DIR / f for f in EXTRA_FILES.get(bank, [])]


def sample_banks():
    """Main sample (A33): banks with complete Bloomberg data (reports_meta/sample.csv) and an English report."""
    return [b for b in pd.read_csv(META_DIR / "sample.csv").bank if find_report(b)]
