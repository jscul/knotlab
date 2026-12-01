# Every eligible take branches: what stands

`EVERY-TAKE-20261201-001`. Frozen in commit 0cd5af0be0. Results are in `out/run/`, counts in `out/summary.json`.

> **Referee R1: confirmed with fixes, no Block.** All 26,594 scheduled stage readings were recounted from the raw laws,
> and every one agrees with the archive. The largest compatible crossing family is three triples everywhere. The
> referee also finds something stronger than two disjoint sign-bearing blocks: on 57 one-take departures, two signs
> fit in one grouping, as three triples on seven blocks (ABC, CDE, EFG). Twelve departures on each of the eight starts
> the cut left unread gave 83 round-12 readings: 72 with a sign, none with a fourth. On actual states, every grouping
> tested realizes all eight upper words; an unrestricted census of groupings on the grown stages was not run, so a
> binding on actual states remains open. Narrowings: denominators (7,022 histories had a scheduled read), the scope of
> the zero (crossing triples on otherwise free readings), first rounds, and prediction credit. [Referee
> report](referee-R1/report.md) · [Exact edits](referee-R1/record_edits.md) · `docs/CORRECTIONS.md`, 2026-12-01.

**Answer: no.** With no convention choosing the take, no history read reaches a fourth compatible crossing triple
through a sign, and none binds one layer up. This holds under both weightings and under every one-take departure read
from the newest choice. Removing the convention changes what is reached on the way:
- The sign (two strict bound triples sharing exactly one block, the rest apart) is no longer the newest choice's alone.
  It appears on 8 (W1) and 14 (ROUTES) of the 966 funded census starts.
