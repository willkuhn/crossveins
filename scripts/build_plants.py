#!/usr/bin/env python3
"""Build _data/plants.json (the "What's growing" chapter of The yard) from a CSV
export of the plant spreadsheet.

    1. In the spreadsheet, open the main tab and choose File > Download >
       Comma-separated values (.csv). Save it OUTSIDE this repository: the raw
       sheet has notes, neighbors' names and sources that must not be published.
    2. python3 scripts/build_plants.py ~/Downloads/flora.csv

Only these columns are read: family, scientific name, common name, native
status, added by me, the "@..." column for our place, the "@MDW" meadow column,
location (bed codes), bloom color, bloom season, and the planting year found in
the notes. Nothing else from the sheet reaches the site.

Rows for plants that aren't at our place are dropped, and so is anything listed
in scripts/sensitive.txt (kept out of git): those count toward the totals but
are never listed or mapped.
"""
import csv
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "_data" / "plants.json"

# Rare or poached plants: counted, never listed or placed on the map. Their names
# stay out of this public repository: list them in scripts/sensitive.txt, one
# scientific name per line (# starts a comment). Git ignores that file, and the
# script won't run without it.
SENSITIVE_FILE = Path(__file__).resolve().parent / "sensitive.txt"
SENSITIVE_WORDS = re.compile(r"endangered|threatened|\brare\b", re.I)

# Bed codes from the sheet, with the names and map areas used on the site.
# Codes not listed here (a neighbor's yard, the whole neighborhood) are dropped.
BEDS = {
    "MDW": ("Native meadow", "back"),
    "CUT": ("Cut-flower bed", "back"),
    "PRUN": ("Under the white cherry", "back"),
    "POND": ("The pond", "back"),
    "PRG": ("Pond rain garden", "back"),
    "BY": ("Rest of the back yard", "back"),
    "BW": ("Woods behind the yard", "woods"),
    "RG": ("Rain garden", "front"),
    "DWB": ("Dogwood bed", "front"),
    "SWB": ("Sidewalk bed", "front"),
    "FDB": ("Front-door bed", "front"),
    "WCB": ("Weeping cherry bed", "front"),
    "MBB": ("Mailbox bed", "front"),
    "WLS": ("Side yard", "front"),
    "FY": ("Rest of the front yard", "front"),
}

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

# Bloom colors as the sheet names them, and the swatch each gets on the calendar.
COLORS = {
    "white": "#ece8d8", "yellow": "#f2c230", "light yellow": "#f3e08a", "orange": "#ee8a2c",
    "red": "#d3392f", "maroon": "#7d2a33", "pink": "#ec8fb4", "magenta": "#c8397d",
    "purple": "#8a5bb4", "light purple": "#b9a0d8", "blue": "#4e7fd0", "light blue": "#93b9e6",
    "indigo": "#4b4fa6", "green": "#8fb365", "brown": "#8a6542",
}


def status_of(s):
    s = (s or "").strip().lower()
    if s.startswith("native/") or "introduced" in s and "native" in s:
        return "mixed"          # some varieties native, some not
    if s.startswith("native, us"):
        return "regional"       # native to North America, not to Tennessee
    if s.startswith("native"):
        return "native"         # native to Tennessee
    if s.startswith("introduced"):
        return "introduced"
    return "unknown"


def year_added(notes):
    """Earliest planting year mentioned in the notes: 2023, '2022ish', or 5/15/23."""
    years = [int(y) for y in re.findall(r"(?<!\d)(20[12]\d)(?!\d)", notes)]
    years += [2000 + int(y) for y in re.findall(r"\b\d{1,2}/\d{1,2}/(\d{2})\b", notes)]
    years = [y for y in years if 2016 <= y <= date.today().year]
    return min(years) if years else None


def truthy(v):
    return (v or "").strip().upper() == "TRUE"


def load_sensitive():
    if not SENSITIVE_FILE.exists():
        sys.exit(f"Missing {SENSITIVE_FILE}: list the rare plants to withhold there, one scientific name per line.")
    names = set()
    for line in SENSITIVE_FILE.read_text(encoding="utf-8").splitlines():
        name = line.split("#", 1)[0].strip()
        if name:
            names.add(name)
    return names


