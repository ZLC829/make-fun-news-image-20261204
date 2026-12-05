# NEWS.md — story selection, verification and date discipline (v8)

Entry for make.fun competition `news-image-20261204`: "Sum up
4 December's world news in one image." The image is dated **Friday,
4 December 2026** and carries **23 stories** — one hero card, ten
illustrated cards and twelve one-line briefs — across
**6 continents**, from **20 named sources**.

## What changed in v8

V7 (dev rate 0.975571, 11 won / 1 drawn / 0 lost, the fifth
version in a row with that record) was compared with the leading
entries by an advisor model at the user's request. The diagnosis:
selection, breadth and faithfulness were already strong, but the
date discipline lived in the footer where a judge may never look,
and eight stacked information layers (cards, briefs, numbers,
timeline, map, legend, exclusion list) flattened into one grey
block at 300px with no single story of the day standing out. The
user approved exactly three changes:

1. **Kyiv hero card.** The lead story is now a full-width card at
   the top of the card area, illustration left and text right.
   The headline foregrounds the day of mourning itself; the fact
   that the 13 deaths came from strikes on 2–3 December is stated
   in the summary, accurately, alongside the half-mast flags and
   the nationwide minute of silence.
2. **Date marker on every card.** Each illustrated card carries a
   gold "4 DEC" chip inside its scene-label banner, so the date
   attribution sits on every card face instead of only in the
   footer.
3. **Density trimmed.** 13 cards + 16 briefs becomes 11 cards +
   12 briefs. Woolworths and Bolton are demoted to briefs; the
   weakest briefs are cut (England flu figures published
   3 December, Paris shadow-fleet conference, Sverdlov plant
   claim, Pakistan polio case, UN Ukrainian-children vote, and
   the reported Gaza troops plan). The five-moments timeline
   strip is dropped entirely. The IN NUMBERS strip stays, with
   figures tied to featured cards; map pins renumber to the
   11 cards; header counts match the final content exactly
   (23 stories, 6 continents, 20 sources). The freed space goes
   to the hero card and to breathing room, so the hierarchy reads
   hero first, then cards, then briefs, including at 300px.

Everything v7 fixed stays fixed: the Hormuz headline attributes
the claim and carries a CLAIM badge; no slipped Falcon 9 launch
is claimed (the SPACE brief covers only the CHORUS launch that
happened); the Europe extreme-weather cost brief stays out and
named in the exclusions; IN NUMBERS uses the verified Friday
figure for CoreWeave rather than the 3 December OpenAI report.
All story facts below were verified for v6/v7 and are carried
over unchanged; only wording, selection and layout are new.

All illustrations, headlines and layout are original work drawn in
code (`render.py`, Pillow). Nothing is copied from any other entry.

## The hero and the ten cards

1. **Kyiv holds day of mourning for 13 killed** (hero, CONFIRMED,
   Ukrainska Pravda). Friday 4 December was a day of mourning in
   Kyiv: flags at half-mast in the capital and a nationwide
   minute of silence for 13 civilians killed in strikes on
   2–3 December. Date nuance stated on the card: the deaths
   occurred on 2–3 December; the 4 December event featured is
   the day of mourning itself.
2. **Iran says mines struck three tankers in Hormuz** (CLAIM,
   Jerusalem Post / Reuters). Iran's Revolutionary Guards said
   three tankers struck naval mines and caught fire and two more
   turned back. Unverified claim, attributed in the headline and
   badged.
3. **India lifts repo rate to 6%, raises growth forecast**
   (OFFICIAL, Nikkei Asia). The Reserve Bank of India lifted its
   repo rate 50 basis points to 6.00%, the biggest hike in four
   years, and raised its FY27 GDP growth forecast to 7.5%.
4. **Kim returns home from first state visit to China**
   (CONFIRMED, Reuters / KCNA). Kim Jong Un returned by special
   train after talks with Xi Jinping.
5. **24-hour general strike disrupts Italy** (CONFIRMED,
   US Embassy Rome). Base unions struck across Italy; trains,
   schools and clinics disrupted.
6. **Sydney hits 41.7 °C in season's first heatwave** (CONFIRMED,
   Reuters). Sydney Airport hit 41.7 °C; total fire bans across
   Greater Sydney.
7. **AI shares slide after OpenAI revenue report** (CONFIRMED,
   WSJ / Reuters). The Wall Street Journal reported late Thursday
   3 December that OpenAI ended November with about $50bn in
   annualized revenue, roughly 20% below its internal
   fourth-quarter outlook; on Friday 4 December AI and chip
   shares fell hard (CoreWeave closed down 12.2%, Oracle down
   9.5%, Nebius down 11.5%, Nvidia down 7.8%). The featured
   4 December event is Friday's market slide, worded that way.
