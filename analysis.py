# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.8
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # AI Disclosure and Firm Valuation: Evidence from European Banks — analysis
#
# Runs on the finished dataset (`data/processed/analysis_dataset.csv`, built by `pipeline/01–03`).
# Every estimate is written to `results/`, every table to `tables/`, every figure to `figures/`.
# All logic lives in `src/aidi/`; this notebook only calls it and shows the output.
# Run top to bottom on a fresh kernel (`python run_all.py` does this).

# %%
import pandas as pd
from IPython.display import Markdown, display

from aidi import dataset, descriptives as desc, figures, models, tables
from aidi.config import RESULTS_DIR

pd.set_option("display.precision", 3)
RESULTS_DIR.mkdir(exist_ok=True)


def save(df, name, index=False):
    df.to_csv(RESULTS_DIR / f"{name}.csv", index=index)
    return df


def show(md):
    display(Markdown(md))


d = dataset.load()
screen = dataset.screen()
hits = pd.read_csv(RESULTS_DIR / "hits.csv")
print(f"{len(d)} banks, {d.country.nunique()} countries, {len(hits):,} keyword hits")

# %% [markdown]
# ## 1. Sample selection

# %%
sel = save(desc.sample_selection(screen, d), "sample_selection")
show(tables.frame(sel.rename(columns=str.capitalize), "sample_selection", "Sample selection", index=False,
                  notes="Bloomberg EQS screen. IDs refer to the decision log (assumptions A1–A42; main decisions in Table B2). Reports were collected for the 120 largest "
                        "banks of an earlier version of the screen (A8), so the split of the last two exclusions is approximate."))

# %% [markdown]
# ## 2. Descriptive statistics

# %%
summ = save(desc.summary(d), "summary", index=True)
show(tables.frame(summ, "descriptives", "Descriptive statistics",
                  notes="AIDI and category scores in keyword hits per 10,000 words. NPL ratio not available for all banks."))
print("banks with AIDI = 0:", int((d.AIDI == 0).sum()))

# %%
# Category shares and country means are reported in the text of Section 4.3 (Figures 1 and 2 show them).
# The P/B medians by country are not displayed: for a country with one bank they are a licensed Bloomberg value.
share = save(desc.category_share(d).rename("share_pct").to_frame(), "category_share", index=True)
country = save(desc.by_country(d), "by_country", index=True)
display(share.round(1), country.drop(columns="pb_median").round(2))

# %%
corr = save(desc.correlations(d), "correlations", index=True)
show(tables.frame(corr, "correlations", "Correlation matrix (Pearson)"))

# %% [markdown]
# ## 3. Figures

# %%
figures.categories(d);  # Figure 1
figures.by_country(d);  # Figure 2
figures.top_banks(d);  # Figure 3
figures.scatter(d);  # Figure 4
figures.heatmap(d);  # Figure D1 (Appendix D)

# %% [markdown]
# ## 4. Base models

# %%
base = save(models.base_models(d), "base_models")
show(tables.base_models(base))

# %%
# Model (5) with the 85 banks of model (1): is the change without country FE due to the different sample? (Section 5.1)
save(models.no_fe_same_sample(d), "no_fe_same_sample")

# %% [markdown]
# ## 5. Robustness

# %%
aidi_ci = pd.read_csv(RESULTS_DIR / "ci/scores.csv")[["bank", "AIDI"]]
rob = save(models.robustness(models.add_robustness_variables(d, aidi_ci)), "robustness")
vif = save(models.vif(d).to_frame(), "vif", index=True)
show(tables.robustness(rob, vif.vif))

# %% [markdown]
# ## 6. Exploratory diagnostics
# Added after the main results were known, except the planned fee-share test.

# %%
diag = save(models.diagnostics(d, dataset.fee_share()), "diagnostics")
show(tables.coefficient_list(diag[diag["var"] == "AIDI"], "diagnostics", "Exploratory diagnostics: AIDI coefficient",
                             "OLS with country fixed effects (singletons removed), HC3 standard errors."))
diag[diag["var"] == "fee_share"]

# %%
# HC1/HC2/HC3 standard errors of the AIDI coefficient and leverage of the observations (Section 5.2)
se, leverage = models.standard_errors(d)
save(se, "standard_errors")
leverage

# %%
loco = save(models.leave_one_country_out(d), "leave_one_country_out")
loco_t = loco.assign(spec=loco.country.map(desc.country_label) + " (" + loco.banks.astype(str) + " banks)")
show(tables.coefficient_list(loco_t, "leave_one_country_out", "Leave-one-country-out estimates of the base model",
                             "OLS with country fixed effects (countries with ≥ 2 banks), HC3 standard errors.", label="Country left out"))
loco[["coef", "p"]].agg(["min", "max"])

# %% [markdown]
# ## 7. Exploratory: AI disclosure, profitability and valuation

# %%
roe = save(models.exploratory_roe(d), "exploratory_roe")
show(tables.coefficient_list(roe, "exploratory_roe", "AI disclosure, profitability and valuation (exploratory)",
                             "OLS with country fixed effects (countries with ≥ 2 banks), HC3 standard errors. In (d)–(e) the dependent variable is ROE (%)."))

# %% [markdown]
# ## 8. Selection bias

# %%
sb = save(desc.selection_bias(screen, d), "selection_bias")
for panel, title in [("A", "Panel A: sample vs. excluded banks with complete financial data"), ("B", "Panel B: sample vs. all excluded banks")]:
    show(tables.frame(sb[sb.panel == panel].drop(columns="panel"), f"selection_bias_{panel.lower()}", title, index=False,
                      notes="Bloomberg data, FY2025; P/B at 30 June 2026. p-values from Welch's t-test and the Mann-Whitney U test."))

# %% [markdown]
# ## 9. Appendix tables

# %%
terms = save(desc.term_frequencies(hits), "term_frequencies")
show(tables.frame(terms, "term_frequencies", f"The 15 most frequent keyword groups (all {len(hits):,} hits, {hits.bank.nunique()} banks)",
                  index=False, floatfmt=".1f"))

banks = save(desc.bank_list(d).rename_axis("no"), "bank_list", index=True)
show(tables.bank_list(banks))
