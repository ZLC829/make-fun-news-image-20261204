# The World in One Day — Friday, 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

Entry for the make.fun competition `news-image-20261204`
("Sum up 4 December's world news in one image"), version 7.

One 1024×1024 front page for Friday 4 December 2026: **29 stories**
across **6 continents** from **25 named sources** — 13 illustrated
cards with scene-label banners and "why it matters" lines, a shaded
world map with numbered pins, a five-moment timeline, an IN NUMBERS
strip, 16 one-line briefs, and a DATE CHECK footer that names the
non-4-December stories deliberately left out.

## What changed in v7

The v6 page is kept exactly; only small credibility fine points are
fixed. The Hormuz headline now attributes the claim ("Iran says
three tankers struck mines in Hormuz") instead of stating it as
fact, and the AI-stocks headline and banner say "on OpenAI revenue
report" rather than asserting the miss. IN NUMBERS replaces the
"~20% OpenAI revenue shortfall" figure — reported late on
3 December — with a verified Friday figure, CoreWeave shares
closing down 12.2% on 4 December. Every timeline time was
re-verified: two were wrong, including a Falcon 9 NROL-132 liftoff
that in fact slipped to 5 December, so the timeline now runs RBI
rate announcement, Kyiv minute of silence, CHORUS liftoff, US
payrolls release and the Wall Street close, and the SPACE brief
claims only the launch that happened. The Europe extreme-weather
cost brief (paper published 3 December) is dropped and named in
the DATE CHECK exclusions, replaced by a Hanukkah brief (first
candle at sundown 4 December). A careful re-read also softened
hype wording, attributed claim-based briefs, and corrected a map
pin. Full details in [NEWS.md](NEWS.md).

## Accuracy notes

Every story is a 4 December 2026 event; where a report was
published on 3 December and the 4 December event is the reaction
(the WSJ OpenAI report and Friday's stock slide; the England flu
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