8. **Sara Duterte testifies in impeachment trial** (CONFIRMED,
   Nikkei Asia / Al Jazeera). The Philippine vice president
   testified for the first time on Friday 4 December (day 49 of
   the Senate trial), denying unexplained wealth — about $13m
   alleged undisclosed — ahead of a possible verdict before the
   Senate's 18 December recess.
9. **US payrolls fall by 6,000** (OFFICIAL, BLS). November
   payrolls fell 6,000 against a +90,000 forecast; unemployment
   4.0%. Released Friday 4 December.
10. **Kospi surges, then tumbles 5% by the close** (CONFIRMED,
    Yonhap). Seoul's Kospi rose as much as 2.98% to 5,682.55,
    then reversed to close down 5.01% at 5,241.55; Samsung
    Electronics fell 6.07% and SK hynix 6.28%. A "+21% from the
    November low" figure seen elsewhere could not be verified
    independently and is not used.
11. **Gukesh trails Sindarov 3–5 into Game 9** (TODAY,
    Sportstar). World chess champion D. Gukesh trails challenger
    Javokhir Sindarov 5–3 in Geneva entering Game 9 on
    4 December.

## The 12 AND ALSO briefs

- JUSTICE — John Bolton faces sentencing in Maryland;
  prosecutors seek five years. (AP). Demoted from a card in v8;
  scheduled for 4 December.
- COURTS — Court: Woolworths 'Prices Dropped' discounts not
  genuine. (Reuters). Demoted from a card in v8; Australia's
  Federal Court found the discounts were not genuine.
- HUMANITARIAN — Floods swamp 20,000 tents in Gaza; UN says 67
  camps hit. (Malay Mail)
- SECURITY — Russia expands five military sites near the
  Finnish border. (Reuters)
- CULTURE — Hanukkah begins at sundown, first candle lit before
  Shabbat. (Ynet News). Hanukkah 2026 begins at sundown on
  Friday 4 December.
- CLIMATE — Severe storms threaten eight South African
  provinces. (SAWS)
- POLITICS — Lula receives the first José Mujica award at
  Mercosur summit. (Uruguay News)
- WAR — Saudis say they shot down another Houthi missile over
  Riyadh. (SPA). The coalition said early on 4 December that air
  defences intercepted a Houthi cruise missile over the Riyadh
  region, a day after debris from another intercepted missile
  injured four people; attributed as a claim.
- SPACE — Falcon 9 launches Canada's CHORUS radar satellites.
  (Spaceflight Now). Liftoff 12:55 UTC from Cape Canaveral,
  successful. The day's second planned Falcon 9 launch,
  NROL-132 from Vandenberg, slipped to 5 December and is not
  claimed.
- ECONOMY — EU pays out €1.79bn to Ukraine under its €90bn
  loan. (European Commission)
- DIPLOMACY — Iran's president says Tehran is open to dialogue
  with the US. (Reuters)
- MIGRATION — Primary-school-age girl dies in Channel boat
  crossing. (BBC)

## Date discipline and exclusions

Every featured story is a Friday 4 December 2026 event, with the
nuances recorded above stated plainly rather than smoothed over,
and every illustrated card now carries a "4 DEC" marker on its
face. The footer DATE CHECK names stories deliberately left out
because they are not 4 December news: Edmundo González reaching
Caracas (3 Dec), Bitcoin's 14% plunge (3 Dec), Nepal's
flood-death ruling (3 Dec), Papua unrest since 1 Dec, Trump
signing the permitting law (3 Dec), Jensen Huang's Nvidia Senate
hearing (3 Dec — checked and excluded; the chip card is Friday's
AI-stock slide, not the hearing), the Europe extreme-weather
cost study (paper published 3 Dec), and the NSA encryption
warning (2–3 Dec). The footer claim is the accurate "Above:
Friday 4 December's news" — no "first reported" overclaim and no
"3–4 December" coverage claim.

Badges: CONFIRMED = reported by the named source; OFFICIAL =
from the institution itself; CLAIM = unverified claim,
attributed; TODAY = scheduled for 4 December. The legend is
printed in full in the footer.

## Sources (20)

Ukrainska Pravda, Jerusalem Post, Reuters, Nikkei Asia, KCNA,
US Embassy Rome, WSJ, Al Jazeera, BLS, Yonhap, Sportstar, AP,
Malay Mail, Ynet News, SAWS, Uruguay News, SPA, Spaceflight Now,
European Commission, BBC.
