# Years to public

How many years does a company take from its founding to its IPO? This page answers for the United States, China and Japan, by sector and by year.

**[Open the interactive page](https://claude.ai/artifact/XZT86Z17Hg1XosgLjf7tF9)** · **[Read the blog post](https://variablethoughts.com/?p=192)**

## Short answer

For IPOs since 2001, the typical (median) company analyzed waited:

| Country | Years | Companies analyzed |
|---|---|---|
| United States | 10 | 2,755 |
| China (mainland, until 2023) | 14 | 2,817 |
| Japan | 16 | 1,509 |

## What is here

- `index.html`: the whole page in one file. Download it and open it in a browser.
- `data/totals.csv`: the totals by country, period and sector.
- `make_data.py`: how the totals are computed from the table of companies.

The table of companies is not included, because the sources do not clearly allow republishing it. Results based on fewer than 20 companies are left out.

## Limits

- Only companies that did go public are analyzed. Most companies never do, so the numbers say how long the wait was, not how likely an IPO is.
- Founded means when the business started. SPACs and funds are left out.
- Japan covers about 63% of its IPOs since 2001 and misses young firms, so the real wait is probably shorter: Jay Ritter's median for 2001-2025 is 13.8 years. For most Japanese companies the first listing date is known, but not whether it was an IPO.
- China covers about 64% of its listings since 2001, almost none from 2016 to 2018, and stops in 2023.
- Many Chinese founding dates are legal registrations, so the real wait is probably longer. Before 2001 they are not reliable, so do not compare those rows of `totals.csv`.
- The sector is unknown for about 15% of US companies since 2001, and for close to half before.

## Sources

US: Field-Ritter dataset of company founding dates, as used in Field and Karpoff (2002), Journal of Finance 57(5), and Loughran and Ritter (2004), Financial Management 33(3), from the website of Jay Ritter, University of Florida. China and Japan: Wikidata, Wikipedia, FinanceDatabase and public listings data (for China: CNINFO, 10jqka). Map outlines: Natural Earth.

AI tools were used to collect the data and build the page.
