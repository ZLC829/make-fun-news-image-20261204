# NEWS.md — story selection, verification and date discipline (v6)

Entry for make.fun competition `news-image-20261204`: "Sum up
4 December's world news in one image." The image is dated **Friday,
4 December 2026** and carries **29 stories** — 13 illustrated cards
and 16 one-line briefs — across **6 continents**, from **25 named
sources**.

## What changed in v6

V5 (dev rate 0.978775) was compared with the leading entries and four
gaps were identified; the user approved fixing exactly those:

1. **Selection.** Three big 4 December stories v5 lacked join the
   illustrated cards: the AI-stocks slide after the OpenAI revenue
   report (card 7, big computer-chip illustration), Philippine Vice
   President Sara Duterte testifying in her impeachment trial
   (card 8), and the Kospi's wild reversal in Seoul (card 10).
   V5's weaker cards — Gaza floods, England flu figures, Russia's
   build-up near Finland — move to the AND ALSO briefs. The Europe
   extreme-weather cost study (€112bn) is carried as a brief (see
   date nuance below). Total breadth is 29 stories, trimmed from
   v5's 31 to buy breathing room.
2. **Map.** A proper world map: shaded, recognizable continent
   shapes (the Americas, Europe, Africa, Asia, Australia, plus
   Greenland, Madagascar, Japan, Indonesia and New Zealand) with a
   graticule and numbered pins matching the 13 cards at
   approximately correct locations, replacing v5's pale wash.
3. **Scene labels.** Every illustration carries a small banner
   naming the scene in original wording (DAY OF MOURNING, NAVAL
   MINES, RATE HIKE, TRAIN HOME, GENERAL STRIKE, HEATWAVE,
   AI STOCKS, IMPEACHMENT, JOBS REPORT, KOSPI REVERSAL, SENTENCING,
   GAME 9, COURT RULING), so each picture reads at a glance.
4. **Breathing room.** Taller cards, cleaner section spacing and a
   two-column brief list at a readable size; checked legible at
   1024px and at about 300px wide, with no cut-off, garbled or
   overlapping text.

All illustrations, headlines and layout are original work drawn in
code (`render.py`, Pillow). Nothing is copied from any other entry;
other entries were read only to identify the four gaps above.

## The 13 illustrated cards

1. **Kyiv mourns 13 killed in Russian strikes** (CONFIRMED,
   Ukrainska Pravda). Friday 4 December was a day of mourning in
   Kyiv for 13 civilians killed in that week's strikes; flags at
   half-mast. Date nuance: the deaths occurred on 2–3 December; the
   4 December event featured is the day of mourning itself.
2. **Three tankers hit mines in the Strait of Hormuz** (CLAIM,
   Jerusalem Post / Reuters). Iran's Revolutionary Guards said three
   tankers struck naval mines and caught fire and two more turned
   back. Unverified claim, badged as such.
3. **India hikes rate to 6%, lifts growth to 7.5%** (OFFICIAL,
   Nikkei Asia). The Reserve Bank of India lifted its repo rate
   50 basis points to 6.00%, the biggest hike in four years.
4. **Kim home after first state visit to China** (CONFIRMED,
   Reuters / KCNA). Kim Jong Un returned by special train after
   talks with Xi Jinping.
5. **Italy grinds to a halt in 24-hour general strike** (CONFIRMED,
   US Embassy Rome). Base unions struck across Italy; trains,
   schools and clinics disrupted.
6. **Sydney swelters at 41.7 °C in first big heatwave** (CONFIRMED,
   Reuters). Sydney Airport hit 41.7 °C; total fire bans across
   Greater Sydney.
7. **AI stocks slide as OpenAI misses its target** (CONFIRMED,
   WSJ / Reuters). The Wall Street Journal reported OpenAI ended
   November with about $50bn in annualized revenue, roughly 20%
   below its internal fourth-quarter outlook; on Friday 4 December
   AI and chip shares fell (Oracle nearly 7%, CoreWeave and Nebius
   around 12%, Nasdaq futures down about 2%). Date nuance: the WSJ
   report itself was published on Thursday evening 3 December; the
   featured 4 December event is Friday's market slide, and the card
   is worded that way.
8. **Sara Duterte takes the stand in impeachment trial** (CONFIRMED,
   Nikkei Asia / Al Jazeera). The Philippine vice president
   testified for the first time on Friday 4 December (day 49 of the
   Senate trial), denying unexplained wealth — about $13m alleged
   undisclosed — ahead of a possible verdict before the Senate's
   18 December recess.
9. **US payrolls shrink by 6,000** (OFFICIAL, BLS). November
   payrolls fell 6,000 against a +90,000 forecast; unemployment
   4.0%. Released Friday 4 December.
