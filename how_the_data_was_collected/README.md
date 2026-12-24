# How the data was collected

These are the scripts used once, in December 2026, to find the founding year, the IPO year and the sector of each company. They are here to show the method. They read working files in a `work/` folder and web pages that change, and some dates were read by hand, so they do not run from start to end on their own. To get the numbers again, use `rebuild.py` in the main folder.

- `rules.md`: what counts as founded, what counts as an IPO, what is left out.
- `us/`: cleans the Field-Ritter file (funds, SPACs, partnerships, repeated listings) and adds country and sector.
- `china/`: round 1 reads CNINFO and 10jqka, round 2 looks for the real start of the business.
- `japan/`: reads the Japanese Wikipedia pages saved in `raw/`. It also used short lists of IPOs from Japanese brokers, not copied here, to confirm about 400 IPOs and to correct four listing years.
- `merge_*.py`: puts the countries together.
