"""Validation round 2: results of the coding in validation/round2/coding.xlsx.

Usage:  python validation/evaluate.py
Output: validation/round2/results_round2.md
- removed hits: share rightly removed by the clause rule (coded 0 = not about AI)
- final index: precision (coded 1) by stratum, precision weighted by the number of hits per stratum in the
  index (the 15 "random" hits stand for all terms other than R08 and V05), and the decision rule for R08
- weighted precision: P = sum_h (N_h / N) * p_h, also with every p_h at the lower end of its Wilson interval
  (a conservative value, not a confidence interval)
- sub-indices (rounds 1 and 2): share of AI hits assigned to the right sub-index (opportunities = AI Core +
  Generative AI, governance/risk = AI Governance + AI Risk / Regulation) and the direction of the errors
Intervals: Wilson 95 %.
"""
import sys

import pandas as pd
from statsmodels.stats.proportion import proportion_confint

from aidi.config import RESULTS_DIR, ROOT

OUT = ROOT / "validation/round2"
CODE = "AI disclosure? (1/0)"
R08_THRESHOLD = 0.70  # decision rule set before coding: below this, also report the index without R08


def wilson(k, n):
    lo, hi = proportion_confint(k, n, method="wilson")
    return f"{lo:.0%}–{hi:.0%}"


ROUND1 = ROOT / "validation/round1/validation_hits_v2.xlsx"
OPPORTUNITIES = {"AI Core", "Generative AI"}


def weighted_precision(by_stratum):
    """Precision of the full index: P = sum_h (N_h / N) * p_h, with N_h the hits of term group h in the index.
    Returns the table by term group, the estimate and the value with every p_h at its Wilson lower bound."""
    terms = pd.read_csv(RESULTS_DIR / "hits.csv").term_id
    t = by_stratum.copy()
    size = {s: int((terms == s).sum()) for s in ("R08", "V05")}
    size["random"] = len(terms) - sum(size.values())
    t["index_hits"] = t.index.map(size)
    t["weight"] = t.index_hits / len(terms)
    t["wilson_low"] = [proportion_confint(int(k), int(n), method="wilson")[0] for k, n in zip(t.about_ai, t.hits)]
    return t, (t.weight * t.precision).sum(), (t.weight * t.wilson_low).sum()


def sub_index(coding):
    """AI hits only: assigned vs. correct sub-index."""
    ai = coding[coding["AI disclosure? (1/0)"] == 1]
    true = ai.category.where(ai["Right category? (1/0)"] == 1, ai["Correct category (if I = 0)"])
    side = lambda c: c.map(lambda x: "opportunities" if x in OPPORTUNITIES else "governance/risk")
    return pd.crosstab(side(ai.category).rename("assigned"), side(true).rename("correct"))


def weighted_lines(by_stratum):
    t, est, low = weighted_precision(by_stratum)
    return ["Weighted precision P = sum_h (N_h / N) * p_h:", "",
            t[["index_hits", "weight", "hits", "about_ai", "precision", "wilson_low"]].round(3).to_markdown(), "",
            f"Precision weighted by stratum size in the index: {est:.0%}; "
            f"with every stratum at its Wilson lower bound: {low:.0%}."]


def main():
    codes = pd.read_excel(OUT / "coding.xlsx", sheet_name="Hits")[["id", CODE, "Right category? (1/0)"]]
    d = pd.read_csv(OUT / "key.csv").merge(codes, on="id").rename(columns={CODE: "ai", "Right category? (1/0)": "right"})
    if d.ai.isna().any():
        sys.exit("not all hits are coded")
    removed, final = d[d.part == "removed"], d[d.part == "final"]
    by_stratum = final.groupby("stratum").agg(hits=("ai", "size"), about_ai=("ai", "sum"), precision=("ai", "mean"))
    r08 = final.loc[final.stratum == "R08", "ai"].mean()
    rightly = int((removed.ai == 0).sum())
    lines = ["# Validation round 2 – results", "",
             f"Hits removed by the clause rule: {len(removed)} checked, {rightly} rightly removed "
             f"({rightly / len(removed):.0%}, Wilson 95 % {wilson(rightly, len(removed))}).", "",
             removed.groupby("stratum").ai.agg(hits="size", about_ai="sum").to_markdown(), "",
             f"Final index: {len(final)} hits, precision {final.ai.mean():.0%} (Wilson 95 % "
             f"{wilson(int(final.ai.sum()), len(final))}); right category {int(final.right.sum())} of {int(final.ai.sum())} AI hits.", "",
             by_stratum.round(2).to_markdown(), "",
             *weighted_lines(by_stratum), "",
             f"R08 precision = {r08:.0%} (Wilson 95 % {wilson(int(final[final.stratum == 'R08'].ai.sum()), int((final.stratum == 'R08').sum()))}); "
             f"below {R08_THRESHOLD:.0%}: {'yes' if r08 < R08_THRESHOLD else 'no'}.", "",
             "## Sub-indices (AI hits; round 2: final index only)", ""]
    r1 = pd.read_excel(ROUND1, sheet_name="Hits")
    r2 = pd.read_excel(OUT / "coding.xlsx", sheet_name="Hits").merge(d[["id", "part"]], on="id")
    for name, coding in [("Round 1", r1), ("Round 2", r2[r2.part == "final"])]:
        m = sub_index(coding)
        right = sum(m.loc[s, s] for s in m.index if s in m.columns)
        lines += [f"{name}: {right} of {int(m.values.sum())} in the right sub-index ({right / m.values.sum():.0%}).", "",
                  m.to_markdown(), ""]
    (OUT / "results_round2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