def main(path):
    SENSITIVE = load_sensitive()
    rows = list(csv.reader(open(path, newline="", encoding="utf-8")))
    head_i = next(i for i, r in enumerate(rows) if "scientific name" in [c.strip().lower() for c in r])
    head = [c.strip() for c in rows[head_i]]
    col = {name.lower(): i for i, name in enumerate(head)}
    ats = [i for i, name in enumerate(head) if name.startswith("@")]
    here_i = next(i for i in ats if head[i].upper() != "@MDW")   # the column for our place
    meadow_i = next(i for i in ats if head[i].upper() == "@MDW")

    def get(r, name):
        i = col.get(name)
        return r[i].strip() if i is not None and i < len(r) else ""

    plants, withheld = [], Counter()
    for r in rows[head_i + 1:]:
        sci = get(r, "scientific name")
        if not sci or not truthy(r[here_i] if here_i < len(r) else ""):
            continue
        status = status_of(get(r, "usda native status"))
        notes = get(r, "notes")
        if sci in SENSITIVE or SENSITIVE_WORDS.search(notes):
            withheld[status] += 1
            continue
        beds = [b.strip().upper() for b in get(r, "location").split(",")]
        beds = [b for b in beds if b in BEDS]
        if truthy(r[meadow_i] if meadow_i < len(r) else "") and "MDW" not in beds:
            beds.insert(0, "MDW")
        months = [MONTHS.index(m.strip().upper()) + 1 for m in get(r, "bloom season").split(",")
                  if m.strip().upper() in MONTHS]
        color = get(r, "bloom color").split(",")[0].strip().lower()
        added = truthy(get(r, "added by me"))
        common = get(r, "common name").split(",")[0].split(";")[0].strip()
        plants.append({
            "sci": re.sub(r"\s+", " ", sci).replace(" ?", " ").strip(),
            "common": common[:1].upper() + common[1:] if common else "",
            "family": get(r, "family"),
            "status": status,
            "added": added,
            "year": year_added(notes) if added else None,
            "beds": beds,
            "color": color if color in COLORS else "",
            "months": months,
            # sorts the bloom calendar: first month in bloom, then longest-blooming first
            "bloom_key": f"{months[0]:02d}-{12 - len(months):02d}-{common.lower()}" if months else "",
        })

    plants.sort(key=lambda p: (p["common"] or p["sci"]).lower())
    by_status = Counter(p["status"] for p in plants) + withheld
    this_year = date.today().year

    # Native plants by year: what was here before we started (or arrived on its
    # own), plus what we've planted, counted by the year it went in.
    natives = [p for p in plants if p["status"] == "native"]
    on_own = sum(1 for p in natives if not p["added"]) + withheld["native"]
    planted_unknown = sum(1 for p in natives if p["added"] and not p["year"])
    years = []
    running = 0
    for y in range(2016, this_year + 1):
        running += sum(1 for p in natives if p["year"] == y)
        years.append({"year": y, "planted": running, "new": sum(1 for p in natives if p["year"] == y)})

    beds = []
    for key, (name, area) in BEDS.items():
        here = [p for p in plants if key in p["beds"]]
        if here:
            beds.append({"key": key, "name": name, "area": area, "count": len(here),
                         "native": sum(1 for p in here if p["status"] == "native")})

    data = {
        "updated": date.today().isoformat(),
        "total": len(plants) + sum(withheld.values()),
        "status": {k: by_status.get(k, 0) for k in ["native", "regional", "mixed", "introduced", "unknown"]},
        "meadow_native": sum(1 for p in plants if "MDW" in p["beds"] and p["status"] == "native"),
        "withheld": sum(withheld.values()),
        "over_time": {"on_own": on_own, "planted_year_unknown": planted_unknown, "years": years},
        "bloom_native": [sum(1 for p in plants if p["status"] == "native" and m in p["months"]) for m in range(1, 13)],
        "colors": COLORS,
        "beds": beds,
        "plants": plants,
    }
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"Wrote {OUT}: {len(plants)} plants listed, {sum(withheld.values())} withheld", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
