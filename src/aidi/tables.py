"""Render result DataFrames as thesis tables (Markdown). Tables carry a title and factual notes only."""
import pandas as pd
from scipy import stats

from aidi.config import TABLES_DIR

LABEL = {"AIDI": "AI Disclosure Index (AIDI)", "AIDI_z": "AIDI (z-standardised)",
         "D_opportunities": "Sub-index: AI opportunities / usage", "D_gov_risk": "Sub-index: AI governance / risk",
         "AIDI_ci": "AIDI (case-insensitive)", "ln_AIDI": "ln(1+AIDI)", "ln_hits": "ln(1+hits)",
         "AIDI_w": "AIDI (winsorised)", "has_ai_gov": "Gov/Risk dummy",
         "roe": "Return on equity (%)", "cet1": "CET1 ratio (%)", "cir": "Cost-income ratio (%)",
         "ln_ta": "ln(total assets)", "npl_ratio": "NPL ratio (%)", "fee_share": "Fee share (%)"}
SHOW_CI = {"AIDI", "AIDI_z", "D_opportunities", "D_gov_risk"}
ROW_ORDER = ["AIDI", "AIDI_z", "D_opportunities", "D_gov_risk", "roe", "cet1", "cir", "ln_ta", "npl_ratio"]
STARS_NOTE = "* p < 0.1, ** p < 0.05, *** p < 0.01."
BASE_MODELS_NOTE = (
    "OLS regressions. Dependent variable: price-to-book ratio at 30 June 2026. AI disclosure measured as keyword hits "
    "per 10,000 words of the FY2025 annual report. HC3 standard errors in parentheses; 95 % confidence intervals in "
    "brackets for the AI disclosure variables. In models with country fixed effects, countries with only one bank are "
    f"excluded. Model (4) is restricted to banks with NPL data. {STARS_NOTE}")
ROBUSTNESS_NOTE = (
    "Each row reports one OLS regression, except the last two rows, which belong to the same regression. Controls: ROE, "
    "CET1 ratio, cost-income ratio, ln(total assets); country fixed effects unless stated otherwise; HC3 standard errors. Narrative-only reports: annual reports without financial "
    "statements. Own P/B: market capitalisation at 30 June 2026 divided by total common equity FY2025.")


def star(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def ci(r):
    return f"[{r.ci_lo:.3f}, {r.ci_hi:.3f}]"


def write(name, title, body, notes=""):
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    text = f"**{title}**\n\n{body}\n" + (f"\n*Notes:* {notes}\n" if notes else "")
    (TABLES_DIR / f"{name}.md").write_text(text, encoding="utf-8")
    return text


def base_models(est):
    cols = {}
    for model, g in est.groupby("model", sort=False):
        c = {}
        for r in g.itertuples():
            cell = f"{r.coef:.3f}{star(r.p)}<br>({r.se:.3f})"
            if r.var in SHOW_CI:
                cell += f"<br>{ci(r)}"
            c[LABEL[r.var]] = cell
        first = g.iloc[0]
        c["Country FE"] = "yes" if first.country_fe else "no"
        c["N"] = int(first.n)
        c["R² / adj."] = f"{first.r2:.2f} / {first.r2_adj:.2f}"
        cols[model] = c
    order = [LABEL[v] for v in ROW_ORDER] + ["Country FE", "N", "R² / adj."]
    t = pd.DataFrame(cols).reindex(order).dropna(how="all").fillna("")
    return write("base_models", "Base models: price-to-book ratio on AI disclosure (FY2025)", t.to_markdown(),
                 BASE_MODELS_NOTE + " " + t_interval_note(est))


def t_interval_note(est):
    """The intervals use the normal approximation; this states the AIDI interval of model (1) with t critical values."""
    r = est[(est.model == est.model.unique()[1]) & (est["var"] == "AIDI")].iloc[0]
    q = stats.t.ppf(0.975, r.df_resid)
    return (f"Confidence intervals use the normal approximation; with t critical values ({r.df_resid} degrees of freedom) "
            f"the 95 % interval of the AIDI coefficient in model (1) is [{r.coef - q * r.se:.3f}, {r.coef + q * r.se:.3f}].")


def robustness(est, vif):
    t = pd.DataFrame({
        "Specification": est.spec, "AI variable": est["var"].map(LABEL),
        "Coefficient": [f"{c:.3f}{star(p)}" for c, p in zip(est.coef, est.p)], "SE": est.se.map("{:.3f}".format),
        "p-value": est.p.map("{:.3f}".format), "95 % CI": [ci(r) for r in est.itertuples()],
        "ROE": [f"{c:.3f}{star(p)}" for c, p in zip(est.roe, est.roe_p)], "N": est.n, "Adj. R²": est.r2_adj.map("{:.2f}".format)})
    vif_txt = ", ".join(f"{LABEL[k].split(' (')[0]} {v:.2f}" for k, v in vif.items())
    return write("robustness", "Robustness tests: price-to-book ratio on AI disclosure (FY2025)",
                 t.to_markdown(index=False),
                 f"{ROBUSTNESS_NOTE} Variance inflation factors (base model without fixed effects): {vif_txt}. {STARS_NOTE}")


def coefficient_list(est, name, title, notes, label="Specification"):
    t = pd.DataFrame({label: est.spec, "Coefficient": est.coef.map("{:.3f}".format), "SE": est.se.map("{:.3f}".format),
                      "p-value": est.p.map("{:.3f}".format), "95 % CI": [ci(r) for r in est.itertuples()], "N": est.n})
    return write(name, title, t.to_markdown(index=False), notes)


def bank_list(banks, fy_end="2025-12-31"):
    """Table B1: one row per bank; exceptions (financial year end, narrative-only report, missing date) go to the notes."""
    t = banks.assign(report=banks.document.str.extract(r"^(PDF|ESEF)", expand=False),
                     published=banks.published.str.replace(" (AGM)", "", regex=False))
    body = t[["bank", "country", "report", "published", "words", "aidi"]].to_markdown(
        index=True, floatfmt=".2f", intfmt=",",
        headers=["No.", "Bank", "Country", "Report", "Published / approved", "Words", "AIDI"])
    other_fy = t[t.fy_end != fy_end]
    narrative = t[t.document.str.contains("narrative")]
    no_date = t[t.published.str.startswith("before")]
    notes = ("Report: English ESEF filing (filings.xbrl.org) or annual report in PDF from the bank's investor relations "
             f"website. Financial year ending {fy_end} except "
             + " and ".join(f"{r.bank} ({r.fy_end})" for r in other_fy.itertuples())
             + ". Narrative report only (without financial statements): "
             + " and ".join(narrative.bank) + ". "
             + " ".join(f"{r.bank}: no approval date stated; the report refers to the AGM of {r.published.split()[-1]} "
                        "as a future event." for r in no_date.itertuples())
             + " Words: length of the analysed text; AIDI: hits per 10,000 words.")
    return write("bank_list", "Table B1: Sample banks and annual reports used", body, notes)


def frame(df, name, title, notes="", index=True, floatfmt=".2f"):
    return write(name, title, df.to_markdown(index=index, floatfmt=floatfmt), notes)
