[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

# The World in One Day — Friday, 4 December 2026

An entry for the make.fun competition "Sum up 4 December's world news
in one image" (news-image-20261204). One 1024×1024 PNG that sums up
the day's world news as a newspaper front page.

Version 4 is a revision of the submitted v3. It fixes two things the
v3 comparison against the leading entries showed:

1. **Date discipline.** Every featured story happened or was first
   reported on Friday 4 December 2026. The v3 lead (González flying
   home, 3 December), Bitcoin's crash (3 December), Nepal's
   flood-death declaration (August floods, declared 3 December), the
   Papua unrest (since 1 December), and other pre-4-December stories
   are out. The image's DATE CHECK box now names the excluded
   stories with their dates instead of claiming "3–4 December"
   coverage.
2. **Story selection.** The 13 illustrated stories are the day's
   consensus biggest stories, each verified against a real source:
   Kyiv's day of mourning, the Hormuz mine claim, India's rate hike
   to 6.00%, Kim's return from China, Italy's general strike,
   Sydney's 41.7 °C heatwave, the US jobs report, Bolton's
   sentencing, the World Chess Championship Game 9, the Woolworths
   court ruling, England's record flu admissions, Gaza's floods, and
   Russia's military build-up near Finland.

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
  short summary, a "WHY IT MATTERS" line, and its source with a
  status tag.
- A simplified world map with 13 numbered pins (WHERE IT HAPPENED).
- An AND ALSO list with 14 further stories, one line each.
- A DATE CHECK box naming the stories left out because they are not
  from 4 December, with their dates.

27 stories in total, from 15+ sources, across 6 continents.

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
  deliberately left out, and the two date nuances (Kyiv's deaths
  were 2–3 December, the mourning day is 4 December; the flu
  figures were published 3 December and carried in 4 December
  coverage).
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
