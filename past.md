---
title: Past work
nav: about
permalink: /past/
lede: Before DLiA, I studied dragonflies and damselflies (Odonata) and built software to identify them from images of their wings. Here's that work, my publications, and a trip journal I never finished.
---

## Research

**Identifying Odonata from their wings.** For my PhD (Rutgers University–Newark, 2016), I built software in Python that identifies dragonflies and damselflies to species from scans of their wings, using features that describe wing color, pattern, and shape. It reached up to 92% accuracy, in the same range as experts. ([code](https://github.com/willkuhn/odomatic-wings))

**wingrid.** A small Python package that fits a deformable grid to images of insect wings, so color can be sampled from the same spots on every wing and compared. ([code](https://github.com/willkuhn/wingrid))

**Automatic landmarking.** Software that learns where to place landmarks (points on the same, biologically meaningful spots on every specimen) on wing images, borrowing from face recognition and medical imaging, to take the hand-clicking out of shape analysis.

**Color polymorphism in *Polythore* damselflies.** With Melissa Sánchez Herrera and colleagues, I compared wing color and shape data with molecular data for this Neotropical genus. The two disagreed in ways that suggest both polymorphic species and cryptic species. ([paper](https://doi.org/10.1371/journal.pone.0125074))

**Targeted Odonata Wing Digitization (TOWD) Project.** An NSF-funded collaboration to image the wings of every North American dragonfly and damselfly species and build a public library of wing images. ([project site](https://willkuhn.github.io/towd/))

**Photo-based species identification.** As an NSF postdoc at the University of Tennessee, I worked on identifying dragonflies and damselflies from ordinary photos rather than wing scans.

**Zen of Dragons.** A [Zooniverse project](https://www.zooniverse.org/projects/willkuhn/zen-of-dragons) where volunteers annotated photos of dragonflies and damselflies, to train a model to find them in images.

## Publications

These stop around 2018. For anything newer, see [Google Scholar](https://scholar.google.com/citations?user=zQARkFYAAAAJ) or [ORCID](https://orcid.org/0000-0002-5506-6379).

{:.pubs}
- Kohli, MK, G Sahlén, **WR Kuhn**, E Pilgrim, JL Ware. 2018. Extremely low genetic diversity in a circumpolar dragonfly species, *Somatochlora sahlbergi* (Insecta: Odonata: Anisoptera). *Scientific Reports* 8: 15114. [link](https://www.nature.com/articles/s41598-018-32365-7) · [pdf]({{ '/assets/docs/Kohli_et_al_2018_sahlbergi.pdf' | relative_url }})
- **Kuhn, WR**. 2016. Three approaches to automating taxonomy with emphasis on the Odonata (dragonflies and damselflies). PhD dissertation, Rutgers University, Newark, NJ. 189 pp.
- Sánchez-Herrera, M, **WR Kuhn**, MO Lorenzo-Carballa, KM Harding, N Ankrom, TN Sherratt, J Hoffman, H Van Gossum, JL Ware, A Cordero-Rivera, CD Beatty. 2015. Mixed signals? Morphological and molecular evidence suggest a color polymorphism in the Neotropical *Polythore* damselflies. *PLOS One* 10(4): e0125074. [link](https://doi.org/10.1371/journal.pone.0125074) · [pdf]({{ '/assets/docs/Sanchez_et_al_2015_Polythore.pdf' | relative_url }})
- **Kuhn, WR**, RR Youngman, K Love, T Mize, S Wu, CA Laub. 2013. Billbugs (Coleoptera: Curculionidae) new to orchardgrass (*Dactylis glomerata*) grown in Virginia. *Entomological News* 123(4): 315–316. [link](https://doi.org/10.3157/021.123.0405) · [pdf]({{ '/assets/docs/Kuhn_et_al_2013_Ent_News.pdf' | relative_url }})
- **Kuhn, WR**, RR Youngman, S Wu, CA Laub. 2013. Ecology, taxonomy, and pest management of billbugs (Coleoptera: Curculionidae) in orchardgrass of Virginia. *Journal of Integrated Pest Management* 4(3): B1–B5. [link](https://doi.org/10.1603/IPM12022) · [pdf]({{ '/assets/docs/Kuhn_et_al_2013_JIPM.pdf' | relative_url }})
- **Kuhn, WR**, JL Ware. 2013. A review of *Dragonflies and Damselflies of the East* (Princeton Field Guides) by Dennis Paulson. *Entomologica Americana* 119(1&2): 46. [link](https://doi.org/10.1664/12-BR-008.1)
- Biazzo, I, GR Bourne, D Evangelista, J Evangelista, V Funk, M Sánchez-Herrera, C Kelloff, MK Kohli, **W Kuhn**, N Sroczynski, J Ware. 2012. Guyana days: collecting in the northern Guyana Shield. *Argia* 24: 12–14. [pdf]({{ '/assets/docs/Biazzo_et_al_2012_Argia.pdf' | relative_url }})
- **Kuhn, WR**. 2010. Pest management of billbugs in orchardgrass grown in Virginia. Master's thesis, Department of Entomology, Virginia Tech, Blacksburg. 81 pp. [pdf]({{ '/assets/docs/Kuhn_2010_MS_thesis.pdf' | relative_url }})
- **Kuhn, WR**, RR Youngman, CA Laub, KP Love, TA Mize. 2010. Bluegrass billbug pest management in orchardgrass. Virginia Cooperative Extension pub. 444-040. [pdf]({{ '/assets/docs/Kuhn_et_al_2010_Bluegrass_Billbug.pdf' | relative_url }})
- **Kuhn, WR**, RR Youngman, CA Laub, KP Love, TA Mize. 2010. Hunting billbug pest management in orchardgrass. Virginia Cooperative Extension pub. 444-041. [pdf]({{ '/assets/docs/Kuhn_et_al_2010_Hunting_Billbug.pdf' | relative_url }})

## A trip journal I never finished {#journal}

In August 2015, my labmate Manpreet Kohli and I headed up the Dempster Highway in Canada's Yukon looking for the Treeline Emerald (*Somatochlora sahlbergi*), an elusive arctic dragonfly. We started a journal of the trip and never finished it, but here's what we wrote:

{:.journal-list}
{% for post in site.posts reversed %}
- [{{ post.title }}]({{ post.url | relative_url }}) <span class="muted">{{ post.date | date: '%-d %B %Y' }}</span>
{% endfor %}
