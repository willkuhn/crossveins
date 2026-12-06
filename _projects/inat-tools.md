---
title: Little tools for iNat data
section: inat
order: 3
summary: Small browser tools for summarizing and visualizing iNaturalist data, vibe-coded with Claude.
links:
  - title: Puddling annotator
    url: https://github.com/willkuhn/inat-puddling-annotator
    note: how to join
  - title: All the code
    url: https://github.com/willkuhn/random-iNat-tools
---

I've been building small, single-purpose tools for working with iNaturalist data, mostly by vibe-coding them with Claude (an AI assistant): I describe what I want, Claude writes the code, and I test it, poke at it, and steer. Each tool is a single web page that runs in your browser and talks directly to the public iNaturalist API. There's nothing to install.

So far:

- **[Smokies ATBI new records](https://willkuhn.github.io/random-iNat-tools/tools/smokies-atbi-new-records/)**–a dashboard of iNat observations flagged as new records for Great Smoky Mountains National Park.
- **[Puddling behavior](https://willkuhn.github.io/random-iNat-tools/tools/puddling-behavior/)**–a live overview of observations tagged for puddling (insects taking up salts and minerals from mud, dung, sweat, and the like): what's puddling, where, and when.
- **[Who Eats Whom food web](https://willkuhn.github.io/random-iNat-tools/tools/who-eats-whom-food-web/)**–food webs and flow diagrams built from observations tagged for the Who Eats Whom project.

There's also a bigger one: the **[puddling annotator](https://willkuhn.github.io/inat-puddling-annotator/)**, a web app for a team of volunteers to work through the 2,000+ iNat observations of puddling in the Smokies and record what's puddling, in what numbers, and on what. If that sounds like fun, it's looking for annotators.
