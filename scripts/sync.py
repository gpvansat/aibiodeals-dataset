#!/usr/bin/env python3
"""Sync the aibiodeals CSV and regenerate dataset files and documentation."""
import csv, datetime, io, json, os, re, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GH = "https://github.com/gpvansat/aibiodeals-dataset"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
TITLE = "aibiodeals 2026: AI drug discovery funding and partnerships"

COLUMNS = {
 "company": ("string", "AI drug discovery company raising funding or signing the partnership."),
 "date": ("string", "Announcement date as YYYY-MM-DD, or YYYY-MM when only the month is recorded."),
 "type": ("string", "Funding round or partnership type. Values starting with Partnership are partnerships; all other values are funding rounds."),
 "amount_usd": ("integer", "Headline amount in US dollars: funding raised, or the total headline value of a partnership. Empty when no single numeric USD headline value is recorded."),
 "upfront": ("integer", "Disclosed upfront payment in US dollars, kept separate from milestones. Empty when no numeric USD upfront amount is recorded; upfront terms in other currencies may appear in notes or amount_label."),
 "milestones": ("string", "Milestone terms as recorded. A plain number is in US dollars; other entries preserve qualifiers, currencies, per-program terms, or combined figures. Check the text and notes before adding values."),
 "investors_or_partner": ("string", "Investors or partners, separated by semicolons. Parentheses may indicate a lead investor. Empty when no parties are recorded."),
 "source_url": ("string", "URL of the announcement, filing, or other source for the deal."),
 "amount_label": ("string", "Descriptive label used when no single numeric USD headline amount is recorded, preserving the source's wording or indicating undisclosed or unverified terms."),
 "notes": ("string", "Context on deal terms, original currencies, discrepancies between sources, and verification limitations."),
 "longevity": ("string", "true when the source describes targeting aging or age-related disease. false or empty means the deal is not flagged as longevity-related on aibiodeals.com."),
}
FIELDS = list(COLUMNS)

def fail(msg):
    sys.exit("sync: " + msg)

def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

def money(n):
    return "$" + format(n, ",")

def md(s):
    return str(s).replace("|", "\\|").replace("\n", " ")

def render(text, values):
    return re.sub(r"@@([a-z_]+)@@", lambda m: str(values[m.group(1)]), text)

