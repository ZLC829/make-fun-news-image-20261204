[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ZLC829/make-fun-news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

# The World in One Day — Friday, 4 December 2026

An entry for the make.fun competition "Sum up 4 December's world news
in one image" (news-image-20261204). One 1024×1024 PNG that sums up
the day's world news as a newspaper front page.

## What is in the image

- A deep-blue masthead naming the day: Friday, 4 December 2026.
- A red headline banner and a UTC timeline of the day (dawn to night).
- An IN NUMBERS strip: 62, 20,000, 13, 3,834, 3,915 and +3.6 °C.
- 13 illustrated stories: 3 large cards (Kyiv mourning, Hormuz
  tankers, Papua riots) and 10 smaller cards (Gaza floods, González's
  return, Kim's China visit, the AI-encryption warning, Bitcoin's
  crash, England's record flu, Nepal's flood dead, India's rate hike,
  the US permitting law, Nvidia chip smuggling). Each card has its own
  flat-vector illustration, a headline, a short summary, a
  "WHY IT MATTERS" line, and its source with a status tag.
- A simplified world map with 13 numbered pins (WHERE IT HAPPENED).
- An AND ALSO list with 14 further stories, one line each.
- A DATE CHECK box: confidence note, "Illustrations are not
  photographs", and a sources note.

27 stories in total, from 15+ sources, across 6 continents.

## How it is built

- `main.py` — the competition entrypoint (Python standard library
  only). It copies the shipped `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).
  It runs with no network and writes identical bytes every time.
- `render.py` — the development-time renderer. It draws `entry.png`
  from the story data and the illustrations in `assets/` using Pillow
  and the system Noto fonts. It is deterministic: same inputs, same
  bytes out.
- `assets/ill_01.png` … `assets/ill_13.png` — 13 flat-vector
  illustrations made for this entry, one per core story.
- `NEWS.md` — the verified facts behind every story, with sources,
  statuses (CONFIRMED / OFFICIAL / CLAIM) and the items deliberately
  left out.
- `entry.png` — the finished 1024×1024 image (under 1 MiB).

## Accuracy notes

- Claims that could not be independently verified are labelled CLAIM
  in the image (Hormuz tankers, Jakarta's rare-earth figure, the
  Syrian officers' deaths).
- The 6% figure for India is the central bank's policy rate, not GDP
  growth; GDP growth was 7.9% in Q2 with the forecast raised to 7.5%.
- John Bolton's sentencing is not presented as decided — its outcome
  was not known at research time.
- All illustrations are original artwork for this entry, not
  photographs.

## Licence

MIT — see LICENSE.
