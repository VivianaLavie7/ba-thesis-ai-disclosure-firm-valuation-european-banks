# Data

## Bloomberg (not included – licence)

Financial and market data come from a Bloomberg Terminal (EQS screen export, 9–15 November 2026) for listed banks in the EU, the UK, Switzerland, Norway and Iceland. Fiscal year 2025; market data as of 30 June 2026. The licence does not allow redistribution, so these files are not part of the package.

Fields used: `TOT_COMMON_EQY`, `NET_INCOME`, `RETURN_COM_EQY`, `PX_TO_BOOK_RATIO`, `MKT_CAP`, `BS_TOT_ASSET`, CET1 ratio (screen label "Tier 1 Cmn Ratio"), `EFF_RATIO` (cost-income ratio as calculated by Bloomberg; it can differ from the ratio reported by the bank), `NPLS_TO_TOTAL_LOANS`, `IS_FEE_&_CMMSSN_NT_COMPANY_BASIS`, `NET_REV`, `EQY_FISCAL_YR_END`, `ID_ISIN`, `COUNTRY_FULL_NAME`.

Expected files in `data/raw/bloomberg/`: `universe_eqs_2026-11-15_final.xlsx` (screen), `sample_match_2026-11-15.csv` (screen matched to the reports), `bank_list.csv`, `manual_large_banks.csv`, `fee_share_2026-11-09.xlsx`. With these files, `pipeline/03_build_dataset.py` creates `data/processed/analysis_dataset.csv` and the analysis notebook runs.

## Annual reports (not included – size)

Public FY2025 annual reports; source URLs in `results/bank_list.csv` and `raw/reports_meta/`. Place PDFs in `data/raw/reports/pdf/` and ESEF files in `data/raw/reports/esef_xhtml/` as `<bank>_AR2025.<ext>` to re-run steps 01–02.

## Included

- `raw/reports_meta/`: report links, manifests, publication dates, bank names (`bank_names.csv`), four hand-entered countries (`manual_countries.csv`), `report_checksums.csv` (size and SHA-256 of every report file used) and `sample.csv` (sample candidates, identifiers only).
