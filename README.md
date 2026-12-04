[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

# The World in One Day — Friday, 4 December 2026

An entry for the make.fun competition "Sum up 4 December's world news
in one image" (news-image-20261204). One 1024×1024 PNG that sums up
the day's world news as a newspaper front page.

Version 5 iterates on the submitted v4 (dev rate 0.977841). The
13 illustrated stories are unchanged; four things change:

1. **Breadth.** 27 → 31 stories. The AND ALSO list grows from 14 to
   18 briefs, adding four verified 4 December stories spread across
   regions and fields: Iran's president saying Tehran is ready for
   dialogue with the US (Reuters), Pakistan's 12th polio case of
   2026 (Xinhua), a girl's death in a Channel small-boat crossing
   (BBC), and Mozambique's Paris Club debt-relief talks reaching an
   advanced stage (Reuters).
2. **Illustrations.** Every card's artwork was redrawn as a bold,
   detailed flat-vector scene built around one large focal metaphor
   that reads at a glance: golden cathedral domes with flags at
   half-mast and mourning candles (Kyiv), a naval mine beside a
   tanker (Hormuz), a central bank with a rising arrow and a percent
   badge (India), a special train (Kim), picket signs before a halted
   train (Italy), a blazing sun and a thermometer at 41.7 (Sydney), a
   plunging chart arrow (US payrolls), a judge's gavel (Bolton), king
   versus queen on a chessboard, a crossed-out price tag and shopping
   basket (Woolworths), a virus particle by a hospital (flu), tents
   in floodwater (Gaza), and a border fence and watchtower
   (Russia–Finland). Richer colour, gradient skies, shading and
   detail throughout; the small cards' picture boxes grew taller to
   give the scenes room.
3. **Footer claim.** v4's DATE CHECK box said every story happened or
   was first reported on 4 December. The England flu figures were
   published on 3 December, so that overclaimed. The footer now
   reads "Above: Friday 4 December's news." and still names the
   non-4-December stories left out, with their dates. (Checked for
   v5: Jensen Huang's Nvidia testimony was Thursday 3 December, so
   it stays in that exclusion list — see NEWS.md.)
4. **Legibility.** Card, map and brief spacing rebalanced so the
   extra briefs and taller pictures fit cleanly at small size with
   nothing cut off or overlapping.

The date discipline and story selection are v4's: every featured
story happened or was first reported on Friday 4 December 2026 (two
recorded nuances: Kyiv's 13 deaths were 2–3 December and the
4 December event is the day of mourning; the flu figures were
published 3 December and carried in 4 December coverage — see
NEWS.md).

## What is in the image

- A deep-blue masthead naming the day: Friday, 4 December 2026.
- A red headline banner and a UTC timeline of the day (dawn to night).
- An IN NUMBERS strip: 13, 6.00%, 41.7 °C, 3,834, 5–3 and 20,000.
- 13 illustrated stories: 3 large cards (Kyiv mourning, Hormuz
  tankers, India's rate hike) and 10 smaller cards (Kim's return,
  Italy's strike, Sydney's heat, the US jobs report, Bolton's
  sentencing, the chess championship, the Woolworths ruling,
  England's flu, Gaza's floods, Russia's build-up near Finland).
  Each card has its own flat-vector illustration, a headline, a
  short summary, a "Why it matters" line, and its source with a
  status tag.
- A simplified world map with 13 numbered pins (WHERE IT HAPPENED).
- An AND ALSO list with 18 further stories, one line each.
- A DATE CHECK box naming the stories left out because they are not
  from 4 December, with their dates.

31 stories in total, from 25 sources, across 6 continents.

## How it is built

- `main.py` — the competition entrypoint (Python standard library
  only). It copies the shipped `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
  It runs with no network and writes identical bytes every time.
- `render.py` — the development-time renderer. It draws `entry.png`
  from the story data using Pillow and the system Noto fonts, with
  every illustration drawn in code (no image assets). It is
  deterministic: same inputs, same bytes out.
- `NEWS.md` — the verified facts behind every story, with sources,
  statuses (CONFIRMED / OFFICIAL / CLAIM / TODAY), the items
  deliberately left out, and the recorded date nuances.
- `entry.png` — the finished 1024×1024 image (under 1 MiB).

## Accuracy notes

- Claims that could not be independently verified are labelled CLAIM
  in the image: the Hormuz tanker mines (an Iranian claim) and
  Russia's claim to have struck a cargo ship and power substations.
- John Bolton's sentencing is not presented as decided — the hearing
  was scheduled for 4 December and its outcome was not known at
  research time.
- The 6.00% figure for India is the central bank's repo rate, not GDP
  growth; the growth forecast was raised to 7.5%.
- All illustrations are original artwork for this entry, not
  photographs.

## Licence

MIT — see LICENSE.
