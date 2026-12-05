# NEWS.md — story selection, verification and date discipline (v7)

Entry for make.fun competition `news-image-20261204`: "Sum up
4 December's world news in one image." The image is dated **Friday,
4 December 2026** and carries **29 stories** — 13 illustrated cards
and 16 one-line briefs — across **6 continents**, from **25 named
sources**.

## What changed in v7

V6 (dev rate 0.977034, 11 won / 1 drawn / 0 lost) is kept exactly —
same cards, map, scene labels, layout and briefs — and only small
credibility fine points are fixed (judge criteria 3, clarity and no
contradiction, and 4, faithfulness and no hype). Every change was
verified against real sources on 5 December 2026:

1. **Hormuz headline attributes the claim.** "Three tankers hit
   mines in the Strait of Hormuz" stated an unverified claim as
   fact; the headline now reads "Iran says three tankers struck
   mines in Hormuz", keeping the CLAIM badge and body. The same
   treatment for the AI card: headline "AI stocks slide on OpenAI
   revenue report" (was "as OpenAI misses its target") and banner
   "AI STOCKS SLIDE ON OPENAI REPORT" (was "ON OPENAI MISS").
2. **IN NUMBERS figure re-dated.** "~20% OpenAI revenue shortfall"
   was reported by the WSJ late on Thursday 3 December, so it is
   replaced by a verified Friday figure: CoreWeave shares closing
   down 12.2% on 4 December (Oracle closed down 9.5%, Nebius down
   11.5%, Nvidia down 7.8%). The AI card summary now ends "Oracle
   fell 9.5%" instead of the undated "chip shares fell".
3. **Timeline times re-verified; two were wrong.**
   - 03:05 "Riyadh intercept" could not be verified. The coalition
     announced the 4 December intercept at about 01:27 UTC; the
     1:59 a.m. emergency response in some reports belongs to the
     previous night's debris incident (3 December). The slot is
     replaced by the RBI rate announcement, 10:00 IST = 04:30 UTC.
   - 07:01 "Kyiv mourning" becomes 07:00 "Kyiv minute of silence":
     Ukraine's nationwide minute of silence is at 09:00 Kyiv time
     daily by law, observed on the day of mourning.
   - 12:55 Falcon 9 CHORUS liftoff verified (Spaceflight Now and
     launch trackers; launched successfully).
   - 13:30 US payrolls verified (BLS release 08:30 ET; November
     payrolls −6,000, unemployment 4.0%).
   - 20:17 "Falcon 9 NROL-132 liftoff" was wrong: the launch did
     not happen on 4 December. The target slipped that afternoon
     from 20:17 UTC to 5 December 19:48 UTC. The slot becomes
     21:00 "Wall Street closes lower" (16:00 ET close; indexes
     ended sharply lower on the AI selloff and weak payrolls),
     and the SPACE brief is corrected from "Two Falcon 9 launches
     in one day" to the single CHORUS launch.
4. **Europe weather-cost brief dropped.** The €112bn study paper
   was published 3 December (coverage 4 December), so under strict
   date discipline it is out and named in the DATE CHECK
   exclusions. It is replaced by a verified 4 December brief:
   Hanukkah begins at sundown on Friday 4 December, first candle
   lit before Shabbat (Ynet News). Story and source counts stay
   29 and 25 (Ynet News replaces Nature in the source list).
5. **Micro-fixes from a careful re-read.**
   - Kyiv headline: "13 killed in this week's strikes" (the deaths
     were 2–3 December; 4 December is the mourning).
   - India headline: "lifts growth forecast to 7.5%" (the RBI
     raised its FY27 GDP forecast to 7.5%; verified).
   - Italy headline: "Italy hit by 24-hour general strike" (was
     "grinds to a halt", which overstates disrupted trains,
     schools and clinics).
   - Kospi headline: "in reversal" (drops "wild"; the +2.98%
     intraday high and −5.01% close are verified).
   - Woolworths headline: "discounts not genuine" (the court's
     finding; was "were a sham").
   - Claim-based briefs attributed: "Saudis say they downed a
     Houthi missile over Riyadh again" (SPA/coalition claim, the
     second consecutive night); "Ukraine says it hit Russia's
     Sverdlov explosives plant"; the Gaza troops item marked
     "Plan:" since it is a reported intention, not an event.
   - Map pins: the Bolton pin sat over New York; it now sits in
     Maryland, where the sentencing is held. The payrolls pin,
     a national story, moves mid-country so the two pins stay
     distinct.

All illustrations, headlines and layout are original work drawn in
code (`render.py`, Pillow). Nothing is copied from any other entry.

## The 13 illustrated cards

1. **Kyiv mourns 13 killed in this week's strikes** (CONFIRMED,
   Ukrainska Pravda). Friday 4 December was a day of mourning in
   Kyiv for 13 civilians killed in that week's strikes; flags at
   half-mast. Date nuance: the deaths occurred on 2–3 December; the
   4 December event featured is the day of mourning itself.
2. **Iran says three tankers struck mines in Hormuz** (CLAIM,
   Jerusalem Post / Reuters). Iran's Revolutionary Guards said three
   tankers struck naval mines and caught fire and two more turned
   back. Unverified claim, attributed in the headline and badged.
3. **India hikes rate to 6%, lifts growth forecast to 7.5%**
   (OFFICIAL, Nikkei Asia). The Reserve Bank of India lifted its
   repo rate 50 basis points to 6.00%, the biggest hike in four
   years, and raised its FY27 GDP growth forecast to 7.5%.
   Announced 10:00 IST (04:30 UTC) on 4 December.
