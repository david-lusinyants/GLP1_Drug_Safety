# Project 3 Learning Log

## What went wrong, and what I changed
- **A failed download page silently dropped data.** A 404 in the middle of paging through the API lost about 90% of April 2026 semaglutide reports. I caught it by checking monthly counts against the API totals, then added a gap check and re-download.
- **My first search missed reports filed under brand names.** Wegovy reports were not found by the generic drug name alone. I rebuilt the search to include brand names and re-pulled the data.
- **A blended semaglutide number was misleading.** The 17 spike months come from a different report population (about 94% US, about 21% serious versus about 78% in normal months). Averaging them together hid that, so I split them out.
- **My "device problem" category was too broad.** It caught Rybelsus pill reports (2.1%), which have no pen. I split pen and device problems into their own category.
- **I worked in the wrong project folder once.** Now I check the terminal path before running anything.
- **My export script stacked brand labels.** Brands showed up with duplicated names in Tableau. I fixed the label logic in the export script.

## What I learned
- Always check row counts against the source after a download.
- A count of reports is not a rate of risk. It reflects use, attention and reporting style.
- PRR is a reporting signal, and a narrow confidence interval does not make it proof of harm.
- Reporting style differs by manufacturer, which I could not test with the columns I pulled.
- Clean dashboards take real effort: axis titles, legends and layout decide whether a recruiter can read it.