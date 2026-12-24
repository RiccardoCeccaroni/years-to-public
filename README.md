# Years to public

How many years does a company take from its founding to its IPO? This page answers for the United States, China and Japan, by sector and by year.

**[Open the interactive page](https://claude.ai/artifact/XZT86Z17Hg1XosgLjf7tF9)**

## Short answer

For IPOs since 2001, the typical (median) company analyzed waited:

| Country | Years | Companies analyzed |
|---|---|---|
| United States | 10 | 2,764 |
| China (mainland, until 2023) | 14 | 2,817 |
| Japan | 16 | 1,509 |

## What is here

- `index.html`: the whole page in one file. Download it and open it in a browser.
- `data/totals.csv`: the totals by country, period and sector.
- `make_data.py`: how the totals are computed from the table of companies.

The table of companies is not included, because the sources do not clearly allow republishing it. Results based on fewer than 20 companies are left out.

## Limits

- Only companies that did go public are analyzed. Most companies never do, so the numbers say how long the wait was, not how likely an IPO is.
- Founded means when the business started. Only IPOs count: no SPACs, no funds.
- Japan covers about 62% of its IPOs since 2001 and misses young firms. A published figure is 13.8 years.
- Many Chinese founding dates are legal registrations, so the real wait is probably longer. Before 2001 they are not reliable.
- The sector is unknown for about 15% of US companies since 2001, and for close to half before.

## Sources

US: Field-Ritter dataset of company founding dates, by Jay Ritter, University of Florida. China and Japan: Wikidata, Wikipedia, FinanceDatabase and public listings data. Map outlines: Natural Earth.

AI tools were used to collect the data and build the page.
