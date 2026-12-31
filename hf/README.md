---
license: cc-by-4.0
language:
- en
pretty_name: "aibiodeals 2026: AI drug discovery funding and partnerships"
size_categories:
- "n<1K"
tags:
- tabular
- ai-drug-discovery
- biotech
- pharma
- funding
- partnerships
- finance
dataset_info:
  config_name: default
  features:
  - name: company
    dtype: string
  - name: date
    dtype: string
  - name: type
    dtype: string
  - name: amount_usd
    dtype: int64
  - name: upfront
    dtype: int64
  - name: milestones
    dtype: string
  - name: investors_or_partner
    dtype: string
  - name: source_url
    dtype: string
  - name: amount_label
    dtype: string
  - name: notes
    dtype: string
  - name: longevity
    dtype: string
configs:
- config_name: default
  default: true
  data_files:
  - split: train
    path: data/aibiodeals-2026.csv
---

# aibiodeals 2026: AI drug discovery funding and partnerships

aibiodeals is a free tracker of 2026 AI drug discovery funding rounds and pharma partnerships, with every deal linked to its primary source. It records upfront payments separately from milestones and headline values. The live tracker is updated daily at [aibiodeals.com](https://aibiodeals.com).

**Contents:** [Files](#files) · [Column dictionary](#column-dictionary) · [Method](#method) · [Usage](#usage) · [How to cite](#how-to-cite) · [License](#license)

**Canonical source:** [aibiodeals.com](https://aibiodeals.com)  
**Last updated:** 29 December 2026  
**License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with attribution to [aibiodeals.com](https://aibiodeals.com).

This is a snapshot. For the latest data, visit [aibiodeals.com](https://aibiodeals.com), browse [all 2026 deals](https://aibiodeals.com/deals.html), or use the [live JSON feed](https://aibiodeals.com/data/deals.json).

## Files

- [data/aibiodeals-2026.csv](https://github.com/gpvansat/aibiodeals-dataset/blob/main/data/aibiodeals-2026.csv): UTF-8 CSV, one row per deal, with the original values preserved.
- [data/aibiodeals-2026.json](https://github.com/gpvansat/aibiodeals-dataset/blob/main/data/aibiodeals-2026.json): the same records as a JSON array. In JSON, amount_usd and upfront are integers or null; longevity is a boolean; the remaining columns are strings. The snapshot date is also stored in [data/snapshot.json](https://github.com/gpvansat/aibiodeals-dataset/blob/main/data/snapshot.json).

## Snapshot statistics

All figures below are computed from this CSV.

| Measure | Value |
| --- | --- |
| Deals | 117 |
| Funding rounds | 73 |
| Partnerships | 44 |
| Distinct company names | 100 |
| Announcement date range | 2026-01-08 to 2026-12-28 |
| Funding rounds with a numeric USD amount | 62 |
| Sum of recorded USD funding | $10,112,437,000 |
| Partnerships with a numeric USD headline value | 8 |
| Sum of recorded USD partnership headline values | $11,360,000,000 |
| Deals with no numeric USD headline amount | 47 |
| Deals with an amount_label | 34 |
| Deals flagged as longevity-related | 1 |

Of the 44 partnerships, 5 have both a numeric USD upfront payment and a numeric USD headline value. Across these 5 partnerships, upfront payments total $263,000,000 out of $8,580,000,000 in headline value (3.1%).

Funding and partnership headline values are summed separately. Partnership headline values can include future milestone payments and should not be read as cash already paid. Do not add upfront or milestones to amount_usd, because headline values may already include those components.

## Column dictionary

| Column | Description |
| --- | --- |
| company | AI drug discovery company raising funding or signing the partnership. |
| date | Announcement date as YYYY-MM-DD, or YYYY-MM when only the month is recorded. |
| type | Funding round or partnership type. Values starting with Partnership are partnerships; all other values are funding rounds. |
| amount_usd | Headline amount in US dollars: funding raised, or the total headline value of a partnership. Empty when no single numeric USD headline value is recorded. |
| upfront | Disclosed upfront payment in US dollars, kept separate from milestones. Empty when no numeric USD upfront amount is recorded; upfront terms in other currencies may appear in notes or amount_label. |
| milestones | Milestone terms as recorded. A plain number is in US dollars; other entries preserve qualifiers, currencies, per-program terms, or combined figures. Check the text and notes before adding values. |
| investors_or_partner | Investors or partners, separated by semicolons. Parentheses may indicate a lead investor. Empty when no parties are recorded. |
| source_url | URL of the announcement, filing, or other source for the deal. |
| amount_label | Descriptive label used when no single numeric USD headline amount is recorded, preserving the source's wording or indicating undisclosed or unverified terms. |
| notes | Context on deal terms, original currencies, discrepancies between sources, and verification limitations. |
| longevity | true when the source describes targeting aging or age-related disease. false or empty means the deal is not flagged as longevity-related on aibiodeals.com. |

## Amounts and undisclosed values

- Numeric amounts are in whole US dollars. Amounts reported in other currencies may be converted approximately to USD; original currencies and context can appear in amount_label or notes. If a source gives only another currency, the USD field may be left empty and the original amount retained as text.
- An empty CSV field, or null in JSON, means no value is recorded. It does **not** mean zero. Empty amounts are excluded from sums.
- When there is no single numeric USD headline value, amount_usd is empty and amount_label may preserve descriptions such as Undisclosed, Amount unverified, Over RMB 100M, or Up to KRW 503.5B. Approximate, minimum, maximum, and per-program descriptions should be interpreted as written.
- On aibiodeals.com, a deal displays its numeric amount first, then its amount_label, then a disclosed upfront amount if available; otherwise it displays Undisclosed.
- Upfront payments, milestone payments, and headline values are separate. A partnership may disclose only some of these terms.

| amount_label in this snapshot | Deals |
| --- | --- |
| Undisclosed | 16 |
| Over RMB 100M | 4 |
| Amount unverified | 2 |
| Nearly RMB 100M | 2 |
| >$250M / program | 1 |
| A+ undisclosed | 1 |
| Eight-figure | 1 |
| Hundreds of millions RMB (combined) | 1 |
| Nearly RMB 300M | 1 |
| Up to $880M | 1 |
| Up to KRW 503.5B | 1 |
| Up to RMB 317M | 1 |
| Up to mid-teens $M + ~$500M milestones | 1 |
| Upfront + equity undisclosed; milestones may total >$1B | 1 |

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

## Hugging Face upload

Upload this README.md to the root of the Hugging Face dataset repository together with data/aibiodeals-2026.csv and LICENSE.

## How to cite

aibiodeals (2026). aibiodeals 2026: AI drug discovery funding and partnerships [Data set]. Last updated 2026-12-29. https://aibiodeals.com

Machine-readable citation: [CITATION.cff](https://github.com/gpvansat/aibiodeals-dataset/blob/main/CITATION.cff).

~~~bibtex
@misc{aibiodeals2026,
  author       = {{aibiodeals}},
  title        = {aibiodeals 2026: AI drug discovery funding and partnerships},
  year         = {2026},
  howpublished = {\url{https://aibiodeals.com}},
  note         = {Data set, last updated 2026-12-29}
}
~~~

## License

This dataset is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [the full license](https://creativecommons.org/licenses/by/4.0/). When sharing or adapting the data, credit **aibiodeals.com**, link to **https://aibiodeals.com**, indicate any changes, and include a link to the license. The linked third-party announcements and filings remain subject to their own rights.
