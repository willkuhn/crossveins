# crossveins

Will Kuhn's personal site, built with Jekyll and served by GitHub Pages.

## Where things live

| To change… | Edit |
|:--|:--|
| The home page intro and "The day job" | `index.html` |
| A project (card on the home page + its own page) | `_projects/<name>.md` |
| The groups the project cards are sorted into | `_data/sections.yml` |
| What I'm up to now | `now.md` |
| Old research, publications, the 2015 journal | `past.md`, `_posts/` |
| Footer links (iNaturalist, GitHub, …) | `_data/links.yml` |
| Top navigation | `_data/navigation.yml` |
| Colors, fonts, layout | `assets/css/style.css` |
| The iNaturalist numbers, growth curve and photos | see below |

### Adding a project

Make a new file in `_projects/`:

```markdown
---
title: Moth sheet nights
section: yard          # yard, inat or maps (see _data/sections.yml)
order: 4               # position within its section
summary: One line for the card on the home page.
image: /images/yard/moth-sheet.jpg   # optional
links:                               # optional
  - title: My moth observations
    url: https://www.inaturalist.org/...
---

A few paragraphs about it. Photos go in `images/`.
```

## The iNaturalist section

The "What I've found" section on the home page is drawn from `_data/inat.json`. Don't edit that file by hand: `scripts/fetch_inat.py` rebuilds it from the iNaturalist API, and the **Update iNaturalist data** GitHub Action runs that script every Monday and commits the result. To refresh it sooner, open the Actions tab, pick that workflow, and click **Run workflow**.

To change which place projects appear (the first one gets the big chart), edit `PROJECTS` at the top of `scripts/fetch_inat.py`. The markup is in `_includes/inat-band.html` and the charts are drawn by `assets/js/inat-charts.js`.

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