def main():
    if len(sys.argv) > 2:
        fail("usage: scripts/sync.sh [source.csv]")
    source = Path(sys.argv[1] if len(sys.argv) == 2 else
                  os.environ.get("AIBIODEALS_SOURCE", "/workspace/biodeals/deals.csv")).resolve()
    if not source.is_file():
        fail("source CSV not found: " + str(source))
    raw = source.read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if reader.fieldnames != FIELDS:
        fail("unexpected CSV columns: " + repr(reader.fieldnames))
    rows = list(reader)
    if not rows:
        fail("source CSV contains no deals; existing files left unchanged")

    records = []
    for i, r in enumerate(rows, 2):
        if None in r or any(r[k] is None for k in FIELDS):
            fail("malformed CSV record " + str(i))
        for k in ("company", "date", "type", "source_url"):
            if not r[k].strip():
                fail("missing " + k + " in CSV record " + str(i))
        if not re.fullmatch(r"2026-\d{2}(-\d{2})?", r["date"]):
            fail("unexpected date in CSV record " + str(i))
        try:
            datetime.date.fromisoformat(r["date"] if len(r["date"]) == 10 else r["date"] + "-01")
        except ValueError:
            fail("invalid date in CSV record " + str(i))
        if not r["source_url"].startswith(("http://", "https://")):
            fail("invalid source URL in CSV record " + str(i))
        if r["longevity"] not in ("", "true", "false"):
            fail("unexpected longevity value in CSV record " + str(i))
        rec = dict(r)
        for k in ("amount_usd", "upfront"):
            if r[k] == "":
                rec[k] = None
            elif re.fullmatch(r"\d+", r[k]):
                rec[k] = int(r[k])
            else:
                fail("non-numeric " + k + " in CSV record " + str(i))
        rec["longevity"] = r["longevity"] == "true"
        records.append(rec)

    dest = ROOT / "data/aibiodeals-2026.csv"
    snap = ROOT / "data/snapshot.json"
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date().isoformat()
    updated = today
    if dest.exists() and dest.read_bytes() == raw and snap.exists():
        updated = json.loads(snap.read_text())["last_updated"]
    elif not dest.exists():
        try:
            def git(*args):
                return subprocess.run(["git", "-C", str(source.parent), *args],
                                      check=True, capture_output=True, text=True).stdout.strip()
            if not git("status", "--porcelain", "--", source.name):
                updated = git("log", "-1", "--format=%cs", "--", source.name) or today
        except (OSError, subprocess.CalledProcessError):
            pass

    partners = [r for r in rows if r["type"].startswith("Partnership")]
    funding = [r for r in rows if not r["type"].startswith("Partnership")]
    funded = [r for r in funding if r["amount_usd"]]
    ptotals = [r for r in partners if r["amount_usd"]]
    both = [r for r in partners if r["amount_usd"] and r["upfront"]]
    up = sum(int(r["upfront"]) for r in both)
    total = sum(int(r["amount_usd"]) for r in both)
    dates = sorted(r["date"] for r in rows)
    labels = Counter(r["amount_label"] for r in rows if r["amount_label"])
    n = len(rows)
    stats = [
        ("Deals", n),
        ("Funding rounds", len(funding)),
        ("Partnerships", len(partners)),
        ("Distinct company names", len({r["company"] for r in rows})),
        ("Announcement date range", dates[0] + " to " + dates[-1]),
        ("Funding rounds with a numeric USD amount", len(funded)),
        ("Sum of recorded USD funding", money(sum(int(r["amount_usd"]) for r in funded))),
        ("Partnerships with a numeric USD headline value", len(ptotals)),
        ("Sum of recorded USD partnership headline values", money(sum(int(r["amount_usd"]) for r in ptotals))),
        ("Deals with no numeric USD headline amount", sum(not r["amount_usd"] for r in rows)),
        ("Deals with an amount_label", sum(labels.values())),
        ("Deals flagged as longevity-related", sum(r["longevity"] == "true" for r in rows)),
    ]
    upfront = (f"Of the {len(partners)} partnerships, {len(both)} have both a numeric USD upfront payment "
               f"and a numeric USD headline value. Across these {len(both)} partnerships, upfront payments "
               f"total {money(up)} out of {money(total)} in headline value")
    upfront += f" ({100 * up / total:.1f}%)." if total else "."
    d = datetime.date.fromisoformat(updated)
    display_date = f"{d.day} {d.strftime('%B %Y')}"
    citation = f"aibiodeals (2026). {TITLE} [Data set]. Last updated {updated}. https://aibiodeals.com"
    template = (ROOT / "templates/README.md").read_text(encoding="utf-8")
    values = dict(
        title=TITLE, date=display_date, updated=updated, citation=citation, upfront=upfront,
        stats="\n".join(f"| {a} | {md(b)} |" for a, b in stats),
        dictionary="\n".join(f"| {k} | {md(v[1])} |" for k, v in COLUMNS.items()),
        labels="\n".join(f"| {md(k)} | {v} |" for k, v in
                         sorted(labels.items(), key=lambda kv: (-kv[1], kv[0]))) or "| None | 0 |",
    )
    readme = render(template, dict(values, base="",
        usage=("## Updating this snapshot\n\n"
               "Run @@UNUSED@@scripts/sync.sh@@UNUSED@@ to copy the latest CSV and regenerate the JSON, "
               "documentation, citation, and upload bundles. Pass the source CSV path as its first argument, "
               "or set the @@UNUSED@@AIBIODEALS_SOURCE@@UNUSED@@ environment variable. "
               "It requires only Python 3 and its standard library. It changes local files only; "
               "review the diff, then commit and push separately.").replace("@@UNUSED@@", chr(96)),
        license_path="LICENSE", citation_path="CITATION.cff"))

    size = "n<1K"
    for limit, name in [(1000, "1K<n<10K"), (10000, "10K<n<100K"),
                        (100000, "100K<n<1M"), (1000000, "1M<n<10M"),
                        (10000000, "10M<n<100M"), (100000000, "100M<n<1B")]:
        if n >= limit:
            size = name
    q = lambda s: json.dumps(s, ensure_ascii=False)
    features = "\n".join(
        f"  - name: {k}\n    dtype: {'int64' if v[0] == 'integer' else 'string'}"
        for k, v in COLUMNS.items())
    front = f"""---
license: cc-by-4.0
language:
- en
pretty_name: {q(TITLE)}
size_categories:
- {q(size)}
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
{features}
configs:
- config_name: default
  default: true
  data_files:
  - split: train
    path: data/aibiodeals-2026.csv
---

"""
    hf = front + render(template, dict(values, base=GH + "/blob/main/",
        usage="## Hugging Face upload\n\nUpload this README.md to the root of the Hugging Face dataset repository together with data/aibiodeals-2026.csv and LICENSE.",
        license_path=LICENSE_URL, citation_path=GH + "/blob/main/CITATION.cff"))

    kid = "YOUR_KAGGLE_OWNER_SLUG/aibiodeals-2026-ai-drug-discovery"
    kp = ROOT / "kaggle/dataset-metadata.json"
    if kp.exists():
        kid = json.loads(kp.read_text()).get("id", kid)
    summary = ("aibiodeals is a free tracker of 2026 AI drug discovery funding rounds and pharma partnerships, "
               "with every deal linked to its source and upfront payments kept separate from milestones. "
               "The live tracker is updated daily at https://aibiodeals.com.")
    short = (f"{summary} This snapshot contains {n} deals: {len(funding)} funding rounds and {len(partners)} "
             f"partnerships. Last updated {display_date}. Licensed under CC BY 4.0; "
             "credit aibiodeals.com (https://aibiodeals.com).")
    kaggle = {
        "title": "aibiodeals 2026 AI Drug Discovery Deals",
        "subtitle": "Sourced 2026 AI drug discovery funding rounds and pharma partnerships",
        "description": short + "\n\nEvery row is checked against its primary source, and each row links to that source. "
        "Empty amount fields mean no numeric value is recorded, not zero. See amount_label and notes for "
        "undisclosed, approximate, or non-USD amounts.\n\nHow to cite: " + citation + "\n",
        "id": kid,
        "licenses": [{"name": "CC-BY-4.0"}],
        "keywords": ["healthcare", "finance", "artificial intelligence", "business"],
        "expectedUpdateFrequency": "not specified",
        "userSpecifiedSources": "aibiodeals ([aibiodeals.com](https://aibiodeals.com)), compiled from company announcements, partner announcements, and regulatory filings.",
        "resources": [{
            "path": "aibiodeals-2026.csv",
            "description": "One row per 2026 AI drug discovery funding round or pharma partnership.",
            "schema": {"fields": [{"name": k, "description": v[1], "type": v[0]}
                                  for k, v in COLUMNS.items()]}
        }]
    }
    cff = f"""cff-version: 1.2.0
message: "If you use this dataset, please cite it as below."
type: dataset
title: {q(TITLE)}
authors:
  - name: aibiodeals
    website: "https://aibiodeals.com"
abstract: {q(summary)}
license: CC-BY-4.0
url: "https://aibiodeals.com"
repository-code: "{GH}"
date-released: {q(updated)}
keywords:
  - aibiodeals
  - AI drug discovery
  - biotechnology
  - pharmaceutical partnerships
  - venture funding
"""
    outputs = {
        "data/aibiodeals-2026.csv": raw,
        "data/aibiodeals-2026.json": dump(records),
        "data/snapshot.json": dump({"last_updated": updated}),
        "README.md": readme,
        "CITATION.cff": cff,
        "hf/README.md": hf,
        "hf/data/aibiodeals-2026.csv": raw,
        "hf/LICENSE": (ROOT / "LICENSE").read_bytes(),
        "kaggle/dataset-metadata.json": dump(kaggle),
        "kaggle/README.md": "# Kaggle description\n\n" + short +
            "\n\n## Upload\n\nReplace YOUR_KAGGLE_OWNER_SLUG in dataset-metadata.json with the Kaggle account or organization slug. "
            "For a CLI upload, copy aibiodeals-2026.csv and dataset-metadata.json into a separate folder and upload that folder.\n",
        "kaggle/aibiodeals-2026.csv": raw,
    }
    if any((ROOT / name).resolve() == source for name in outputs):
        fail("source is one of the output files; choose the original source CSV")
    for name, content in outputs.items():
        target = ROOT / name
        data = content.encode("utf-8") if isinstance(content, str) else content
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.read_bytes() == data:
            continue
        fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".sync-")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(data)
            os.chmod(tmp, 0o644)
            os.replace(tmp, target)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    print(f"Synced {n} deals; last updated {updated}. Review changes before committing.")

if __name__ == "__main__":
    main()
