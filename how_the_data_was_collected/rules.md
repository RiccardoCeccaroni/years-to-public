# Fixed rules for the collection (23 Dec 2026)
Measure: IPO year minus founding year, in calendar years. Median is the main figure.
1. Founded = year the business started operating or was founded. NOT legal registration, NOT the current holding company. If only a legal/incorporation date exists, still record it, with founded_basis=legal.
2. Only IPOs: the company's FIRST sale of shares to the public together with a first exchange listing. Exclude direct listings, listings by introduction, spin-offs whose shares were just handed to the parent's holders, SPACs/shells, SPAC mergers, funds, trusts, REIT-like vehicles, moves between markets, secondary/foreign listings of already listed firms, and companies that listed before the exchange existed or re-opened in bulk (e.g. Tokyo 1949).
   A privatisation or carve-out sold through an IPO IS an IPO: keep, set group=state or group=carveout.
3. If a company listed more than once, only the first IPO counts. A later one is dropped, never used as the first.
4. Merged before IPO: founding year of the older business. Carve-outs: the unit's own start.
5. Country = headquarters at IPO, or best available. Not the exchange, not a tax-haven registration.
6. Go as far back in time as there is data. Never fill a date from memory or guess; blank is fine.
7. Every row carries a source for each date and a grade: A = official or two agreeing sources; B = one decent source; C = weak or inferred.
8. ipo_status: confirmed (a source says IPO), listing_only (only a first listing date is known, IPO not proven), not_ipo (excluded, with the reason).
9. Never publish or label individuals.

Sector list (use exactly): Technology; Healthcare; Banks & insurance; Other finance; Consumer goods; Retail & services; Industrials; Materials & mining; Energy; Utilities; Real estate; Media & telecoms; Transport; Unknown.
sector_basis: source / inferred (from name or description) / none.

Output columns, one CSV per region, UTF-8:
id,name,name_local,country,exchange,founded_year,founded_basis(business|legal|unclear),founded_source,ipo_year,ipo_status(confirmed|listing_only|not_ipo),ipo_source,group(normal|state|carveout),sector,sector_basis,failed_or_delisted(yes|no|unknown),grade(A|B|C),excluded_reason,licence_ok_to_republish(yes|no|unknown),wikidata_qid
