"""Cross-sectional OLS of P/B on AI disclosure: base models, robustness, diagnostics."""
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor

CTRL = "roe + cet1 + cir + ln_ta"
BASE = f"pb ~ AIDI + {CTRL} + C(country)"
AI_VARS = ["AIDI", "AIDI_z", "D_opportunities", "D_gov_risk", "AIDI_ci", "ln_AIDI", "ln_hits", "AIDI_w", "has_ai_gov"]

BASE_MODELS = {
    "(0) Bivariate": "pb ~ AIDI",
    "(1) AIDI": BASE,
    "(2) AIDI_z": f"pb ~ AIDI_z + {CTRL} + C(country)",
    "(3) Sub-indices": f"pb ~ D_opportunities + D_gov_risk + {CTRL} + C(country)",
    "(4) + NPL": f"pb ~ AIDI + {CTRL} + npl_ratio + C(country)",
    "(5) no FE": f"pb ~ AIDI + {CTRL}",
}

REGION = {
    **dict.fromkeys(["NORWAY", "SWEDEN", "DENMARK", "FINLAND", "ICELAND"], "Nordics"),
    **dict.fromkeys(["BRITAIN", "SWITZERLAND"], "UK_CH"),
    **dict.fromkeys(["POLAND", "CZECH", "ROMANIA", "HUNGARY", "SLOVENIA", "ESTONIA", "LITHUANIA"], "CEE"),
    **dict.fromkeys(["ITALY", "SPAIN", "GREECE", "CYPRUS", "PORTUGAL"], "South"),
}
EURO_AREA = {"ITALY", "SPAIN", "GREECE", "AUSTRIA", "FRANCE", "IRELAND", "FINLAND", "GERMANY", "NETHERLANDS",
             "BELGIUM", "SLOVENIA", "CYPRUS", "ESTONIA", "LITHUANIA"}


def drop_singletons(data, by="country"):
    return data[data.groupby(by)[by].transform("size") > 1]


