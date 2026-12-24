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

## Redo it from scratch

```
pip install pandas openpyxl
python rebuild.py
```

It takes about a minute. It builds the table of companies, one row each with founding year, IPO year and sector, in `build/companies.csv`. Then it computes every number again and tells you if they match the page.

Three sources do not clearly allow others to republish their files, so they are not in this repository. The script downloads them for you (about 70 MB):

| Source | Used for | Why it is not copied here |
|---|---|---|
| Field-Ritter file, University of Florida | US names and dates | Asks for credit, says nothing about republishing |
| CNINFO company profiles, from a [copy on GitHub](https://github.com/Yuis1/LLM4Stock) | Chinese listing and registration dates | The copy has no licence |
| 10jqka company pages, from a [copy on GitHub](https://github.com/lemonhu/stock-knowledge-graph) | The same, for older companies | 10jqka does not allow redistribution |

If one of these links stops working, get the file elsewhere, put it in `build/` with the name used in `rebuild.py`, and run the script again. If a file has been updated since December 2026, the script says so and the numbers can move a little.

## What is here

- `rebuild.py`: downloads the sources and rebuilds everything.
- `make_data.py`: how the totals are computed from the table of companies.
- `index.html`: the whole page in one file. Download it and open it in a browser.
- `data/totals.csv`: the totals by country, period and sector.
- `data/japan.csv`: the Japanese companies, with dates and sources, except 18 that listed in the US and come from the US file.
- `data/china.csv`: the Chinese companies, with sector and source, and the founding year when it does not come from CNINFO or 10jqka.
- `data/us_labels.csv`: for each row of the US file, the country, the sector, and why it was left out if it was. The `key` is a code made from the row, so the file contains no US company names or dates.
- `raw/`: the Japanese and Chinese Wikipedia pages and the Wikidata list as they were downloaded in December 2026.
- `how_the_data_was_collected/`: the rules and the scripts used to find the dates. Some founding years were read by hand from the source, so this part is there to be checked, not run in one go.

Results based on fewer than 20 companies are left out of the totals.

## Limits

- Only companies that did go public are analyzed. Most companies never do, so the numbers say how long the wait was, not how likely an IPO is.
- Founded means when the business started. SPACs and funds are left out.
- Japan covers about 63% of its IPOs since 2001 and misses young firms, so the real wait is probably shorter: Jay Ritter's median for 2001-2025 is 13.8 years. For most Japanese companies the first listing date is known, but not whether it was an IPO.
- China covers about 64% of its listings since 2001, almost none from 2016 to 2018, and stops in 2023.
- Many Chinese founding dates are legal registrations, so the real wait is probably longer. Before 2001 they are not reliable, so do not compare those rows of `totals.csv`.
- The sector is unknown for about 15% of US companies since 2001, and for close to half before.

## Sources

US: Field-Ritter dataset of company founding dates, as used in Field and Karpoff (2002), Journal of Finance 57(5), and Loughran and Ritter (2004), Financial Management 33(3), from the website of Jay Ritter, University of Florida. China and Japan: Wikidata, Wikipedia, FinanceDatabase and public listings data (for China: CNINFO, 10jqka). Map outlines: Natural Earth.

## Licences of the data

- `data/japan.csv`, `raw/japan_wikipedia_pages.jsonl.gz` and `raw/china_wikipedia_pages.jsonl.gz` come from Wikipedia: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The page titles are in the files, and the authors are in the history of each page. In `japan.csv` the text was shortened to dates and short quotes.
- `raw/wikidata_listed_companies.csv.gz` comes from Wikidata: CC0.
- Many founding years in `data/china.csv` and many sectors come from company descriptions in [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase), MIT licence, copyright Jeroen Bouma. Three Japanese companies listed in Hong Kong come from [urop-hk-ipo](https://github.com/GZ-November/urop-hk-ipo), MIT licence, copyright 2026 UROP HK IPO Research Team.

AI tools were used to collect the data and build the page.