- Two disjoint blocks that each carry the sign, a further condition every binding needs (the advisor's), appear in 153
  one-take departures and in one ROUTES history.
- Even then, at most three compatible crossing triples go through a sign, everywhere.

| Arm | Histories read | (a) A triple with a birth needed | (b) A sign pair | (c′) Two disjoint sign-bearing blocks | (c) Four compatible through a sign | (d) A binding set | Most compatible through a sign |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W1, 1,000 census starts, 5 each | 5,000 | 1,610 (32.2%); 599 of 966 funded starts | 8 (0.16%); 8 starts | 0 | 0 | 0 | 3 |
| ROUTES, the same | 5,000 | 1,522 (30.4%); 593 starts | 16 (0.32%); 14 starts | 1 | 0 | 0 | 3 |
| DEV, one-take departures from the newest choice | 1,722 of 4,198 | 1,572 (91.3%) | 1,284 (74.6%) | 153 (8.9%), on all 7 starts reached | 0 | 0 | 3 |

W1 and ROUTES shares are of histories as drawn under each weighting; start counts are of the 966 funded starts with at
least one of five histories showing the event. DEV counts each departure once.

- **Under the weightings, signs appear by other routes.** The 15 full named newest-choice histories have probabilities
  from about 2^−231 to 2^−84 under W1 (`out/check_newest.jsonl.gz`). Direct reading (the referee) finds none of the 24
  scheduled sign histories contains even the first six paired laws. The first scheduled detections are at rounds 6, 8,
  10 and 12 (5, 3, 2 and 14 histories); reading all earlier rounds places first occurrence at rounds 5 through 12, with
  2, 3, 2, 1, 1, 1, 4 and 10 histories. The 21 starts include census entries 1248, 1600 and 1745, which are
  also sign starts of the newest choice.
- **One-take departures keep the sign and vary it.** At round twelve, 917 of 1,565 measured departures have 360 sign
  pairs; the seven unchanged controls also have 360. Others give 0 to 564. Departures create extra sign-bearing blocks (three to six), two of them disjoint in
  153 histories. A fourth compatible triple never comes.
- **Reweighting W1 to count each history once is uninformative.** Its effective sample size is 1, so no share is given
  under that third weighting.

**What was not read or run.**
- At the 75-minute cut, the 16 DEV files contained 1,715 genuine departures and seven unchanged controls. Each file
  followed its assigned order; together they covered 1,622 consecutive jobs and 100 of the next 244. Six starts have a
  job record for every departure, including 32 timeouts (census entries 1248, 1261, 1598, 1600, 1669, 1674). At census
  entry 1745, 113 of 275 departures have records, including 20 timeouts. Eight starts were not run: 1751, 1754, 1804,
  1866, 1868, 1991, 3244 and 1565 (the referee read 12 departures of each).
- 52 departures exceeded the 300-second limit per history and were not read.
- Rounds past twelve, dedicated enumeration at two or more departures, exhaustive enumeration and further weightings.
  The two sampled arms include 7,756 histories departing from newest at least twice.
- (d) is the crossing reading on otherwise free readings. The archive contains 157 stages from 154 histories with two
  disjoint sign-bearing blocks, including four rounds of one ROUTES history; the referee's actual-state test on them
  found every tested grouping realizing all eight upper words.

**Process deviation (recorded).** The first launch of W1 and ROUTES wrote both arms to the same files: the unit command
lost `${m}` to the service manager's own expansion. Those files were deleted unread, and the two arms were rerun from a
script file (`run_w.sh`). Same code, settings and seeds.

## Predictions (frozen; the advisor's, DEV mine)

| Prediction | Held? |
| --- | --- |
| (a) histories: W1 6–20%, ROUTES 3–14% | failed: 32.2% and 30.4% |
| (a) funded starts with one of five: W1 15–45%, ROUTES 10–35% | failed: 62.0% and 61.4% |
| (b) histories: W1 at most 0.3%, ROUTES at most 0.2% | W1 held (0.16%); ROUTES failed (0.32%) |
| (b) starts: W1 at most 2%, ROUTES at most 1.5% | held: 0.83% and 1.45% |
| (b) DEV: 40–85% at round 12 | held: 74.6% |
| (c) four compatible through a sign: none | held in every arm |
| (c′) two disjoint sign-bearing blocks: none | failed: 153 DEV histories and 1 ROUTES history |
| (d) a binding set: none | held in every arm |

## Scaffolds tested

- **The choice of take** is removed, not replaced. The result is about branching under the law's other settings.
- **The weighting** (A337): the two birth-needed shares and the two sign shares differ by at most a factor of two.
  Disjoint sign-bearing blocks occur in zero W1 draws and one ROUTES draw. Both give zero on the fourth-triple and
  crossing-binding tests.
- **Nearness to the one known pattern** (DEV): it multiplies the sign and the disjoint sign-bearing blocks, and still
  gives no fourth triple.
- Still supplied by the law: one take per birth whenever a candidate exists, takes read at the start of the round,
  cancellation with offshoots, release and the fresh count (A336). Rounds to 12 and the crossing reading on free
  readings (A334) bound the claim.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower's first layer, grown with no convention choosing the take | **made**: at least one of five histories has a strict triple with an individually needed birth on 599 of 966 (W1) and 593 of 966 (ROUTES) funded starts, and those starts keep a sufficient carrier holding all nine distinctions |
| The first step toward a second layer (the sign) | **made** without the convention, on 0.8% (W1) and 1.5% (ROUTES) of funded starts |
| Two disjoint sign-bearing blocks | **made** near the newest choice (153 one-take departures) and once under ROUTES |
| A fourth compatible crossing triple, or a binding one layer up | **not made** on any history read |

## Intuition (not evidence)

A minimum crossing binding one layer up uses four triples: the parity check on two readings per block (54 such sets).
Other minimal crossing bindings use five triples (324, on all nine readings) or six (324, on seven readings), and
contain no binding four-triple subset (`ONE-BLOCK-20261201-001/referee-R1/crossing_method.md`; corrected 2026-12-01,
this read "other crossing bindings need six triples"). The parity check's four triples meet pairwise in single blocks:
six meetings, each two triples meeting once (the literature's Pasch configuration). Growth by births adds laws at a
frontier. Every history read produces a chain of meetings (the sign) and, near the paired-birth pattern, two such
chains apart. None closes all six meetings. That needs a later law to return to blocks already read, and a growth rule
that only adds fresh distinctions at its frontier may not return. This is the same shape as the earlier finding that repetition along a chain is not a tower
(A333). Cheapest test: a rule that lets a birth take two old shared distinctions from different sign-bearing blocks.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: branching takes | **Status:** STOP (no fourth triple, no binding) | 7,022 histories with a scheduled read (11,722 job records) under two weightings and one-take departures |
| Local direction: the tower made by growth under the meeting rule | **Closed after the registered disjoint-block hit, with no fourth or crossing binding** | No tested stage yields a binding forced by crossing strict triples on otherwise free readings |
| Long-term goal: G18 | Obstruction learned | Growth reaches the sign and two disjoint sign-bearing blocks, never the closing fourth triple |

**Next step:** Full pivot of this line, per the coordinator's instruction: a short close report, no new direction. The
remaining departures (eight starts) and the actual-state test of the 154 stored stages are the only unfinished checks.

**Corrections:** five Narrowings and one Not a block from referee R1 (`docs/CORRECTIONS.md`, 2026-12-01).
**Goals:** G18 checkpoint row added.
**Assumptions:**
- A337 (the two weightings) added before the run.
- A336's history records that its choice is removed here.
**Scaffolds:**
- The law's other settings (A336).
- The two weightings (A337).
- The census sample and five histories a start.
- One-take departures, cut to six of the 15 starts in full.
- Rounds to 12 and the 300-second limit.
- The crossing reading on free readings (A334).

**Advisor:** consulted before the freeze. Its changes were adopted. It was right that the weightings do not rebuild the
pattern. Both first-layer ranges were low. The two sign-history predictions allowed positive counts, and only the
ROUTES ceiling failed; both funded-start sign ceilings held. Disjoint sign-bearing blocks met a registered hit
criterion, an event already in the frozen departure pilot.
