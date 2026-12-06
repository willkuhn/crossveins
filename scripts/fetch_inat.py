#!/usr/bin/env python3
"""Fetch iNaturalist stats for the home page and write them to _data/inat.json.

Runs weekly from .github/workflows/inat-data.yml. Uses only the standard
library. Requests are spaced a little over a second apart, per iNat's API
recommended practices; a full run takes about three minutes.

Run it locally with:  python3 scripts/fetch_inat.py
"""
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

USER = "willkuhn"

# The place projects shown on the home page. The first is the featured one,
# drawn as the big growth curve.
PROJECTS = [
    {"slug": "life-in-mount-pleasant", "name": "Mount Pleasant", "where": "My neighborhood in Knoxville, Tennessee"},
    {"slug": "biodiversity-of-karanambu", "name": "Karanambu", "where": "On the Rupununi River, Guyana"},
    {"slug": "life-at-collier-preserve", "name": "Collier Preserve", "where": "A 12-acre park in north Knoxville"},
    {"slug": "life-in-dominion-ridge", "name": "Dominion Ridge", "where": "My parents' neighborhood in Texas"},
]
SPARK_POINTS = 24      # points on each small growth curve
PHOTO_COUNT = 12       # photos in the recent-finds grid

API = "https://api.inaturalist.org/v1/"
HEADERS = {"User-Agent": "crossveins-site-stats (+https://github.com/willkuhn/crossveins)"}
OUT = Path(__file__).resolve().parent.parent / "_data" / "inat.json"

_last = 0.0


def get(path, **params):
    """GET an API path, at most about one request per second, with retries."""
    global _last
    url = API + path + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        wait = 1.1 - (time.monotonic() - _last)
        if wait > 0:
            time.sleep(wait)
        _last = time.monotonic()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except urllib.error.URLError:
            pass
        time.sleep(10 * 2 ** attempt)
    sys.exit(f"Giving up on {url}")


def total(path, **params):
    return get(path, per_page=0, **params)["total_results"]


def month_end(d):
    nxt = date(d.year + d.month // 12, d.month % 12 + 1, 1)
    return nxt - timedelta(days=1)


def add_months(d, n):
    m = d.year * 12 + d.month - 1 + n
    return date(m // 12, m % 12 + 1, 1)


def start_month(slug):
    """First month by which 1% of a project's observations had been made.

    Skips stray old records (Karanambu has a few dated 1980) so each curve
    starts where the observing really began."""
    hist = get("observations/histogram", project_id=slug, date_field="observed", interval="month")
    months = sorted((k, v) for k, v in hist["results"]["month"].items())
    grand = sum(v for _, v in months) or 1
    running = 0
    for k, v in months:
        running += v
        if running / grand >= 0.01:
            return date.fromisoformat(k)
    return date.today().replace(day=1)


def growth(slug, every_month):
    """Species observed by the end of each sampled month (iNat's leaf-taxon count)."""
    today = date.today()
    first = start_month(slug)
    span = (today.year - first.year) * 12 + today.month - first.month
    step = 1 if every_month else max(1, math.ceil(span / (SPARK_POINTS - 1)))
    points, m = [], first
    while True:
        cutoff = min(month_end(m), today)
        points.append([cutoff.isoformat(), total("observations/species_counts", project_id=slug, d2=cutoff.isoformat())])
        if cutoff == today:
            return points
        m = add_months(m, step)
        if m > today:
            m = today.replace(day=1)


def photos():
    """Recent research-grade, wild observations of mine, one per species."""
    results = get("observations", user_id=USER, photos="true", quality_grade="research", captive="false",
                  order_by="observed_on", order="desc", per_page=60)["results"]
    seen, out = set(), []
    for o in results:
        t = o.get("taxon") or {}
        if not o.get("photos") or t.get("id") in seen:
            continue
        seen.add(t.get("id"))
        p = o["photos"][0]
        out.append({
            "url": o["uri"],
            "observed": o["observed_on"],
            "name": t.get("preferred_common_name") or t.get("name"),
            "scientific": t.get("name"),
            "italic": (t.get("rank_level") or 99) <= 10,
            "photo": p["url"].replace("/square.", "/medium."),
            "attribution": p.get("attribution"),
        })
        if len(out) == PHOTO_COUNT:
            break
    return out


def main():
    user = get("users/" + USER)["results"][0]
    data = {
        "updated": date.today().isoformat(),
        "user": {
            "login": USER,
            "url": "https://www.inaturalist.org/people/" + USER,
            "observations": user["observations_count"],
            "species": user["species_count"],
            "identifications": total("identifications", user_id=USER, own_observation="false"),
        },
        "projects": [],
        "photos": photos(),
    }
    for i, p in enumerate(PROJECTS):
        slug = p["slug"]
        print("…", slug, file=sys.stderr)
        series = growth(slug, every_month=(i == 0))
        data["projects"].append({
            **p,
            "url": "https://www.inaturalist.org/projects/" + slug,
            "species": total("observations/species_counts", project_id=slug),
            "observations": total("observations", project_id=slug),
            "observers": total("observations/observers", project_id=slug),
            "series": series,
        })
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("Wrote", OUT, file=sys.stderr)


if __name__ == "__main__":
    main()
