# Excel analysis: GLP-1 adverse event reports

A small Excel workbook built from `monthly_by_drug.csv` (FAERS reports for semaglutide, tirzepatide and dulaglutide, 330,149 reports in total).

## What is in the workbook
- **Reports by year**: a PivotTable and PivotChart of report counts by year and drug.
- **Serious reports %**: a PivotTable of total vs serious reports by drug, with semaglutide split into normal and spike months, plus a "% serious" formula column.
- **Data**: the source table, with a helper column for the year.

## Finding
For semaglutide, 78% of reports were serious in normal months vs 21% in the spike months. This matches the main project: spike months have a different mix of reports.

## Method
Excel Table, helper column (year), PivotTables, PivotChart, and a % formula.