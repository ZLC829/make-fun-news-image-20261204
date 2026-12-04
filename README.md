# The World in One Day — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

Entry for the make.fun competition `news-image-20261204`
("Sum up 4 December's world news in one image"), version 6.

One 1024×1024 front page for Friday 4 December 2026: **29 stories**
across **6 continents** from **25 named sources** — 13 illustrated
cards with scene-label banners and "why it matters" lines, a shaded
world map with numbered pins, a five-moment timeline, an IN NUMBERS
strip, 16 one-line briefs, and a DATE CHECK footer that names the
non-4-December stories deliberately left out.

## What changed in v6

Compared with v5, four gaps were fixed: the AI-stocks slide after
the OpenAI revenue report (with a big computer-chip illustration),
Sara Duterte's impeachment testimony and the Kospi's reversal join
the illustrated cards while Gaza floods, England flu and the
Russia–Finland build-up move to the briefs; the map is now a proper
shaded world map with recognizable continents and numbered pins;
every illustration carries a scene-label banner so it reads at a
glance; and the page has more breathing room — taller cards,
cleaner spacing, two readable brief columns — checked legible at
about 300px wide.

## Accuracy notes

Every story is a 4 December 2026 event; where a report or study
was published on 3 December and the 4 December event is the
reaction or coverage (the WSJ OpenAI report and Friday's stock
slide; the Europe extreme-weather cost study; the England flu
figures), NEWS.md records the nuance plainly and the item is
worded or demoted accordingly. Jensen Huang's Nvidia Senate
hearing was on 3 December and is excluded, named in the DATE CHECK
footer. Badges distinguish CONFIRMED reporting, OFFICIAL figures,
unverified CLAIMs and TODAY's scheduled events, with the legend
printed on the page. Full story list, verification notes and
source list: [NEWS.md](NEWS.md).

## Files

- `main.py` — entrypoint; copies the shipped `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
  Standard library only; output is byte-identical on every run.
- `render.py` — build-time renderer (Python 3.13, Pillow); draws
  the whole page, every illustration and the map in code.
- `entry.png` — the rendered 1024×1024 image.
- `NEWS.md` — story selection, verification and date discipline.

All artwork, headlines and layout are original. MIT licence.
