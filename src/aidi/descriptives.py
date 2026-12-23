"""Sample selection, descriptive statistics, selection bias and appendix lists."""
import pandas as pd
from scipy import stats

from aidi.config import META_DIR
from aidi.dataset import CATEGORIES

SUMMARY_VARS = ["pb", "AIDI", *CATEGORIES, "D_opportunities", "D_gov_risk", "roe", "cet1", "cir", "ln_ta", "npl_ratio", "words"]
CORR_VARS = ["pb", "AIDI", "D_opportunities", "D_gov_risk", "roe", "cet1", "cir", "ln_ta"]
COMPARE_VARS = ["pb", "roe", "cet1", "cir", "ta_bn"]


COUNTRY_NAMES = {"Britain": "United Kingdom", "Czech": "Czechia"}


def country_label(c):
    c = c.title()
    return COUNTRY_NAMES.get(c, c)


def sample_selection(screen, d, report_cutoff=120):
    """Exclusion steps. Size rank is by total assets within the screen; reports were collected only
    for the largest banks (A8), from an earlier universe, so the split of the last two exclusions is approximate."""
    rank = screen.ta.rank(ascending=False)
    core = screen.core4_complete
    complete = core & screen.cet1.notna()
    no_report = complete & screen.english_report.isna()
    steps = [
        ("Listed banks in Bloomberg screen (EU, UK, CH, NO, IS)", len(screen), ""),
        ("– missing ROE, cost-income ratio, total assets or P/B", -int((~core).sum()), "A7"),
        ("– missing CET1 ratio", -int((core & screen.cet1.isna()).sum()), "A7"),
        ("Banks with complete financial data", int(complete.sum()), ""),
        (f"– not among the {report_cutoff} largest banks (reports not collected)", -int((no_report & (rank > report_cutoff)).sum()), "A8, A17"),
        ("– no usable English consolidated report", -int((no_report & (rank <= report_cutoff)).sum()), "A6, A10, A16, A26"),
        ("Final sample", len(d), ""),
        ("of which in country-FE models (countries with ≥ 2 banks)", int((d.groupby("country").country.transform("size") > 1).sum()), "A37"),
    ]
    return pd.DataFrame(steps, columns=["step", "banks", "assumption"])


def summary(d):
    t = d[SUMMARY_VARS].describe(percentiles=[.25, .5, .75]).T
    t = t[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
    t.columns = ["n", "mean", "sd", "min", "p25", "median", "p75", "max"]
    t["n"] = t["n"].astype(int)
    return t


def category_share(d):
    return d[CATEGORIES].sum() / d.AIDI.sum() * 100


def by_country(d):
    g = d.groupby("country").agg(banks=("AIDI", "size"), aidi_mean=("AIDI", "mean"),
                                 aidi_median=("AIDI", "median"), pb_median=("pb", "median"))
    g.index = g.index.map(country_label)
    return g.sort_values(["banks", "country"], ascending=[False, True])


def correlations(d):
    return d[CORR_VARS].corr()


def _compare(a, b):
    rows = []
    for v in COMPARE_VARS:
        x, y = a[v].dropna(), b[v].dropna()
        if len(y) < 5:
            continue
        rows.append(dict(var=v, sample_n=len(x), sample_mean=x.mean(), sample_median=x.median(),
                         other_n=len(y), other_mean=y.mean(), other_median=y.median(),
                         p_welch=stats.ttest_ind(x, y, equal_var=False).pvalue, p_mannwhitney=stats.mannwhitneyu(x, y).pvalue))
    return pd.DataFrame(rows)


def selection_bias(screen, d):
    """Sample vs. excluded banks: (A) excluded with complete data, (B) all excluded."""
    m = screen.assign(ta_bn=screen.ta / 1e9, in_sample=screen.ticker.isin(d.ticker))
    complete = m.core4_complete & m.cet1.notna()
    s = m[m.in_sample]
    return pd.concat([_compare(s, m[complete & ~m.in_sample]).assign(panel="A"),
                      _compare(s, m[~m.in_sample]).assign(panel="B")], ignore_index=True)


def most_common(keywords, n=3):
    """The n most frequent spellings, ties in alphabetical order."""
    counts = keywords.value_counts()
    return ", ".join(sorted(counts.index, key=lambda k: (-counts[k], k))[:n])


def term_frequencies(hits, top=15):
    g = hits.groupby(["term_id", "category"]).agg(hits=("bank", "size"), banks=("bank", "nunique")).reset_index()
    g["examples"] = g.term_id.map(hits.groupby("term_id").keyword.agg(most_common))
    g = g.sort_values(["hits", "term_id"], ascending=[False, True]).head(top)
    g["share"] = 100 * g.hits / len(hits)
    g["cumulative"] = g.share.cumsum()
    return g


def exact_density(hits, words):
    """Hits per 10,000 words from the integer counts. Displayed values are rounded once from this figure;
    the stored index has three decimals, so rounding it again can shift the second decimal by 0.01."""
    return 1e4 * hits / words


def bank_list(d):
    """Appendix B: banks with the report used, publication date, words and AIDI."""
    names = pd.read_csv(META_DIR / "bank_names.csv").set_index("bloomberg_name").display_name
    pub = pd.read_csv(META_DIR / "report_publication_dates.csv")
    esef = pd.read_csv(META_DIR / "manifest.csv", encoding="utf-8-sig")
    pdfm = pd.read_csv(META_DIR / "pdf_manifest.csv")
    links = pd.read_csv(META_DIR / "report_links.csv")
    url = {r.local_file: r.source_url for r in esef.dropna(subset=["source_url"]).itertuples() if isinstance(r.local_file, str)}
    for r in pdfm.dropna(subset=["file"]).itertuples():
        url.setdefault(r.file, r.url)
    link = dict(zip(links.bbg_ticker, links.pdf_url))

    rows = []
    for r in d.sort_values(["country", "name"]).itertuples():
        files = [f.strip() for f in str(r.files).split(";")]
        p = pub[pub.ticker == r.ticker]
        fmt = "ESEF (xhtml)" if any(f.endswith("xhtml") for f in files) else "PDF"
        rows.append(dict(
            bank=names[r.name], country=country_label(r.country),
            document=fmt + (", narrative report only" if r.narrative_only else ""),
            fy_end=p.fiscal_year_end.iloc[0] if len(p) else "",
            published=p.publication_or_approval_date.iloc[0] if len(p) else "",
            words=int(r.words), aidi=round(exact_density(r.hits, r.words), 2),
            source_url="; ".join(url[f] for f in files if url.get(f)) or link.get(r.ticker, "")))
    t = pd.DataFrame(rows)
    t.index = range(1, len(t) + 1)
    return t
