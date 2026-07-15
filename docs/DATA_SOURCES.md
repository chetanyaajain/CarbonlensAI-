# Data Sources

The MVP ships with small synthetic sample data so the repository is runnable immediately. The production build should replace or augment it with the following public sources.

## CDP

- Official portal: https://data.cdp.net/
- CDP data page: https://cdp.net/en/data
- Use for company emissions disclosures, especially Scope 1, Scope 2, Scope 3, methodology, and reporting year.

Engineering notes:

- Build a canonical company table.
- Normalize aliases such as legal name, brand name, ticker, and LEI.
- Store raw rows separately from normalized emissions facts.

## SBTi

- Official target dashboard: https://sciencebasedtargets.org/companies-taking-action
- Use for approved, committed, removed, and net-zero target status.

Engineering notes:

- Sync monthly.
- Keep target status history, not only latest status.
- Join against company aliases and country/sector metadata.

## SEC EDGAR

- Official API page: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- Use for 10-K, 20-F, climate-risk disclosures, and exhibit text.

Engineering notes:

- Respect SEC fair-access guidance.
- Cache filings by CIK and accession number.
- Extract climate sections separately from whole filings.

## IPCC AR6 WGIII

- Official report page: https://www.ipcc.ch/report/ar6/wg3/
- Use for science grounding and mitigation pathway benchmarks.

Engineering notes:

- Chunk by section and paragraph.
- Store citations with page/section metadata.
- Keep benchmark snippets concise and traceable.

## News And Event Data

Recommended options:

- GDELT for large-scale free news/event retrieval.
- NewsAPI for smaller MVP demos.
- Company press releases from investor-relations pages.

Engineering notes:

- Embed article chunks.
- Deduplicate syndicated articles.
- Separate allegations, regulatory actions, and company-authored press releases.

