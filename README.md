# ADHD Care Equity Tracker UK

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25306748.svg)](https://doi.org/10.5281/zenodo.25306748)

> Educational research artefact, not a clinical tool. Findings are aggregate and must not be used in individual clinical decisions.

A consolidation of publicly available ADHD waiting-time data for England, with documented data quality limitations.

**Author:** Noble Chidera Onyema
**MSc Applied Artificial Intelligence and User Experience, Abertay University (2026)**
**Live dashboard:** [adhd-care-equity-tracker-uk-noble-chidera-onyema.streamlit.app](https://adhd-care-equity-tracker-uk-noble-chidera-onyema.streamlit.app)
**Contact:** onyemanoble1628@gmail.com

---

## What this project is

ADHD waiting-time data in the UK is fragmented across multiple sources, four nations, and two access mechanisms (routine publications and FOI requests). This project brings the England data together in one dashboard, working mainly from NHS England's ADHD Management Information (MI-ADHD) publication, first released in May 2025. The data runs to September 2026 (MI-ADHD November 2026 release). Despite the name, it covers England only; Scotland, Wales and Northern Ireland are not covered yet (see Limitations).

## What's built

| Notebook | Source | Status |
|---|---|---|
| `notebooks/01_ingestion.ipynb` | NHS England MHSDS time series (April 2016 to February 2026) | Complete; background dataset, not used by the dashboard |
| `notebooks/02_mi_adhd_ingestion.ipynb` | MI-ADHD February 2026 release (data to December 2025) | Complete; validated to the unit against 562,480 |
| `notebooks/02b_mi_adhd_2026_releases.ipynb` | MI-ADHD August and November 2026 releases (data to September 2026), region and ICB files, GP registered patients | Complete; nine published headline figures checked |
| `notebooks/03_mi_adhd_eda.ipynb` | MI-ADHD analysis of the February 2026 release, seven charts (the December 2025 baseline) | Complete |
| `notebooks/04_uk_neurodev_consolidation.ipynb` | Children's Commissioner ND waiting times report (October 2024) | Complete; eleven tables extracted, demographic equity finding surfaced |
| `notebooks/05_opensafely_and_commons_library.ipynb` | OpenSAFELY ADHD diagnosis and prescribing analysis (9-year series) + House of Commons Library briefing CBP-10551 | Complete |
| `notebooks/06_harmonisation_duckdb.ipynb` | DuckDB join across all sources, national, region and ICB | Complete; 64,075-row fact table; five validation queries |
| `app/streamlit_app.py` | Public Streamlit dashboard, six views over the harmonised data | Live |

## Scope decisions worth recording

Notebook 04 was originally scoped as ADHD UK patient survey ingestion. Replaced with the Children's Commissioner October 2024 report, a statutory body's analysis of mental health (MHSDS) and community health (CSDS) data, with demographic breakdowns that MI-ADHD does not publish. ADHD UK is a campaigning charity; their published material is narrative rather than structured.

Notebook 05 was originally scoped as Right to Choose provider data scraping. Replaced with OpenSAFELY's 9-year analysis of ADHD diagnosis and prescribing rates published alongside MI-ADHD, plus headline figures from House of Commons Library briefing CBP-10551. OpenSAFELY's series is longer, cleaner, and more authoritative than scraped provider pages.

Notebook 07 (forecasting) was dropped from scope. MI-ADHD's activity series starts in December 2024, and the stock-flow reconciliation gap (see below) is too large, to support credible long-horizon projection. A short illustrative extrapolation with heavy caveats was considered and rejected, because presenting noisy data with modelling polish would have weakened the project.

## Headline findings

All figures drawn from the source datasets listed below. Chart numbers refer to PNGs in `docs/screenshots/`. Charts 1 to 8 are the December 2025 baseline (notebooks 03 and 05); charts 9 to 11 carry the data to September 2026 (notebook 02b).

In September 2026 there were 835,390 open referrals in NHS mental health services that may be for an ADHD assessment, up 55% from 538,265 in September 2025 ([Chart 9](docs/screenshots/chart_09_open_referrals_by_band_2026.png)). In December 2024 the list was about 366,000. Part of the rise is a recording effect: the list jumped by about 83,000 in February 2025, when net new referrals that month were under 2,000.

Most people on the list have not been seen. 597,835 open referrals (72%) had no first contact recorded in September 2026, and 316,745 of those had been waiting a year or more.

269,760 referrals had been open for 104 weeks or more in September 2026, up from 189,715 a year earlier. As a share of the list, the 104+ band rose from 30% in December 2024 to a peak of 38% in February 2026, and was 32% in September 2026, because new referrals have swelled the shorter bands.

New referrals rose from about 16,000 a month at the end of 2024 to over 38,000 in September 2026. Within the November 2026 release, the open list grew by 297,125 from September 2025 to September 2026, but new minus closed referrals add up to only 101,540 (34%). The other 195,585 is not explained by the published flows ([Chart 10](docs/screenshots/chart_10_stock_vs_flow_2026.png)). On the February 2026 release, as first published, flows explained 17% of the growth from December 2024 to December 2025, leaving about 163,000 unexplained, 81,000 of it in February 2025 ([Chart 6](docs/screenshots/chart_06_stock_vs_flow_reconciliation.png)).

Later releases revise earlier months substantially. December 2025 was first published as 562,480 open referrals and is 580,140 in the November 2026 release (+3.1%); October 2025 moved from 534,980 to 584,540 (+9.3%).

Including community paediatrics, up to 959,662 people in England may have been waiting for an ADHD assessment in June 2026 (780,430 in mental health services and 179,232 on community paediatrics lists, the CHS SitRep figure NHS England uses as a proxy for children and young people). June 2026 is the last month MI-ADHD published both; the equivalent December 2025 figure was 735,157.

Where people live makes a large difference. Open referrals per 1,000 registered patients range from 5.9 in Somerset ICB to 24.9 in Shropshire, Telford and Wrekin ICB, a 4.2-fold difference. The share of an ICB's list open 104 weeks or more runs from 7% (Northamptonshire) to 51% (Devon), and the share with no first contact from 56% (Somerset) to 90% (Hampshire and Isle of Wight) ([Chart 11](docs/screenshots/chart_11_icb_open_referrals_per_1000.png)). Of the seven NHS regions, the South East has both the highest rate (17.1 per 1,000) and the largest share open 104+ weeks (39%); London has the lowest rate (10.1).

Adults aged 25 and over are 53% of the open list in September 2026, and women and girls 52%.

47.6% of open referrals in September 2026 have unknown or unstated ethnicity, up from 32.4% in December 2025 as first published. Per-capita disparity analysis by ethnicity from MI-ADHD is not possible.

Asian children are under-represented among children diagnosed with ADHD by roughly 9:1 relative to population share. In community health services data for 2022-23 and 2023-24, 1.4% of children diagnosed with ADHD were Asian or Asian British, against about 12% of the child population (Children's Commissioner October 2024 report, Table 12, p108). Black and mixed-ethnicity children are also under-represented, while children recorded as "Other" are over-represented (14% against 3%). The report notes the "Other" group includes some children from Sikh and Arab backgrounds, so recording practice may explain part of the gap.

Recorded ADHD diagnosis rates in GP records have roughly tripled in nine years. The female rate grew 5.8x (0.16% to 0.92%) and the male rate 2.3x (0.69% to 1.63%) between 2016/17 and 2024/25. The female rate in 2024/25 is now above the male rate of 2016/17 ([Chart 8](docs/screenshots/chart_08_opensafely_prevalence_trend.png)).

Median wait from ADHD diagnosis to first medication prescription for ages 10 to 17 doubled from 18 weeks (2016/17) to 36 weeks (2024/25), per OpenSAFELY analysis. For under-10s it rose from 13 to 25 weeks.

NHS England estimated in August 2026 that about 2.5 million people in England have ADHD. This is not a count of unmet need, since many people with ADHD are already diagnosed or have not sought an assessment ([Chart 7](docs/screenshots/chart_07_prevalence_vs_referrals.png), December 2025 baseline).

## Method notes

Each MI-ADHD release is checked against its own publication page before use. Notebook 02 reproduces the February 2026 release's 562,480 (December 2025) exactly. Notebook 02b reproduces 780,430, 179,232 and 959,662 (June 2026, August 2026 release) and 835,390, 22,615 and 9,345 (September 2026, November 2026 release) exactly. For new referrals in September 2026 the age groups sum to 38,385 against a published 38,365; no breakdown in the file reproduces the headline, so NHS England appears to compute it before rounding every cell to the nearest five.

The national series takes each month from the most recent release that covers it: December 2024 to May 2025 from February 2026, June to August 2025 from August 2026, and September 2025 to September 2026 from November 2026. Every published value is kept (`mi_adhd_vintages.parquet`) so revisions can be shown. The stock-vs-flow test uses one release at a time, so revisions do not leak into it. The combined mental health plus community paediatrics estimate pairs both parts from the same release, which reproduces NHS England's published totals.

Region and ICB rates use NHS England's Patients Registered at a GP Practice (September 2026) as the denominator: all ages, children 0 to 17 and adults 18 and over, to line up with MI-ADHD's age groups. All 36 ICB codes match between the two publications.

The harmonised fact table (`adhd_atlas_fact.parquet`, built in notebook 06) carries national, region and ICB rows, identified by `geo_level` and `geo_code`. Five validation queries run in notebook 06 and again live on the dashboard's Methodology page: the September 2026 open list (835,390), the June 2026 combined estimate (959,662), ICB rows summing to the national total within rounding, the OpenSAFELY female prevalence endpoints, and the Children's Commissioner ethnicity shares summing to 100%.

Data quality flags surfaced and handled in the notebooks: mixed date formats in the same column (UK `DD/MM/YYYY` and ISO `YYYY-MM-DD`), `*` suppression for small-count cells (240 in the February 2026 release, 269 in the November 2026 national file), two separate unknown-ethnicity codes ("UNKNOWN" and "Not Known") that are combined for display, small differences between age-group, ethnicity and gender sums of the same indicator at the same month, and messy multi-row PDF table headers in the Children's Commissioner report.

## Limitations

MI-ADHD's open referral measure uses the MHSDS primary referral reason "neurodevelopmental conditions, excluding autism", which also covers dyslexia, dyspraxia and Tourette syndrome, so NHS England notes it is likely to overstate ADHD referrals. Some people also stay on the list after diagnosis.

Later releases revise earlier months, sometimes by several per cent. The newest months shown may change.

Region and ICB comparisons are indicative. The files break down by age only; NHS England does not say whether a referral is assigned to the patient's ICB or the provider's; 5,350 referrals in September 2026 could not be assigned; and children assessed in community paediatrics are not counted, so child rates partly reflect where each area assesses children. Year-on-year growth by ICB is not reported because some ICBs' figures jump by several hundred per cent as providers start submitting.

From November 2026 MI-ADHD no longer includes the community paediatrics waiting list or the estimated prevalence of ADHD. The combined estimate therefore stops at June 2026.

The MI-ADHD activity series starts in December 2024, too short for meaningful long-horizon forecasting. The 9-year OpenSAFELY series covers diagnosis and prescribing, not the waiting list itself.

ADHD waiting-time data is fragmented across UK jurisdictions. Scotland's neurodevelopmental waits are not routinely published. Wales and Northern Ireland data is not covered in this iteration.

Nearly half (47.6%) of MI-ADHD open referrals in September 2026 have unknown or unstated ethnicity.

OpenSAFELY's ADHD analysis uses GP practices running TPP software, which NHS England puts at around 44% of patients registered in England. Practices on other systems (mainly EMIS) are not in this analysis, and TPP practices are not spread evenly across England.

The Children's Commissioner ethnicity shares are for children diagnosed in community health services, are not population-weighted, and come from data whose coverage is patchy across England. The report draws on data through 2023/24.

This is an independent educational research artefact. It is not a clinical tool, not a peer-reviewed analysis, and not a substitute for official NHS statistics.

## Corrections

December 2026: earlier versions gave an England waiting list of 2.76 million, built on a community services figure of 2,197,176 transcribed from Commons Library briefing CBP-10551. NHS England's MI-ADHD Table 7 gives 172,677 for December 2025, so the combined figure for that month is up to 735,157, the same total NHS England publishes. Earlier versions also described the Children's Commissioner ethnicity shares as referrals (they are diagnoses), gave the unknown-ethnicity share as 22.8%, the December 2024 share waiting 104+ weeks as 29%, and averaged medians in the time-to-prescription chart. A correction made in early December 2026 changed OpenSAFELY coverage from 44% to 38%; that was wrong, since NHS England's analysis states around 44%, and it has been put back. The stock-flow finding was previously described as running from January to December 2025; the flows cover January to December, but the change is measured from December 2024. All are corrected above and in the dashboard.

Also December 2026: the dashboard was updated from the February 2026 release (data to December 2025) to the November 2026 release (data to September 2026), with a new Regions and ICBs page and first-contact measures. Figures quoted from the December 2025 baseline elsewhere (for example 562,480 open referrals, 37% waiting 104+ weeks, 32.4% unknown ethnicity) were correct for the release they came from.

## Data sources

All data used is aggregate and publicly published. No individual patient data appears anywhere in this project.

| Source | Used in | Source licence |
|---|---|---|
| NHS England Mental Health Services Monthly Statistics (MHSDS) | Notebook 01 | Open Government Licence v3.0 |
| NHS England ADHD Management Information (MI-ADHD), February 2026 release | Notebooks 02, 02b, 03 | Open Government Licence v3.0 |
| NHS England ADHD Management Information (MI-ADHD), August 2026 and November 2026 releases, national, region and ICB files | Notebook 02b | Open Government Licence v3.0 |
| NHS England, Patients Registered at a GP Practice, September 2026 | Notebook 02b | Open Government Licence v3.0 |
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

Run the notebooks in this order: 01, 02, 02b, 03, 04, 05, 06. Each downloads its source data from NHS England and other publishers on first run. Notebook 06 reads the processed outputs of 02b, 04 and 05.

To check that the data still reproduces the published figures, run the tests from the repository root:

```bash
pytest
```

They repeat the five validation checks from the dashboard's Methodology page, plus one for the male prevalence growth quoted above.

To run the dashboard locally:

```bash
cd app
streamlit run streamlit_app.py
```

## Project structure

```
adhd-care-equity-tracker/
├── data/               raw, processed (gitignored except the fact table the dashboard reads)
├── notebooks/          seven notebooks (01, 02, 02b, 03 to 06)
├── src/                empty package, reserved for shared pipeline code
├── app/                Streamlit dashboard (deployed)
│   ├── streamlit_app.py
│   ├── components/     theme, KPI cards, skeleton loaders
│   ├── views/          overview, waiting_times, demographics, regions, trends, methodology
│   ├── data/           parquet loader, KPI computations, chart data
│   └── assets/         favicon
├── docs/               chart PNGs and portfolio screenshots
├── tests/              pytest checks against the published figures
├── CITATION.cff        how to cite this project
├── LICENSE             MIT licence (code)
├── NOTICE.md           licence summary and third-party data
├── README.md
└── requirements.txt
```

## How to cite

GitHub shows a "Cite this repository" button, built from [CITATION.cff](CITATION.cff). In text:

Onyema, N. C. (2026). *ADHD Care Equity Tracker UK* (Version 1.0.0) [Software and dashboard]. Zenodo. https://doi.org/10.5281/zenodo.25306748

This DOI always points to the latest version. Each release also has its own DOI, listed on Zenodo.

## Licence

The code is under the [MIT licence](LICENSE). The text, findings and charts are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You can reuse and adapt both, including commercially, as long as you credit the author. The source data keeps its publishers' licences, listed in [NOTICE.md](NOTICE.md).

Comments, corrections and reuse are welcome: open an issue or email onyemanoble1628@gmail.com.

---

© 2026 Noble Chidera Onyema · onyemanoble1628@gmail.com
