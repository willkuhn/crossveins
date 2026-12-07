#!/usr/bin/env python3
"""Fetch the site's live numbers and write them to _data/inat.json and _data/osm.json.

Runs weekly from .github/workflows/inat-data.yml. Uses only the standard
library. Requests are spaced a little over a second apart, per iNat's API
recommended practices; a full run takes about five minutes.

Run it locally with:  python3 scripts/fetch_inat.py
Refresh just some parts with, e.g.:  python3 scripts/fetch_inat.py pyramid,osm
(parts: pond, phenology, pyramid, associates, smokies, puddling, osm)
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
# Rows of the "what's out when" chart for the featured project: a label and the
# extra API filters for that row. Plants in flower use iNat's flowering annotation.
PHENOLOGY = [
    ("Plants in flower", {"term_id": 12, "term_value_id": 13}),
    ("Butterflies & moths", {"taxon_id": 47157}),
    ("Beetles", {"taxon_id": 47208}),
    ("Bees, wasps & ants", {"taxon_id": 47201}),
    ("Flies", {"taxon_id": 47822}),
    ("True bugs", {"taxon_id": 47744}),
    ("Spiders & kin", {"taxon_id": 47119}),
    ("Fungi", {"taxon_id": 47170}),
    ("Birds", {"taxon_id": 3}),
]

# The backyard pond: my Mount Pleasant observations that mention "pond"
# (same search as the iNat link: notes, tags and names).
POND = {"project_id": "life-in-mount-pleasant", "user_id": USER, "q": "pond", "verifiable": "any"}

# The food pyramid on The yard page: species found in Mount Pleasant, by group.
# Each group sits on the level where most of its species feed.
PYRAMID = [
    ("producers", "native plants", {"taxon_id": 47126, "native": "true"}),
    ("producers", "non-native plants", {"taxon_id": 47126, "introduced": "true"}),
    ("producers", "mosses & liverworts", {"taxon_id": "311249,64615"}),
    ("herbivores", "moths & butterflies", {"taxon_id": 47157}),
    ("herbivores", "beetles", {"taxon_id": 47208}),
    ("herbivores", "true bugs", {"taxon_id": 47744}),
    ("herbivores", "bees", {"taxon_id": 630955}),
    ("herbivores", "grasshoppers & kin", {"taxon_id": 47651}),
    ("consumers", "flies", {"taxon_id": 47822}),
    ("consumers", "wasps", {"taxon_id": 124417, "without_taxon_id": "630955,47336"}),
    ("consumers", "spiders & kin", {"taxon_id": 47119}),
    ("consumers", "birds", {"taxon_id": 3}),
    ("consumers", "ants", {"taxon_id": 47336}),
    ("consumers", "dragonflies & damselflies", {"taxon_id": 47792}),
    ("consumers", "mammals", {"taxon_id": 40151}),
    ("consumers", "reptiles & amphibians", {"taxon_id": "26036,20978"}),
    ("decomposers", "fungi & lichens", {"taxon_id": 47170}),
    ("decomposers", "millipedes & kin", {"taxon_id": 144128}),
    ("decomposers", "snails & slugs", {"taxon_id": 47114}),
]

# Plants on The yard page, with the number of species recorded using them in
# Mount Pleasant (iNat's "Associated species with names lookup" field).
NEIGHBORHOOD_PLACE = 125323
ASSOC_FIELD = "Associated species with names lookup"
ASSOCIATES = {"milkweed": 47911, "mountainmint": 126768, "goldenrod": 48678}

# Great Smoky Mountains National Park, and the observation fields I tag there.
SMOKIES_PLACE = 72645
NEW_RECORD_FIELD = ("New Smokies ATBI record?", 14382)
PUDDLING_FIELD = "Puddling behavior?"

OSM_USER = "willkuhn"
OSM_API = "https://api.openstreetmap.org/api/0.6/"
OSM_OUT = Path(__file__).resolve().parent.parent / "_data" / "osm.json"

SPARK_POINTS = 24      # points on each small growth curve
PHOTO_COUNT = 12       # photos in the recent-finds grid

API = "https://api.inaturalist.org/v1/"
HEADERS = {"User-Agent": "crossveins-site-stats (+https://github.com/willkuhn/crossveins)"}
OUT = Path(__file__).resolve().parent.parent / "_data" / "inat.json"

_last = 0.0


def get(path, base=API, **params):
    """GET an API path, at most about one request per second, with retries."""
    global _last
    url = base + path + "?" + urllib.parse.urlencode(params)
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


def phenology(slug):
    """Observations per week of the year, for each PHENOLOGY row."""
    rows = []
    for label, extra in PHENOLOGY:
        hist = get("observations/histogram", project_id=slug, date_field="observed",
                   interval="week_of_year", **extra)["results"]["week_of_year"]
        weeks = [hist.get(str(w), 0) for w in range(1, 53)]
        weeks[-1] += hist.get("53", 0)
        # Rough monthly totals for the chart's table view (each week goes to the month its middle falls in).
        months = [0] * 12
        for i, n in enumerate(weeks):
            months[(date(2025, 1, 1) + timedelta(days=7 * i + 3)).month - 1] += n
        rows.append({"label": label, "weeks": weeks, "months": months, "total": sum(weeks)})
    return rows


def pond():
    """Everything seen at the pond, one entry per kind of organism, in order of first sighting."""
    obs, page = [], 1
    while True:
        r = get("observations", **POND, per_page=200, page=page, order_by="observed_on", order="asc")
        obs += r["results"]
        if len(obs) >= r["total_results"] or not r["results"]:
            break
        page += 1
    taxa = {}
    for o in obs:
        t = o.get("taxon")
        if not t or not o.get("observed_on"):
            continue
        key = (t["id"], bool(o["captive"]))
        if key in taxa:
            continue
        photo = (o.get("photos") or [{}])[0].get("url")
        taxa[key] = {
            "id": t["id"],
            "ancestors": t.get("ancestor_ids") or [],
            "planted": bool(o["captive"]),
            "first": o["observed_on"],
            "url": o["uri"],
            "name": t.get("preferred_common_name") or t.get("name"),
            "scientific": t.get("name"),
            "italic": (t.get("rank_level") or 99) <= 20,
            "group": t.get("iconic_taxon_name") or "Other",
            "photo": photo.replace("/square.", "/small.") if photo else None,
        }

    def leaves(items):
        # Drop a genus or family when something more specific inside it was also seen.
        ids = {x["id"] for x in items}
        inner = {a for x in items for a in x["ancestors"] if a != x["id"]}
        return [x for x in items if x["id"] not in (inner & ids)]

    wild = sorted(leaves([x for x in taxa.values() if not x["planted"]]), key=lambda x: x["first"])
    planted = sorted(leaves([x for x in taxa.values() if x["planted"]]), key=lambda x: x["first"])
    for x in wild + planted:
        del x["ancestors"], x["id"]
    return {
        "search": "https://www.inaturalist.org/observations?" + urllib.parse.urlencode(POND),
        "observations": len(obs),
        "wild": wild,
        "planted": planted,
    }


def web(params):
    return "https://www.inaturalist.org/observations?" + urllib.parse.urlencode(params, safe=":")


def pyramid(slug):
    """Species found in a project, for each PYRAMID group."""
    return [{"level": level, "label": label,
             "species": total("observations/species_counts", project_id=slug, verifiable="any", **extra)}
            for level, label, extra in PYRAMID]


def associates():
    """Species recorded using each ASSOCIATES plant in the neighborhood."""
    out = {}
    for key, taxon in ASSOCIATES.items():
        q = {"place_id": NEIGHBORHOOD_PLACE, "verifiable": "any", "field:" + ASSOC_FIELD: taxon}
        out[key] = {"species": total("observations/species_counts", **q), "url": web(q)}
    return out


def smokies():
    """Observations flagged as possible new records for the Smokies: all of them, and the ones I flagged."""
    name, field_id = NEW_RECORD_FIELD
    q = {"field:" + name: "", "place_id": SMOKIES_PLACE, "verifiable": "any"}
    flagged = mine = 0
    above = 0
    while True:
        page = get("observations", **q, per_page=200, order_by="id", order="asc", id_above=above)["results"]
        for o in page:
            for v in o.get("ofvs") or []:
                if v.get("field_id") == field_id:
                    flagged += 1
                    mine += (v.get("user") or {}).get("login") == USER
        if len(page) < 200:
            break
        above = page[-1]["id"]
    return {"flagged": flagged, "mine": mine, "url": web(q),
            "dashboard": "https://willkuhn.github.io/random-iNat-tools/tools/smokies-atbi-new-records/"}


def puddling():
    """Smokies observations tagged as showing puddling."""
    q = {"field:" + PUDDLING_FIELD: "yes", "place_id": SMOKIES_PLACE, "verifiable": "any"}
    return {"smokies": total("observations", **q), "url": web(q)}


def osm():
    """My OpenStreetMap changesets and the edits in them."""
    first = get("changesets.json", base=OSM_API, display_name=OSM_USER, limit=1)["changesets"][0]
    user = get(f"user/{first['uid']}.json", base=OSM_API)["user"]
    edits, before = 0, None
    while True:
        params = {"user": first["uid"], "limit": 100}
        if before:
            params["time"] = "2004-01-01," + before
        page = get("changesets.json", base=OSM_API, **params)["changesets"]
        edits += sum(c.get("changes_count", 0) for c in page)
        if len(page) < 100:
            break
        before = page[-1]["created_at"]
    return {
        "updated": date.today().isoformat(),
        "user": OSM_USER,
        "url": "https://www.openstreetmap.org/user/" + OSM_USER,
        "since": user["account_created"][:10],
        "changesets": user["changesets"]["count"],
        "edits": edits,
    }


def write_osm():
    OSM_OUT.write_text(json.dumps(osm(), indent=1) + "\n")


def main():
    only = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None
    if only:
        # e.g.  python3 scripts/fetch_inat.py pond,phenology  refreshes just those parts.
        data = json.loads(OUT.read_text())
        parts = {
            "pond": pond,
            "phenology": lambda: phenology(PROJECTS[0]["slug"]),
            "pyramid": lambda: pyramid(PROJECTS[0]["slug"]),
            "associates": associates,
            "smokies": smokies,
            "puddling": puddling,
        }
        for part in only - {"osm"}:
            data[part] = parts[part]()
        OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        if "osm" in only:
            write_osm()
        return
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
        "phenology": phenology(PROJECTS[0]["slug"]),
        "pond": pond(),
        "pyramid": pyramid(PROJECTS[0]["slug"]),
        "associates": associates(),
        "smokies": smokies(),
        "puddling": puddling(),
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
    write_osm()
    print("Wrote", OUT, "and", OSM_OUT, file=sys.stderr)


if __name__ == "__main__":
    main()
