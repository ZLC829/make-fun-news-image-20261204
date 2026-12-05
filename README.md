# The World in One Day — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

Entry for the make.fun competition `news-image-20261204`
("Sum up 4 December's world news in one image"), version 8.

One 1024×1024 front page for Friday 4 December 2026: **23 stories**
across **6 continents** from **20 named sources**. A full-width
hero card leads with Kyiv's day of mourning, followed by ten
illustrated cards — each with a scene-label banner, a gold
"4 DEC" date chip, a "why it matters" line and a source — an
IN NUMBERS strip, a shaded world map with pins numbered to the
cards, twelve one-line briefs, and a DATE CHECK footer naming
the non-4-December stories deliberately left out.

## What changed in v8

An advisor compared v7 with the leading entries and found the
selection, breadth and faithfulness already strong, but the date
discipline hidden in the footer and eight stacked information
layers flattening at 300px with no single story of the day
standing out. Three changes followed. Kyiv becomes a full-width
hero card whose headline foregrounds the day of mourning, with
the 2–3 December timing of the deaths stated in the summary.
Every card gains a "4 DEC" chip inside its scene-label banner,
so the date attribution sits on each card face. Density is
trimmed from 13 cards + 16 briefs to 11 cards + 12 briefs:
Woolworths and Bolton are demoted to briefs, the weakest briefs
are cut, and the five-moments timeline strip is dropped, with
the freed space going to the hero card and breathing room.
Everything v7 fixed stays fixed — attributed Hormuz headline
with CLAIM badge, no slipped Falcon 9 launch claimed, the
Europe weather-cost brief still out. Full details in
[NEWS.md](NEWS.md).

## Accuracy notes

Every story is a 4 December 2026 event. Where a report landed on
3 December and the 4 December event is the reaction — the WSJ
OpenAI report and Friday's stock slide — the card is worded
around the Friday event and NEWS.md records the nuance. Jensen
Huang's Nvidia Senate hearing was on 3 December and is excluded,
named in the DATE CHECK footer. Badges distinguish CONFIRMED
reporting, OFFICIAL figures, unverified CLAIMs and TODAY's
scheduled events, with the legend printed on the page. Full
story list, verification notes and source list:
[NEWS.md](NEWS.md).

## Files

- `main.py` — entrypoint; copies the shipped `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
  Standard library only; output is byte-identical on every run.
- `render.py` — build-time renderer (Pillow); draws the whole
  page, every illustration and the map in code.
- `entry.png` — the rendered 1024×1024 image.
- `NEWS.md` — story selection, verification and date discipline.

All artwork, headlines and layout are original. MIT licence.