def fit(formula, data):
    """OLS with HC3 errors. With country FE, missing values are dropped first and then countries
    with a single bank, as in reghdfe: a singleton has leverage 1, which leaves HC3 undefined (A37)."""
    used = [v for v in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", formula.replace("C(country)", "country")) if v in data.columns]
    data = data.dropna(subset=used)
    if "C(country)" in formula:
        data = drop_singletons(data)
    return smf.ols(formula, data=data).fit(cov_type="HC3")


def coef(r, var, **extra):
    lo, hi = r.conf_int().loc[var]
    return dict(**extra, var=var, coef=r.params[var], se=r.bse[var], p=r.pvalues[var], ci_lo=lo, ci_hi=hi,
                n=int(r.nobs), df_resid=int(r.df_resid), r2=r.rsquared, r2_adj=r.rsquared_adj)


def base_models(d):
    rows = []
    for name, f in BASE_MODELS.items():
        r = fit(f, d)
        for v in r.params.index:
            if v in AI_VARS or v in CTRL.split(" + ") + ["npl_ratio"]:
                rows.append(coef(r, v, model=name, country_fe="C(country)" in f))
    return pd.DataFrame(rows)


def no_fe_same_sample(d):
    """Model (5) without country FE, estimated with the banks of model (1), i.e. without singleton countries."""
    used = fit(BASE, d).model.data.row_labels
    r = fit(BASE_MODELS["(5) no FE"], d.loc[used])
    return pd.DataFrame([coef(r, "AIDI", spec="Model (5) with the banks of model (1)")])


def add_robustness_variables(d, aidi_ci):
    d = d.copy()
    d["region"] = d.country.map(REGION).fillna("Core_Euro")
    winsor = lambda s: s.clip(s.quantile(0.01), s.quantile(0.99))
    d["pb_w"], d["AIDI_w"] = winsor(d.pb), winsor(d.AIDI)
    d["has_ai_gov"] = (d.D_gov_risk > 0).astype(int)
    d["ln_hits"] = np.log1p(d.hits)
    return d.merge(aidi_ci.rename(columns={"AIDI": "AIDI_ci"})[["bank", "AIDI_ci"]], on="bank", how="left", validate="1:1")


def robustness_specs(d):
    odd_pb = d.name.str.contains("SHAWBROOK|BANCA SELLA")
    return [
        ("Base model (1)", BASE, d),
        ("Without Shawbrook / Banca Sella (P/B check)", BASE, d[~odd_pb]),
        ("Without narrative-only reports", BASE, d[d.narrative_only == 0]),
        ("Without manually entered banks", BASE, d[d.manual_entry == 0]),
        ("Without listed subsidiaries", BASE, d[d.listed_subsidiary == 0]),
        ("Euro area banks only", BASE, d[d.country.isin(EURO_AREA)]),
        ("Without British banks", BASE, d[d.country != "BRITAIN"]),
        ("ln(1+AIDI)", f"pb ~ ln_AIDI + {CTRL} + C(country)", d),
        ("Winsorised 1/99 % (P/B, AIDI)", f"pb_w ~ AIDI_w + {CTRL} + C(country)", d),
        ("+ ln(words) (report length)", f"pb ~ AIDI + ln_words + {CTRL} + C(country)", d),
        ("ln(1+hits) + ln(words) (raw count)", f"pb ~ ln_hits + ln_words + {CTRL} + C(country)", d),
        ("Region FE instead of country FE", f"pb ~ AIDI + {CTRL} + C(region)", d),
        ('AIDI case-insensitive ("AI" any case)', f"pb ~ AIDI_ci + {CTRL} + C(country)", d),
        ("Dependent variable own P/B", f"pb_calc ~ AIDI + {CTRL} + C(country)", d),
        ("Gov/Risk dummy (any hit)", f"pb ~ D_opportunities + has_ai_gov + {CTRL} + C(country)", d),
    ]


def robustness(d):
    rows = []
    for name, f, data in robustness_specs(d):
        r = fit(f, data)
        for v in [v for v in AI_VARS if v in r.params]:
            rows.append(coef(r, v, spec=name, roe=r.params.roe, roe_p=r.pvalues.roe))
    return pd.DataFrame(rows)


def vif(d):
    X = sm.add_constant(d[["AIDI", "roe", "cet1", "cir", "ln_ta"]])
    return pd.Series({c: variance_inflation_factor(X.values, i) for i, c in enumerate(X.columns) if c != "const"}, name="vif")


def leave_one_country_out(d):
    rows = []
    for c in sorted(drop_singletons(d).country.unique()):
        r = fit(BASE, d[d.country != c])
        rows.append(coef(r, "AIDI", country=c, banks=int((d.country == c).sum())))
    return pd.DataFrame(rows)


def standard_errors(d):
    """Base model with HC1, HC2 and HC3 errors, and the largest leverage values (HC3 divides by (1 - h)²)."""
    r = fit(BASE, d)
    rows = [coef(r.model.fit(cov_type=cov), "AIDI", cov=cov) for cov in ("HC1", "HC2", "HC3")]
    h = r.get_influence().hat_matrix_diag
    return pd.DataFrame(rows), pd.Series(h, index=r.model.data.row_labels).describe()


def influential(d, threshold=4):
    """Banks with Cook's distance above threshold / N in the base model (non-robust OLS)."""
    s = drop_singletons(d)
    cook = pd.Series(smf.ols(BASE, s).fit().get_influence().cooks_distance[0], index=s.index)
    return cook[cook > threshold / len(s)].index


def diagnostics(d, fee):
    """Exploratory checks added after the main results were known (except the planned fee-share test)."""
    d = d.assign(ln_pb=np.log(d.pb), roe_calc=100 * d.ni / d.ce)
    df = d.merge(fee, on="ticker", how="left")
    infl = influential(d)
    specs = [
        ("Base model (1)", BASE, d),
        (f"Without {len(infl)} influential banks (Cook's D > 4/N)", BASE, d.drop(infl)),
        ("Dependent variable ln(P/B)", BASE.replace("pb ~", "ln_pb ~"), d),
        ("Without Banca Transilvania (narrative-only report)", BASE, d[d.bank != "TLVRO"]),
        ("ROE computed as net income / common equity", BASE.replace("roe", "roe_calc"), d),
        ("Base model, banks with fee data", BASE, df.dropna(subset=["fee_share"])),
        ("+ fee and commission income share (planned test)", BASE.replace("C(country)", "fee_share + C(country)"), df),
    ]
    rows = [coef(fit(f, data), "AIDI", spec=name) for name, f, data in specs]
    r = fit(BASE.replace("C(country)", "fee_share + C(country)"), df)
    rows.append(coef(r, "fee_share", spec="+ fee and commission income share (planned test)"))
    return pd.DataFrame(rows)


EXPLORATORY_ROE = [
    ("(a) P/B on AIDI, country FE only", "pb ~ AIDI + C(country)"),
    ("(b) P/B on AIDI + controls without ROE", "pb ~ AIDI + cet1 + cir + ln_ta + C(country)"),
    ("(c) P/B on AIDI + all controls (= model 1)", BASE),
    ("(d) ROE on AIDI, country FE only", "roe ~ AIDI + C(country)"),
    ("(e) ROE on AIDI + ln(TA), country FE", "roe ~ AIDI + ln_ta + C(country)"),
]


def exploratory_roe(d):
    return pd.DataFrame([coef(fit(f, d), "AIDI", spec=name) for name, f in EXPLORATORY_ROE])
