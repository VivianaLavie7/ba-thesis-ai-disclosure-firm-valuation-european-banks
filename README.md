# AI Disclosure and Firm Valuation: Evidence from European Banks

[![tests](https://github.com/VivianaLavie7/ba-thesis-ai-disclosure-firm-valuation-european-banks/actions/workflows/tests.yml/badge.svg)](https://github.com/VivianaLavie7/ba-thesis-ai-disclosure-firm-valuation-european-banks/actions/workflows/tests.yml)
![Python 3.9](https://img.shields.io/badge/python-3.9-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Replication package for the BSc thesis *AI Disclosure and Firm Valuation: Evidence from European Banks* (Viviana Littig, Frankfurt School of Finance & Management, 2026).

**Research question.** Is AI disclosure in the annual reports of European banks associated with their price-to-book ratio after controlling for key fundamentals?

**Design.** The AI Disclosure Index (AIDI) counts AI-related keywords in the FY2025 annual reports of 91 listed European banks, in four categories (AI Core, Generative AI, AI Governance, AI Risk / Regulation), per 10,000 words. The index is related to the price-to-book ratio at 30 June 2026 in a cross-sectional OLS regression with ROE, CET1 ratio, cost-income ratio, ln(total assets), country fixed effects and HC3 standard errors.

**Main result.** No significant association: AIDI coefficient −0.045 (SE 0.058, p = 0.44, N = 85; `results/base_models.csv`).

---

## Contents

1. [Quick start](#quick-start)
2. [Repository structure](#repository-structure)
3. [From the thesis to the code](#from-the-thesis-to-the-code)
4. [Data availability](#data-availability)
5. [Computational requirements](#computational-requirements)
6. [Known limitations of the counting rules](#known-limitations-of-the-counting-rules)
7. [Changes](#changes)
8. [Citation and license](#citation-and-license)

## Quick start

```bash
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs the pipeline, executes the analysis notebook on a fresh kernel and runs the tests. Steps that need data not included in this repository (annual reports, Bloomberg) are skipped with a message; all results are shipped in `results/`. Because the Bloomberg licence does not permit redistribution of values for individual banks, the public repository leaves out Figure 4 (price-to-book ratio of named banks) and the price-to-book medians by country in `results/by_country.csv`; both are in the thesis. To start at the dataset step: `python run_all.py --from 03`.

## Repository structure

```
├── catalogue/keywords.csv      keyword catalogue: pattern, category, context rule, source
├── src/aidi/                   all logic (text extraction, index, dataset, models, tables, figures)
├── pipeline/
│   ├── 01_extract_text.py      annual reports -> cleaned text per page
│   ├── 02_build_index.py       text -> keyword hits and AIDI per bank
│   └── 03_build_dataset.py     AIDI + Bloomberg financials -> analysis dataset
├── analysis.ipynb              all estimates, tables and figures (paired with analysis.py)
├── robustness/counting_rules.py  index recounted with corrected counting rules
├── robustness/word_counts.py   word counts of the PDF reports recounted with pdftotext
├── validation/                 manual validation of the index (round 1: precision; round 2: narrowed context rule)
├── data/raw/reports_meta/      report sources, publication dates, checksums, sample list
├── results/                    every estimate and statistic as CSV (source of all tables)
├── tables/  figures/           rendered from results/, never edited by hand
└── tests/                      counting rules (against stored expected output), dataset and models
```

Data flow: `data/raw → data/interim → data/processed → results → tables, figures`. IDs such as `A35` in comments refer to the author's decision log (assumptions A1–A43; main decisions in Table B2 of the thesis).

## From the thesis to the code

| Thesis | Content | Produced by | Output |
|---|---|---|---|
| Table 2 | Examples of keyword hits | `pipeline/02_build_index.py` | `results/hits.csv` |
| Table 4 | Sample selection | notebook §1 | `results/sample_selection.csv` |
| Section 4.2 | Word counts of pypdf and pdftotext | `robustness/word_counts.py` (needs the reports and the command `pdftotext`) | `results/word_counts.csv`, `robustness_word_counts.csv` |
| Table 5 | Descriptive statistics | notebook §2 | `results/summary.csv` |
| Section 4.3 | Category shares; AI disclosure by country | notebook §2 | `results/category_share.csv`, `by_country.csv` |
| Table 6 | Correlation matrix | notebook §2 | `results/correlations.csv` |
| Figures 1–4, D1 | Categories; countries; top 15 banks; P/B and AIDI; all banks | notebook §3 | `figures/fig1_categories` … `figD1_heatmap` (PNG and PDF) |
| Table 7 | Base models | notebook §4 | `results/base_models.csv` |
| Section 5.1 | Model (5) with the banks of model (1) | notebook §4 | `results/no_fe_same_sample.csv` |
| Table 8 | Robustness tests | notebook §5; `robustness/counting_rules.py` | `results/robustness.csv`, `robustness_counting_rules.csv` |
| Table 9 | Exploratory diagnostics | notebook §6 | `results/diagnostics.csv` |
| Section 5.2 | HC1/HC2/HC3 standard errors and leverage | notebook §6 | `results/standard_errors.csv` |
| Table 10 | Summary of the AI disclosure coefficients | – (collected from Tables 7–9) | `results/base_models.csv`, `robustness.csv`, `diagnostics.csv` |
| Table A1 | Keyword catalogue | – | `catalogue/keywords.csv` |
| Table A2 | Most frequent keyword groups | notebook §9 | `results/term_frequencies.csv` |
| Table B1 | Sample banks and reports | notebook §9 | `results/bank_list.csv` |
| Tables C1–C4 | Manual validation, rounds 1 and 2 | `validation/draw_sample.py`, `validation/evaluate.py` | `validation/round1/`, `validation/round2/` |
| Table D1 | Variance inflation factors | notebook §5 | `results/vif.csv` |
| Table D2 | Leave-one-country-out | notebook §6 | `results/leave_one_country_out.csv` |
| Table D3 | AI disclosure, profitability and valuation | notebook §7 | `results/exploratory_roe.csv` |
| Table D4 | Sample vs. excluded banks | notebook §8 | `results/selection_bias.csv` |

## Data availability

| Data | Source | Access | In this repository |
|---|---|---|---|
| Annual reports FY2025 (91 banks) | Banks' investor relations websites; ESEF filings via filings.xbrl.org | Public, free | No (several GB). URLs in `results/bank_list.csv`; file sizes and SHA-256 checksums in `data/raw/reports_meta/report_checksums.csv` |
| Financial and market data (FY2025; P/B and market value at 30 June 2026) | Bloomberg Terminal, EQS screen, extracted 9–15 November 2026 | Licensed subscription | No (licence does not permit redistribution). Fields and expected files: [`data/README.md`](data/README.md) |
| Keyword catalogue, hits, index values, all estimates | This study | – | Yes |

To re-run steps 01–02, place the reports in `data/raw/reports/pdf/` and `data/raw/reports/esef_xhtml/` as `<bank>_AR2025.<ext>`; step 01 warns if a file differs from the version used in the thesis. Steps 03 and the notebook require the Bloomberg files.

## Computational requirements

- Python 3.9.6 with the exact package versions in `requirements.txt` (the versions used for the thesis results). The automated tests on GitHub run with these versions on Python 3.9 and on Python 3.12.
- Tested on macOS; the tests also run on Linux via GitHub Actions.
- Runtime: about one minute from the shipped results; text extraction of all 91 reports (step 01) takes considerably longer, depending on the machine.
- Repeated runs produce identical files, except for the creation date in the figure PDFs.

## Known limitations of the counting rules

Five weaknesses of the counting rules are documented as expected failures (`xfail`) in `tests/test_index.py` and kept, so that the package reproduces the reported results exactly:

1. an abbreviation in brackets after its long form is counted twice ("artificial intelligence (AI)");
2. the pattern for "A.I." also matches the legal form "A.I.E.";
3. items of comma-separated lists pass the context rule;
4. the context anchor is case-insensitive;
5. hyphens at line ends are removed.

`robustness/counting_rules.py` recounts the index with all five corrected. The corrected index correlates at 0.995 with the main index and leaves the result unchanged (coefficient −0.056, p = 0.37; `results/robustness_counting_rules.csv`).

## Changes

**Version 1.1 (2026-12-24).** Text outside the visible page is no longer counted. Some PDF files store double pages, so that the text of the neighbouring page lies invisibly next to the page and was read twice. The number of keyword hits changes for three banks (SpareBank 1 Sør-Norge, NatWest, BPER) and falls from 4,690 to 4,637; all results were recalculated. The AIDI coefficient is −0.045 (p = 0.44) instead of −0.040 (p = 0.50), so the conclusion is unchanged. The correction is in `src/aidi/text.py`, with tests in `tests/test_text.py`.

**Version 1.0 (2026-12-22).** First release.

## Citation and license

See [`CITATION.cff`](CITATION.cff).

Code: MIT License. The keyword catalogue builds on the AI Disclosure Index of the DAX DIGITAL MONITOR 2026 (Stein, Kollmann & Röser, 2026).

**Use of AI tools.** The author made all decisions on the research design, the sample, the keywords and the interpretation. The AI coding assistant Claude Code (Anthropic) was used to write and debug the code. Details are given in Section 3.7 and in the Disclosure of AI Usage of the thesis.
