# @@title@@

aibiodeals is a free tracker of 2026 AI drug discovery funding rounds and pharma partnerships, with every deal linked to its primary source. It records upfront payments separately from milestones and headline values. The live tracker is updated daily at [aibiodeals.com](https://aibiodeals.com).

**Contents:** [Files](#files) · [Column dictionary](#column-dictionary) · [Method](#method) · [Usage](#usage) · [How to cite](#how-to-cite) · [License](#license)

**Canonical source:** [aibiodeals.com](https://aibiodeals.com)  
**Last updated:** @@date@@  
**License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with attribution to [aibiodeals.com](https://aibiodeals.com).

This is a snapshot. For the latest data, visit [aibiodeals.com](https://aibiodeals.com), browse [all 2026 deals](https://aibiodeals.com/deals.html), or use the [live JSON feed](https://aibiodeals.com/data/deals.json).

## Files

- [data/aibiodeals-2026.csv](@@base@@data/aibiodeals-2026.csv): UTF-8 CSV, one row per deal, with the original values preserved.
- [data/aibiodeals-2026.json](@@base@@data/aibiodeals-2026.json): the same records as a JSON array. In JSON, amount_usd and upfront are integers or null; longevity is a boolean; the remaining columns are strings. The snapshot date is also stored in [data/snapshot.json](@@base@@data/snapshot.json).

## Snapshot statistics

All figures below are computed from this CSV.

| Measure | Value |
| --- | --- |
@@stats@@

@@upfront@@

Funding and partnership headline values are summed separately. Partnership headline values can include future milestone payments and should not be read as cash already paid. Do not add upfront or milestones to amount_usd, because headline values may already include those components.

## Column dictionary

| Column | Description |
| --- | --- |
@@dictionary@@

## Amounts and undisclosed values

- Numeric amounts are in whole US dollars. Amounts reported in other currencies may be converted approximately to USD; original currencies and context can appear in amount_label or notes. If a source gives only another currency, the USD field may be left empty and the original amount retained as text.
- An empty CSV field, or null in JSON, means no value is recorded. It does **not** mean zero. Empty amounts are excluded from sums.
- When there is no single numeric USD headline value, amount_usd is empty and amount_label may preserve descriptions such as Undisclosed, Amount unverified, Over RMB 100M, or Up to KRW 503.5B. Approximate, minimum, maximum, and per-program descriptions should be interpreted as written.
- On aibiodeals.com, a deal displays its numeric amount first, then its amount_label, then a disclosed upfront amount if available; otherwise it displays Undisclosed.
- Upfront payments, milestone payments, and headline values are separate. A partnership may disclose only some of these terms.

| amount_label in this snapshot | Deals |
| --- | --- |
@@labels@@

## Method

Every row is checked against its primary source: the company's announcement, a partner's announcement, or a regulatory filing. The link is recorded in source_url. Where a primary announcement was unavailable or only partly accessible, the row's notes document the available source and any limits to verification. Discrepancies between reported figures are also recorded in notes.

This is a curated record of publicly announced deals and may not include every AI drug discovery deal. Disclosure varies between deals, especially for partnership terms. Milestone payments are generally conditional on future events. A company can appear in several rows if it announced several deals. The data is provided for research and information and is not investment advice.

## Usage

~~~python
import csv

with open("data/aibiodeals-2026.csv", encoding="utf-8", newline="") as f:
    deals = list(csv.DictReader(f))

for deal in deals:
    if deal["type"].startswith("Partnership"):
        print(deal["date"], deal["company"], deal["amount_usd"] or deal["amount_label"],
              deal["upfront"], deal["milestones"], deal["source_url"])
~~~

@@usage@@

## How to cite

@@citation@@

Machine-readable citation: [CITATION.cff](@@citation_path@@).

~~~bibtex
@misc{aibiodeals2026,
  author       = {{aibiodeals}},
  title        = {@@title@@},
  year         = {2026},
  howpublished = {\url{https://aibiodeals.com}},
  note         = {Data set, last updated @@updated@@}
}
~~~

## License

This dataset is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [the full license](@@license_path@@). When sharing or adapting the data, credit **aibiodeals.com**, link to **https://aibiodeals.com**, indicate any changes, and include a link to the license. The linked third-party announcements and filings remain subject to their own rights.
