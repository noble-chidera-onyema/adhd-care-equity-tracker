# ADHD Care Equity Tracker UK

> Educational research artefact, not a clinical tool. Findings are aggregate and must not be used in individual clinical decisions.

A consolidation of publicly available UK ADHD waiting-time data, with documented data quality limitations.

**Author:** Noble Chidera Onyema
**MSc Applied AI, Abertay University**
**Live dashboard:** [adhd-care-equity-tracker-uk-noble-chidera-onyema.streamlit.app](https://adhd-care-equity-tracker-uk-noble-chidera-onyema.streamlit.app)
**Contact:** onyemanoble1628@gmail.com

---

## What this project is

ADHD waiting-time data in the UK is fragmented across multiple sources, four nations, and two access mechanisms (routine publications and FOI requests). This project brings the England data together in one dashboard, working mainly from NHS England's ADHD Management Information (MI-ADHD) publication, first released in May 2025 and scheduled to become official statistics in 2026/27. Scotland, Wales and Northern Ireland are not covered yet (see Limitations).

## What's built

| Notebook | Source | Status |
|---|---|---|
| `notebooks/01_ingestion.ipynb` | NHS England MHSDS time series (April 2016 to February 2026) | Complete |
| `notebooks/02_mi_adhd_ingestion.ipynb` | NHS England ADHD Management Information (February 2026 release) | Complete; validated to the unit against 562,480 |
| `notebooks/03_mi_adhd_eda.ipynb` | MI-ADHD initial analysis, seven analytical charts | Complete |
| `notebooks/04_uk_neurodev_consolidation.ipynb` | Children's Commissioner ND waiting times report (October 2024) | Complete; eleven tables extracted, demographic equity finding surfaced |
| `notebooks/05_opensafely_and_commons_library.ipynb` | OpenSAFELY ADHD diagnosis and prescribing analysis (9-year series) + House of Commons Library briefing CBP-10551 | Complete |
| `notebooks/06_harmonisation_duckdb.ipynb` | DuckDB join across all four data sources | Complete; 9,909-row fact table; validated to the unit |
| `app/streamlit_app.py` | Public Streamlit dashboard, five views over the harmonised data | Live |

## Scope decisions worth recording

Notebook 04 was originally scoped as ADHD UK patient survey ingestion. Replaced with the Children's Commissioner October 2024 report, a statutory body's analysis of mental health (MHSDS) and community health (CSDS) data, with demographic breakdowns that MI-ADHD does not publish. ADHD UK is a campaigning charity; their published material is narrative rather than structured.

Notebook 05 was originally scoped as Right to Choose provider data scraping. Replaced with OpenSAFELY's 9-year analysis of ADHD diagnosis and prescribing rates published alongside MI-ADHD, plus headline figures from House of Commons Library briefing CBP-10551. OpenSAFELY's series is longer, cleaner, and more authoritative than scraped provider pages.

Notebook 07 (forecasting) was dropped from scope. MI-ADHD's 13-month activity series is too short, and the stock-flow reconciliation gap (see Notebook 03) too large, to support credible long-horizon projection. A short illustrative extrapolation with heavy caveats was considered and rejected, because presenting noisy data with modelling polish would have weakened the project.

## Headline findings

All figures drawn from the source datasets listed above. Chart numbers refer to PNGs in `docs/screenshots/`.

The open list of mental health referrals that may be for ADHD assessment in England grew from about 366,000 to about 562,000 between December 2024 and December 2025, a 53% increase ([Chart 1](docs/screenshots/chart_01_open_referrals_by_band.png)). Part of that is a recording effect: the list jumped by about 83,000 in February 2025, when net new referrals that month were under 2,000.

The 104+ weeks waiting band grew fastest, both in number and as a share of the total. By December 2025 it was about 37% of the open list, up from 30% twelve months earlier ([Chart 2](docs/screenshots/chart_02_share_by_band.png)).

Adults aged 25 and over are 52% of the open list, so most people waiting are adults ([Chart 3](docs/screenshots/chart_03_open_referrals_by_age.png)).

32.4% of open referrals in December 2025 have unknown or unstated ethnicity in MI-ADHD (up from 26% a year earlier), which limits per-capita disparity analysis ([Chart 4](docs/screenshots/chart_04_open_referrals_by_ethnicity.png)).

New referrals exceed closures in 11 of 13 months, but from January to December 2025 net flow accounts for only about 17% of the change in the open list. The other 83% (about 163,000 referrals) is not explained by the published flow indicators, and February 2025 alone accounts for about 81,000 of it ([Chart 5](docs/screenshots/chart_05_inflow_outflow.png), [Chart 6](docs/screenshots/chart_06_stock_vs_flow_reconciliation.png)).

NHS England estimates that about 2.5 million people in England have ADHD, against about 562,000 open mental health referrals: a difference of roughly 1.9 million ([Chart 7](docs/screenshots/chart_07_prevalence_vs_referrals.png)). This is not a count of unmet need, since many people with ADHD are already diagnosed or have not sought an assessment.

Including community paediatrics, up to 735,157 people in England may have been waiting for an ADHD assessment in December 2025. MI-ADHD's 562,480 covers mental health services only; its Table 7 adds up to 172,677 on community paediatrics waiting lists (CHS SitRep), which NHS England uses as a proxy for children and young people waiting for ADHD assessment.

Asian children are under-represented among children diagnosed with ADHD by roughly 9:1 relative to population share. In community health services data for 2022-23 and 2023-24, 1.4% of children diagnosed with ADHD were Asian or Asian British, against about 12% of the child population (Children's Commissioner October 2024 report, Table 12, p108). Black and mixed-ethnicity children are also under-represented, while children recorded as "Other" are over-represented (14% against 3%). The report notes the "Other" group includes some children from Sikh and Arab backgrounds, so recording practice may explain part of the gap.

Recorded ADHD diagnosis rates in GP records have roughly tripled in nine years. The female rate grew 5.8x (0.16% to 0.92%) and the male rate 2.3x (0.69% to 1.63%) between 2016/17 and 2024/25. The female rate in 2024/25 is now above the male rate of 2016/17 ([Chart 8](docs/screenshots/chart_08_opensafely_prevalence_trend.png)).

Median wait from ADHD diagnosis to first medication prescription for ages 10 to 17 doubled from 18 weeks (2016/17) to 36 weeks (2024/25), per OpenSAFELY analysis. For under-10s it rose from 13 to 25 weeks.

## Method notes

Load validated against the official figure. The December 2025 open referral total computed from `data/processed/mi_adhd_feb2026.parquet` reproduces NHS England's published 562,480 exactly. See `notebooks/02_mi_adhd_ingestion.ipynb`.

Harmonised fact table reproduces every source's headline figure to the unit. The DuckDB-built `adhd_atlas_fact.parquet` reconstructs the 562,480 ADHD003 total, the OpenSAFELY 0.16%/0.92% female prevalence endpoints, and the Children's Commissioner ethnicity shares (sum to 100%). Validation queries are in `notebooks/06_harmonisation_duckdb.ipynb` and also run live on the deployed dashboard's Methodology page.

Stock-vs-flow reconciliation. MI-ADHD's flow indicators (ADHD006 closed, ADHD007 new) explain only about 17% of the change in the stock indicator (ADHD003 open) from January to December 2025. The other 83% may come from retrospective corrections under MHSDS's resubmission window, overlap between indicator definitions, or providers starting or stopping submissions. Documented in `notebooks/03_mi_adhd_eda.ipynb`, Chart 6.

Data quality flags surfaced and handled in the notebooks: mixed date formats in the same column (UK `DD/MM/YYYY` and ISO `YYYY-MM-DD`), `*` suppression for small-count cells (240 cells in the MI-ADHD February 2026 release), a 10-row discrepancy between age-group and ethnicity sums of the same indicator at the same month, and messy multi-row PDF table headers in the Children's Commissioner report.

## Limitations

MI-ADHD's open referral measure uses the MHSDS primary referral reason "neurodevelopmental conditions, excluding autism", which also covers dyslexia, dyspraxia and Tourette syndrome, so NHS England notes it is likely to overstate ADHD referrals. Some people also stay on the list after diagnosis, and one provider's November and December 2025 data is incomplete.

MI-ADHD publishes national-level data only. There is no regional, ICB, or Sub-ICB breakdown. The Children's Commissioner report partly fills the demographic dimensions but not the geographic one.

The 13-month MI-ADHD activity time series is too short for meaningful long-horizon forecasting. The 9-year OpenSAFELY series covers diagnosis and prescribing, not the waiting list itself.

ADHD waiting-time data is fragmented across UK jurisdictions. Scotland's neurodevelopmental waits are not routinely published. Wales and Northern Ireland data is not covered in this iteration.

32.4% of MI-ADHD open referrals in December 2025 have unknown or unstated ethnicity. Per-capita disparity analysis from MI-ADHD alone is limited by this.

OpenSAFELY's ADHD analysis uses GP practices running TPP software, which NHS England puts at around 44% of patients registered in England. Practices on other systems (mainly EMIS) are not in this analysis, and TPP practices are not spread evenly across England.

The Children's Commissioner ethnicity shares are for children diagnosed in community health services, are not population-weighted, and come from data whose coverage is patchy across England.

The Children's Commissioner report draws on data through 2023/24. Not as current as MI-ADHD.

This is an educational research artefact built as part of an MSc Applied AI portfolio. It is not a clinical tool, not a peer-reviewed analysis, and not a substitute for official NHS statistics.

## Corrections

December 2026: earlier versions gave an England waiting list of 2.76 million, built on a community services figure of 2,197,176 transcribed from Commons Library briefing CBP-10551. NHS England's MI-ADHD Table 7 gives 172,677 for December 2025, so the combined figure is up to 735,157, the same total NHS England publishes. Earlier versions also described the Children's Commissioner ethnicity shares as referrals (they are diagnoses), gave the unknown-ethnicity share as 22.8%, the December 2024 share waiting 104+ weeks as 29%, and averaged medians in the time-to-prescription chart. All are corrected above and in the dashboard. A correction made in early December 2026 changed OpenSAFELY coverage from 44% to 38%; that was wrong, since NHS England's analysis states around 44%, and it has been put back.

## Data sources

All data used is aggregate and publicly published. No individual patient data appears anywhere in this project.

| Source | Used in | Source licence |
|---|---|---|
| NHS England Mental Health Services Monthly Statistics (MHSDS) | Notebook 01 | Open Government Licence v3.0 |
| NHS England ADHD Management Information (MI-ADHD, Feb 2026 release) | Notebooks 02, 03 | Open Government Licence v3.0 |
| Children's Commissioner for England, "Waiting times for assessment and support for autism, ADHD and other neurodevelopmental conditions" (October 2024) | Notebook 04 | Crown Copyright; quoted under fair dealing for research |
| OpenSAFELY ADHD analysis (published with NHS England MI-ADHD, November 2025) | Notebook 05 | Open Government Licence v3.0 |
| House of Commons Library briefing CBP-10551 | Notebook 05 | Open Parliament Licence v3.0 |

## Tech stack

Python 3.11 · pandas · DuckDB · scikit-learn · Plotly · pdfplumber · Streamlit · JupyterLab. Deployed on Streamlit Community Cloud.

## How to reproduce

```bash
git clone https://github.com/noble-chidera-onyema/adhd-care-equity-tracker.git
cd adhd-care-equity-tracker
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab
```

Open the notebooks in numerical order. Notebooks 01 to 05 download their source data from NHS England and other publishers on first run. Notebook 06 reads the processed outputs of 02, 04, and 05.

To run the dashboard locally:

```bash
cd app
streamlit run streamlit_app.py
```

## Project structure

```
adhd-care-equity-tracker/
├── data/               raw, processed (mostly gitignored)
├── notebooks/          six complete notebooks (01 to 06)
├── src/                shared pipeline modules
├── app/                Streamlit dashboard (deployed)
│   ├── streamlit_app.py
│   ├── components/     theme, KPI cards, skeleton loaders
│   ├── views/          overview, waiting_times, demographics, trends, methodology
│   ├── data/           parquet loader, KPI computations, chart data
│   └── assets/         favicon, future static assets
├── docs/               screenshots and source-of-truth chart PNGs
├── tests/
├── LICENSE             All Rights Reserved
├── NOTICE.md           plain-English IP notice
├── README.md
└── requirements.txt
```

## Licence

**All Rights Reserved.** See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md). No commercial use, derivative works, redistribution, or use as machine learning training data is permitted without written permission.

---

© 2026 Noble Chidera Onyema · onyemanoble1628@gmail.com
