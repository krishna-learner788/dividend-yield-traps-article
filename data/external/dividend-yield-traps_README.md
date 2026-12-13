# High-Dividend Yield Traps: Returns and Dividend Cuts of the Highest-Yielding US Stocks, 2013–2026 (dataset)

We sorted 13,260 yearly snapshots of US dividend payers worth $1B+ by yield, 2013–2025. The top 5% (median yield 10.4%) cut their dividend 36% of the time the next year and lagged similar-sized stocks.

Full study with charts and methodology: [High-Dividend Yield Traps: Returns and Dividend Cuts of the Highest-Yielding US Stocks, 2013–2026](https://www.quotelinks.com/research/dividend-yield-traps.html)

## Key findings

- Each June from 2013 to 2025, we sorted every US dividend payer worth $1 billion or more by its dividend yield — 13,260 company-years in all — and followed the stock for 12 months.
- High yields often came before cuts: 18% of the highest-yield quintile (median yield 5.3%) cut their dividend by 25% or more the next fiscal year, against 4%–5% of the middle groups.
- The very highest yields were the riskiest: of the top 5% (median yield 10.4%), 36% cut; of stocks yielding 10% or more, 49%.
- High yield did not mean higher returns: the top 5% returned −3.7 pts versus similar-sized stocks over 12 months, and the highest quintile −0.5 pts, against +1.3 pts for the lowest yields.
- The highest-yield group beat the middle group in only 6 of 13 years; about half of its members were real estate and financial companies.

## File

`dividend-yield-traps.csv` — 13,260 rows, 10 columns, UTF-8, comma-separated, header row.

Every company-year in the study — formation month, symbol, company, sector, market value, dividend yield, yield quintile, 12-month return and return versus size peers, and whether the dividend was cut the next fiscal year — is in the CSV (13,260 rows). It is free to download and reuse with a link to this page.

### Columns

- `formation_month_end`
- `symbol`
- `company`
- `sector`
- `market_value_usd`
- `dividend_yield`
- `yield_quintile`
- `return_12m`
- `excess_vs_size_peers_12m`
- `dividend_cut_next_fiscal_year`

### Conventions

- Columns ending in `_usd` are US dollars (nominal).
- Shares, ratios, returns and other percentages are decimal fractions (0.25 = 25%).
- Dates are written as YYYYMMDD, YYYY-MM-DD or YYYY-MM.
- Empty cell = value not available or not comparable.

## Methodology

Yield. Cash dividends paid in the company's latest fiscal year, from the cash flow statement of its most recent 10-K filed before the end of June, divided by its market value at the end of June. Companies worth at least $1 billion that paid a dividend; yields above 50% treated as errors and excluded. REITs and other financial companies are included.

Groups. Companies sorted into five equal groups (quintiles) by yield each June, 2013–2025; the top 5% is the highest-yielding twentieth.

Dividend cut. Cash dividends paid in the next fiscal year at least 25% below the year used for the yield, including dividends eliminated. Based on total cash paid, so it also flags the end of special dividends and changes in share count.

Returns. Total return (split- and dividend-adjusted) over the 12 months from the end of June, to the last trading price for stocks that stopped trading. Benchmark: average return of US stocks worth at least $100 million in the same market-value quintile.

Limitations. The yield uses dividends already paid, not the current dividend rate, so it lags announced changes. Companies that pay dividends to preferred shareholders or partnership units may be overstated.

Data: SEC 10-K filings and closing prices, 2013–2026.

## Related Quotelinks data

- [Highest dividend yield stocks](https://www.quotelinks.com/dividends/): dividend history and growth for every current payer
- [Best performing US stocks this year](https://www.quotelinks.com/chart/): price charts and returns for every US stock

## License and citation

Creative Commons Attribution 4.0 International (CC BY 4.0), <https://creativecommons.org/licenses/by/4.0/>. Free to share and adapt, including commercially, with attribution to Quotelinks and a link to the study page.

Cite as: Quotelinks Research, "High-Dividend Yield Traps: Returns and Dividend Cuts of the Highest-Yielding US Stocks, 2013–2026," December 1, 2026, <https://www.quotelinks.com/research/dividend-yield-traps.html>. Licensed under CC BY 4.0.

Snapshot data: published once, not updated. More studies: [Quotelinks Research](https://www.quotelinks.com/research/) · Data and tools: [Quotelinks.com](https://www.quotelinks.com/)