4. **Kim home after first state visit to China** (CONFIRMED,
   Reuters / KCNA). Kim Jong Un returned by special train after
   talks with Xi Jinping.
5. **Italy hit by 24-hour general strike** (CONFIRMED,
   US Embassy Rome). Base unions struck across Italy; trains,
   schools and clinics disrupted.
6. **Sydney swelters at 41.7 °C in first big heatwave** (CONFIRMED,
   Reuters). Sydney Airport hit 41.7 °C; total fire bans across
   Greater Sydney.
7. **AI stocks slide on OpenAI revenue report** (CONFIRMED,
   WSJ / Reuters). The Wall Street Journal reported late Thursday
   3 December that OpenAI ended November with about $50bn in
   annualized revenue, roughly 20% below its internal
   fourth-quarter outlook; on Friday 4 December AI and chip shares
   fell hard (CoreWeave closed down 12.2%, Oracle down 9.5%,
   Nebius down 11.5%, Nvidia down 7.8%). The featured 4 December
   event is Friday's market slide, and the card is worded that way.
8. **Sara Duterte takes the stand in impeachment trial** (CONFIRMED,
   Nikkei Asia / Al Jazeera). The Philippine vice president
   testified for the first time on Friday 4 December (day 49 of the
   Senate trial), denying unexplained wealth — about $13m alleged
   undisclosed — ahead of a possible verdict before the Senate's
   18 December recess.
9. **US payrolls shrink by 6,000** (OFFICIAL, BLS). November
   payrolls fell 6,000 against a +90,000 forecast; unemployment
   4.0%. Released Friday 4 December, 13:30 UTC.
10. **Kospi soars, then plunges 5% in reversal** (CONFIRMED,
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
13. **Court: Woolworths' discounts not genuine** (OFFICIAL,
    Reuters). Australia's Federal Court found Woolworths' "Prices
    Dropped" discounts were not genuine.

## The 16 AND ALSO briefs

- HUMANITARIAN — Floods swamp 20,000 tents in Gaza; UN says 67
  camps hit. (Malay Mail)
- HEALTH — England flu fills a record 3,834 hospital beds a day.
  (NHS England). Date nuance: the figures were published
  3 December and carried in 4 December coverage; carried as a
  brief for that reason.
- SECURITY — Russia builds up five military sites near Finland.
  (Reuters)
- CULTURE — Hanukkah begins at sundown; first candle lit before
  Shabbat. (Ynet News). Hanukkah 2026 begins at sundown on Friday
  4 December; the first candle is lit that evening, before the
  Shabbat candles.
- CLIMATE — South Africa: severe storms threaten eight provinces.
  (SAWS)
- POLITICS — Lula receives first José Mujica award at Mercosur
  summit. (Uruguay News)
- WAR — Saudis say they downed a Houthi missile over Riyadh again.
  (SPA). The coalition said early on 4 December (announced about
  01:27 UTC) that air defences intercepted a Houthi cruise missile
  over the Riyadh region, a day after debris from another
  intercepted missile injured four people; attributed as a claim.
- SPACE — Falcon 9 launches Canada's CHORUS radar satellites.
  (Spaceflight Now). Liftoff 12:55 UTC from Cape Canaveral,
  successful. The day's second planned Falcon 9 launch, NROL-132
  from Vandenberg, slipped to 5 December and is not claimed.
- ECONOMY — EU disburses €1.79bn to Ukraine under its €90bn loan.
  (European Commission)
- DIPLOMACY — Paris conference tightens sanctions on Russia's
  shadow fleet. (Ukrinform)
- WAR — Ukraine says it hit Russia's Sverdlov explosives plant.
  (Reuters). Attributed to Ukraine's General Staff.
- DIPLOMACY — Iran's president says Tehran is ready for dialogue
  with the US. (Reuters)
- HEALTH — Pakistan confirms its 12th polio case of 2026, a boy in
  Bannu. (Xinhua)
- MIGRATION — A primary-school-age girl dies in a Channel boat
  crossing. (BBC)
- POLITICS — UN General Assembly: 91 nations back return of
  Ukrainian children. (UN)
- DIPLOMACY — Plan: 500 foreign troops to deploy to Gaza within
  60 days. (Dawn). A reported plan, marked as such.

## Date discipline and exclusions

Every featured story is a Friday 4 December 2026 event, with the
nuances recorded above stated plainly rather than smoothed over.
The footer DATE CHECK names stories deliberately left out because
they are not 4 December news: Edmundo González landing in Caracas
(3 Dec), Bitcoin's 14% plunge (3 Dec), Nepal's flood-death
declaration (3 Dec), Papua unrest since 1 Dec, Trump signing the
permitting law (3 Dec), Jensen Huang's Nvidia Senate hearing
(3 Dec — checked and excluded; the chip card is Friday's AI-stock
slide, not the hearing), the Europe extreme-weather cost study
(paper published 3 Dec; dropped in v7), and the NSA encryption
warning (2–3 Dec). The footer claim is the accurate "Above: Friday
4 December's news" — no "first reported" overclaim and no
"3–4 December" coverage claim.

Badges: CONFIRMED = reported by the named source; OFFICIAL = from
the institution itself; CLAIM = unverified claim, attributed;
TODAY = scheduled for 4 December. The legend is printed in full in
the footer.

## Sources (25)

Ukrainska Pravda, Jerusalem Post, Reuters, Nikkei Asia, KCNA,
US Embassy Rome, WSJ, Al Jazeera, BLS, Yonhap, AP, Sportstar,
Malay Mail, NHS England, Ynet News, SAWS, Uruguay News, SPA,
Spaceflight Now, European Commission, Ukrinform, Xinhua, BBC, UN,
Dawn.
