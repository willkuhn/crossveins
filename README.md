# crossveins

Will Kuhn's personal site, built with Jekyll and served by GitHub Pages.

The site has a home page and four sections, in this order in the menu:

| Page | File | What's on it |
|:--|:--|:--|
| Home | `index.html` | Intro and tagline, three "doors" (photo + one live number each), recent finds, one line on DLiA |
| The yard | `yard.html` | A long story in seven chapters, adapted from the Wild Ones talk "The dirt on bugs" |
| Recording nature | `nature.html` | Everything iNaturalist: "What I've found", places I track, new Smokies records, curating, favorite projects |
| Rabbit holes | `rabbit-holes.html` | The puddling project, little iNat tools, OpenStreetMap in Guyana, and room for more |
| About | `about.html` | Bio, Discover Life in America, other hats, and a link to past work |

`past.md` (/past/) and the 2015 journal in `_posts/` have their own pages and count as part of About in the menu. The footer links to /past/.

## Where things live

| To change… | Edit |
|:--|:--|
| The tagline and site description | `_config.yml` |
| Top navigation | `_data/navigation.yml` (each page's `nav:` sets which item is highlighted) |
| Footer links (iNaturalist, GitHub, …) | `_data/links.yml` |
| The yard's photos, species lists, tips and resources | `_data/yard.yml` |
| The meadow timeline frames | `meadow:` in `_data/yard.yml`, photos in `images/yard/` |
| The bed map's layout | `bedmap:` in `_data/yard.yml` |
| The yard's plant lists, bed map counts, bloom calendar | `_data/plants.json` (generated, see below) |
| Old research, publications, the 2015 journal | `past.md`, `_posts/` |
| Colors, fonts, layout | `assets/css/style.css` |
| The yard page's timeline, bed map and calendar filter | `assets/js/yard.js` |

The yard page's widgets are includes in `_includes/yard/`, and the "Who's found the pond" section is `_includes/pond-visitors.html`.

### Adding a rabbit hole

Copy one of the `<section class="block">` sections in `rabbit-holes.html`, paste it above "More to come", and give it a new `id`. There's a note at the bottom of the file on what can go in the right-hand column.

## Live numbers

### iNaturalist and OpenStreetMap

`scripts/fetch_inat.py` rebuilds `_data/inat.json` (iNaturalist) and `_data/osm.json` (OpenStreetMap edit counts). Don't edit those by hand. The **Update iNaturalist data** GitHub Action runs the script every Monday and commits the result; to refresh sooner, open the Actions tab, pick that workflow, and click **Run workflow**.

To run it yourself: `python3 scripts/fetch_inat.py` for everything, or name parts to refresh just those (`pond`, `phenology`, `pyramid`, `associates`, `smokies`, `puddling`, `osm`). The settings are at the top of the script: which place projects appear (`PROJECTS`; the first one gets the big chart), the food-pyramid groups, the plants whose visitors are counted, and the observation fields used for new Smokies records and puddling.

### The plant spreadsheet

`_data/plants.json` comes from the plant spreadsheet. To update it:

1. In the spreadsheet, open the main tab and choose **File > Download > Comma-separated values**. Save it **outside this repository**: the raw sheet has notes, neighbors' names and sources that must not be published.
2. Run `python3 scripts/build_plants.py ~/Downloads/<file>.csv`.

The script only reads the columns it needs, drops anything not growing at our place, and drops bed codes it doesn't know (like a neighbor's yard). Plants named in `scripts/sensitive.txt`, or whose notes say rare, threatened or endangered, are counted in the totals but never listed or put on the map. That file is kept out of git so the names never reach the public repository; the script won't run without it. Bed names and map areas are in `BEDS` in the same file.

## Preview locally

```bash
bundle install
bundle exec jekyll serve
```

Then open http://localhost:4000/crossveins/.

## Domain

While crossveins.com is lapsed, the site is at https://willkuhn.github.io/crossveins/. To bring the domain back: add a `CNAME` file containing `www.crossveins.com`, uncomment `url:` in `_config.yml`, and point the domain's DNS at GitHub Pages.

## The old site

The 2018 version of this site is preserved in the git history, before the redesign merge.