10. **Kospi soars, then plunges 5% in wild reversal** (CONFIRMED,
    Yonhap). Seoul's Kospi opened 1.83% higher, rose as much as
    2.98% to 5,682.55, then reversed to close down 276.72 points
    (5.01%) at 5,241.55, ending a six-session winning streak;
    Samsung Electronics fell 6.07% and SK hynix 6.28%. A "+21% from
    the November low" figure seen elsewhere could not be verified
    independently and is not used.
11. **Bolton faces sentencing in Maryland** (TODAY, AP).
    Prosecutors sought five years for John Bolton; his lawyers
    sought probation. Scheduled for 4 December.
12. **Gukesh trails Sindarov 3–5 entering Game 9** (TODAY,
    Sportstar). World chess champion D. Gukesh trails challenger
    Javokhir Sindarov 5–3 in Geneva entering Game 9 on 4 December.
13. **Court: Woolworths' discounts were a sham** (OFFICIAL,
    Reuters). Australia's Federal Court found Woolworths' "Prices
    Dropped" discounts were not genuine.

## The 16 AND ALSO briefs

- HUMANITARIAN — Floods swamp 20,000 tents in Gaza; UN says 67
  camps hit. (Malay Mail)
- HEALTH — England flu fills a record 3,834 hospital beds a day.
  (NHS England). Date nuance: the figures were published
  3 December and carried in 4 December coverage; demoted to a brief
  for that reason.
- SECURITY — Russia builds up five military sites near Finland.
  (Reuters)
- CLIMATE — Europe's extreme summer to cost €112bn in 2026, study
  says. (Nature). The study (Communications Earth & Environment,
  authors including ECB economists) estimates summer 2026
  heatwaves, droughts and floods will lower EU output by €112bn in
  2026, 0.66% of EU 2025 gross value added. Date nuance: the paper
  was published 3 December; a press release and coverage ran on
  4 December. It is carried as a brief, not a card, for that
  reason, and is the first item to drop under stricter discipline.
- CLIMATE — South Africa: severe storms threaten eight provinces.
  (SAWS)
- POLITICS — Lula receives first José Mujica award at Mercosur
  summit. (Uruguay News)
- WAR — Houthi cruise missile intercepted over Riyadh a second
  night. (SPA)
- SPACE — Two Falcon 9 launches in one day: CHORUS and NROL-132.
  (Spaceflight Now)
- ECONOMY — EU disburses €1.79bn to Ukraine under its €90bn loan.
  (European Commission)
- DIPLOMACY — Paris conference tightens sanctions on Russia's
  shadow fleet. (Ukrinform)
- WAR — Ukraine hits Russia's Sverdlov explosives plant. (Reuters)
- DIPLOMACY — Iran's president says Tehran is ready for dialogue
  with the US. (Reuters)
- HEALTH — Pakistan confirms its 12th polio case of 2026, a boy in
  Bannu. (Xinhua)
- MIGRATION — A primary-school-age girl dies in a Channel boat
  crossing. (BBC)
- POLITICS — UN General Assembly: 91 nations back return of
  Ukrainian children. (UN)
- DIPLOMACY — 500 foreign troops to deploy to Gaza within 60 days.
  (Dawn)

## Date discipline and exclusions

Every featured story is a Friday 4 December 2026 event, with the
nuances recorded above stated plainly rather than smoothed over.
The footer DATE CHECK names stories deliberately left out because
they are not 4 December news: Edmundo González landing in Caracas
(3 Dec), Bitcoin's 14% plunge (3 Dec), Nepal's flood-death
declaration (3 Dec), Papua unrest since 1 Dec, Trump signing the
permitting law (3 Dec), Jensen Huang's Nvidia Senate hearing
(3 Dec — checked and excluded; the chip card is Friday's AI-stock
slide, not the hearing), and the NSA encryption warning (2–3 Dec).
The footer claim is the accurate "Above: Friday 4 December's
news" — no "first reported" overclaim and no "3–4 December"
coverage claim.

Badges: CONFIRMED = reported by the named source; OFFICIAL = from
the institution itself; CLAIM = unverified claim, attributed;
TODAY = scheduled for 4 December. The legend is printed in full in
the footer.

## Sources (25)

Ukrainska Pravda, Jerusalem Post, Reuters, Nikkei Asia, KCNA,
US Embassy Rome, WSJ, Al Jazeera, BLS, Yonhap, AP, Sportstar,
Malay Mail, NHS England, Nature, SAWS, Uruguay News, SPA,
Spaceflight Now, European Commission, Ukrinform, Xinhua, BBC, UN,
Dawn.
