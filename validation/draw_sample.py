"""Validation round 2: checks the context rule that was narrowed after round 1, on 50 hits.

Two parts, shuffled together so that the coder cannot tell them apart (fixed seed):
- 20 of the 114 hits that the narrower clause rule removed (14 R08, 4 V05, 2 C12, proportional to the 114):
  were they rightly removed? Round 1 is not excluded here, so one of them (BMPSIM, p. 44) had already been coded.
- 30 hits of the final index that were not in round 1: 10 R08, 5 V05 and 15 from all other terms:
  precision of the final index.
The hits removed by the clause rule are the difference between hits_sentence_rule.csv (index with the
original sentence rule, 4,804 hits) and results/hits.csv (final index).
Output in validation/round2/: coding.xlsx (filled in by the author) and key.csv (part and stratum per id).
Evaluation: evaluate.py.
"""
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

from aidi.config import RESULTS_DIR, ROOT

OUT = ROOT / "validation/round2"
ROUND1 = ROOT / "validation/round1/validation_hits_v2.xlsx"
SENTENCE_RULE = OUT / "hits_sentence_rule.csv"
SEED = 20261222
DROPPED_STRATA = [("R08", 14), ("V05", 4), ("C12", 2)]
STRATA = [("R08", 10), ("V05", 5)]
N_RANDOM = 15
CATEGORY_LABELS = {"ai_core": "AI Core", "gen_ai": "Generative AI", "ai_governance": "AI Governance",
                   "ai_risk_reg": "AI Risk / Regulation"}
HIT_COLUMNS = ["id", "bank", "file", "page", "category", "keyword", "context"]
CODING_COLUMNS = ["AI disclosure? (1/0)", "Right category? (1/0)", "Correct category (if I = 0)", "Comment"]
COLUMN_WIDTHS = [5, 11, 22, 6, 18, 20, 90, 12, 12, 18, 35]
INSTRUCTIONS = [
    "Validation round 2 – instructions (please read completely before starting)",
    "",
    f"{sum(n for _, n in DROPPED_STRATA + STRATA) + N_RANDOM} keyword hits, drawn at random (seed {SEED}). None of them was in round 1. The order is shuffled.",
    "Code each hit on its own; do not look at key.csv before all hits are coded.",
    "Read 'context'. If unclear, open the report ('file') at 'page' (.xhtml: 'page' is a text block – search with Cmd+F).",
    "",
    "Column H 'AI disclosure? (1/0)': 1 = the passage is about artificial intelligence (see sheet 'Read me first'); 0 = not about AI.",
    "Column I 'Right category? (1/0)': only if H = 1. 1 = the hit fits the category shown in column E; 0 = it belongs to another category.",
    "Column J 'Correct category': only if I = 0 (choose from the list).",
    "Column K: short reason, especially for every 0 and every unsure case.",
    "",
    "Do not change columns A–G.",
    "",
    "Decision rule fixed BEFORE coding (2026-12-22): if the precision of the R08 hits of the final index (cybersecurity, data protection, model risk) is below 70 %,",
    "the thesis reports an additional robustness variant of the index without R08.",
]


def hit_key(df):
    return df[["bank", "page", "keyword"]].astype(str).agg("|".join, axis=1) + "|" + df.context.astype(str).str[:60]


def removed_by_clause_rule(hits):
    """Hits of the original sentence rule that the final index no longer contains (repeated hits matched in order)."""
    old = pd.read_csv(SENTENCE_RULE)
    key = ["bank", "file", "page", "term_id", "keyword"]
    old["n"], new = old.groupby(key).cumcount(), hits.assign(n=hits.groupby(key).cumcount())
    merged = old.merge(new[key + ["n"]], on=key + ["n"], how="left", indicator=True)
    return merged[merged._merge == "left_only"].drop(columns=["n", "_merge"])


def stratified(pool, strata, part):
    return [pool[pool.term_id == term].sample(n, random_state=SEED).assign(stratum=term, part=part) for term, n in strata]


def draw_sample():
    hits = pd.read_csv(RESULTS_DIR / "hits.csv")
    round1 = pd.read_excel(ROUND1, sheet_name="Hits")
    pool = hits[~hit_key(hits).isin(set(hit_key(round1)))]
    parts = stratified(removed_by_clause_rule(hits), DROPPED_STRATA, "removed")
    final = stratified(pool, STRATA, "final")
    final.append(pool.drop(pd.concat(final).index).sample(N_RANDOM, random_state=SEED).assign(stratum="random", part="final"))
    sample = pd.concat(parts + final).sample(frac=1, random_state=SEED).reset_index(drop=True)  # parts not visible
    sample.insert(0, "id", range(1, len(sample) + 1))
    sample["category"] = sample.category.map(CATEGORY_LABELS)
    return sample


def wrap(sheet, min_row=1):
    for row in sheet.iter_rows(min_row=min_row):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def write_workbook(sample, path):
    wb = Workbook()
    instructions = wb.active
    instructions.title = "Instructions"
    for line in INSTRUCTIONS:
        instructions.append([line])
    instructions.column_dimensions["A"].width = 150
    instructions["A1"].font = Font(bold=True, size=13)

    readme = wb.create_sheet("Read me first")
    for row in load_workbook(ROUND1)["Read me first"].iter_rows(values_only=True):
        readme.append(list(row))
    readme.column_dimensions["A"].width = 28
    readme.column_dimensions["B"].width = 120
    wrap(readme)

    hits = wb.create_sheet("Hits")
    hits.append(HIT_COLUMNS + CODING_COLUMNS)
    for row in sample[HIT_COLUMNS].itertuples(index=False):
        hits.append(list(row) + [None] * len(CODING_COLUMNS))
    for cell in hits[1]:
        cell.font = Font(bold=True)
    for width, col in zip(COLUMN_WIDTHS, "ABCDEFGHIJK"):
        hits.column_dimensions[col].width = width
    wrap(hits, min_row=2)
    last = len(sample) + 1
    yes_no = DataValidation(type="list", formula1='"1,0"', allow_blank=True)
    categories = DataValidation(type="list", formula1='"' + ",".join(CATEGORY_LABELS.values()) + '"', allow_blank=True)
    hits.add_data_validation(yes_no)
    hits.add_data_validation(categories)
    yes_no.add(f"H2:I{last}")
    categories.add(f"J2:J{last}")
    hits.freeze_panes = "H2"
    wb.active = 0
    wb.save(path)


def main():
    sample = draw_sample()
    OUT.mkdir(parents=True, exist_ok=True)
    sample[["id", "part", "stratum", "term_id", "bank", "page", "keyword"]].to_csv(OUT / "key.csv", index=False)
    write_workbook(sample, OUT / "coding.xlsx")
    print(sample.groupby(["part", "stratum"]).size().to_dict(), len(sample))


if __name__ == "__main__":
    main()
