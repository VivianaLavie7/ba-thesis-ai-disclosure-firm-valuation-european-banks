"""Analysis dataset: Bloomberg FY2025 financials merged with the AI Disclosure Index."""
import numpy as np
import pandas as pd

from aidi.config import BLOOMBERG_DIR, DATASET, META_DIR, RESULTS_DIR

TICKER_ALIAS = {"DBK GR Equity": "DBKGY"}
ISIN_COUNTRY = {"FR": "FRANCE", "GB": "BRITAIN", "ES": "SPAIN", "DE": "GERMANY", "CH": "SWITZERLAND",
                "NL": "NETHERLANDS", "NO": "NORWAY", "PT": "PORTUGAL"}
CATEGORIES = ["D_ai_core", "D_gen_ai", "D_ai_governance", "D_ai_risk_reg"]

COLUMNS = ["bank", "ticker", "name", "isin", "country", "pb", "pb_calc", "AIDI", "AIDI_z", "ln_AIDI",
           "D_opportunities", "D_gov_risk"] + CATEGORIES + [
           "roe", "cet1", "cir", "ln_ta", "ta", "npl_ratio", "mcap", "ce", "ni", "hits", "words", "ln_words",
           "listed_subsidiary", "parent_group", "manual_entry", "narrative_only", "files"]


def ticker_to_bank(ticker):
    return TICKER_ALIAS.get(ticker, ticker.replace("Equity", "").replace(" ", ""))


def build(scores=None):
    fin = pd.read_csv(BLOOMBERG_DIR / "sample_match_2026-11-15.csv")
    fin["bank"] = fin.ticker.map(ticker_to_bank)
    if scores is None:
        scores = pd.read_csv(RESULTS_DIR / "scores.csv")
    d = scores.merge(fin, on="bank", how="left", validate="1:1")

    banks = pd.read_csv(BLOOMBERG_DIR / "bank_list.csv", dtype=str).fillna("")
    status = pd.read_csv(META_DIR / "report_status.csv", dtype=str).fillna("")
    manual = pd.read_csv(META_DIR / "manual_countries.csv")  # A31: entered by hand, missing in the screen
    country = {**dict(zip(status.bbg_ticker, status.country)), **dict(zip(banks.bbg_ticker, banks.country)),
               **dict(zip(manual.ticker, manual.country))}
    d["country"] = d.ticker.map(lambda t: country.get(t) or None)
    d["country"] = d.country.fillna(d["isin"].str[:2].map(ISIN_COUNTRY))
    d["parent_group"] = d.ticker.map(dict(zip(banks.bbg_ticker, banks.parent_group))).fillna("")

    d["ln_ta"] = np.log(d.ta.astype(float))
    d["npl_ratio"] = d.npl.astype(float) / pd.to_numeric(d.loans, errors="coerce") * 100
    d["ln_words"] = np.log(d.words)
    d["hits"] = d[["C_" + c[2:] for c in CATEGORIES]].sum(axis=1)  # integer hit count, not rebuilt from the rounded AIDI
    d["listed_subsidiary"] = (d.parent_group != "").astype(int)  # A22
    d["manual_entry"] = d.ticker.isin(manual.ticker).astype(int)
    d["narrative_only"] = d.narrative_only.astype(int)
    # sum of the four z-scores; the DAX DIGITAL MONITOR uses their average (same p-value, other scale)
    d["AIDI_z"] = sum((d[c] - d[c].mean()) / d[c].std() for c in CATEGORIES)
    d["ln_AIDI"] = np.log1p(d.AIDI)
    return d[COLUMNS].sort_values("ta", ascending=False).reset_index(drop=True)


def load():
    return pd.read_csv(DATASET)


def fee_share():
    """Fee and commission income / net revenue, FY2025 (separate Bloomberg pull)."""
    bb = pd.read_excel(BLOOMBERG_DIR / "fee_share_2026-11-09.xlsx", sheet_name="Data")
    fee = pd.to_numeric(bb["IS_FEE_&_CMMSSN_NT_COMPANY_BASIS"], errors="coerce")
    rev = pd.to_numeric(bb.NET_REV, errors="coerce")
    return pd.DataFrame({"ticker": bb.Ticker, "fee_share": 100 * fee / rev})


def screen():
    """Full Bloomberg screen with sample flags, used for sample selection and selection bias."""
    return pd.read_csv(BLOOMBERG_DIR / "sample_match_2026-11-15.csv")
