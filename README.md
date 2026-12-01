# GLP-1 Drug Safety: What FAERS Reports Show for Semaglutide, Tirzepatide and Dulaglutide

**Live dashboard:** https://public.tableau.com/app/profile/david.lusinyants/viz/GLP1_Drug_Safety/Dashboard1

## Question
FDA adverse event reports (FAERS) look very different across three GLP-1 drugs. How much of that difference comes from what the drug does, how it was used (dosing and use errors), and how the pen device behaves, versus how reports happen to get filed?

## Data
- FAERS via the openFDA API, reports where the drug is the suspect drug: semaglutide 91,108, tirzepatide 172,329, dulaglutide 66,712 (330,149 total).
- The dashboard covers reports received through August 2026. September 2026 is excluded because it is incomplete.
- MAUDE (FDA device reports) was checked and kept only as a scope note.

## Method
- Python downloads and cleans the reports; SQLite and SQL build the analysis tables.
- Every report is sorted into reaction categories, grouped into three buckets: what the drug does, how it was used, and pen and device problems.
- Proportional reporting ratio (PRR) with 95% confidence intervals compares each drug with the other two, for each category. A sensitivity run excludes semaglutide's spike months.
- Tableau Public dashboard: monthly trend, spike months, PRR forest plot, brand comparison, pen problems by year.

## What the data shows
- Semaglutide has 17 spike months in report counts. Those months look like a different report population (about 94% US reports, roughly 21% serious versus about 78% in normal months), so I show them separately rather than blending them in.
- Pen and device problems are reported far more often for semaglutide brands. Wegovy is highest (8.3% of reports), then Ozempic (3.0%), versus about 1% or less for Mounjaro, Zepbound and Trulicity.
- Semaglutide's pen and device problems stand out the most on the PRR chart, at about 5 times the rate of the other two drugs.

## Limits
- FAERS reports are voluntary. Counts reflect how many people use a drug, how much attention it gets and how it is reported, not how risky it is.
- PRR is a reporting signal, not proof of harm. The intervals are narrow because the data is large.
- Manufacturer reporting style is a likely confound: Novo brands (Ozempic, Wegovy, Rybelsus) use mechanical device terms, while Lilly brands (Mounjaro, Zepbound) and Trulicity mostly use "injury associated with device". I could not test this with the columns I pulled.
- The pen chart starts in 2021. A few odd early reports for brands not yet on the market are hidden.

## Files
- `scripts/` numbered in run order; `04_Dashboard/` holds the CSVs used by Tableau.
- Raw downloads and the API key (`.env`) are not in this repo.