# Births that take a shared distinction outside their parents: what stands

`OUTSIDE-TAKE-20261201-001`. Frozen in commit 8a3277ce21. Results are in `out/run/`, counts in `out/summary.json`.
Referee pending.

**Answer: yes to one layer, and no second layer on any stage read.** Under the recorded meeting rule, a birth may take
a shared distinction its parents do not hold. Growth then makes the tower's first layer from small census starts under
every form tested:
- three strict block majorities bound by exactly not-all-equal;
- bound by the needed laws alone;
- with a birth among those laws.

How often depends on which distinction is taken, from 3% to 28% of funded starts by round 6. Most often the carrier is
the advisor's five-knot stage, grown. No stage of the 23,572 read carries a two-layer candidate of either class. On every
stage, no two bound triples even share exactly one block with their other blocks apart.

| Form | Funded starts | (a) A triple with a birth needed | (b) A carrier bound alone, a birth in it | (b′) A carrier of births only | Every law of the stage needed | Two-layer candidates | Most holders |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MO, oldest, FLOOR0 | 966 | 32 (3.3%) | 32 (3.3%) | 0 | 1 | 0 | 23 |
| MN, newest, FLOOR0 | 935 | 243 (26.0%) | 243 (26.0%) | 196 (21.0%) | 2 | 0 | 8 |
| MC, by count, FLOOR0 | 966 | 73 (7.6%) | 73 (7.6%) | 13 (1.3%) | 3 | 0 | 23 |
| M1, oldest, FLOOR1 | 966 | 29 (3.0%) | 29 (3.0%) | 0 | 0 | 0 | 23 |
| N1, newest, FLOOR1 | 922 | 257 (27.9%) | 257 (27.9%) | 235 (25.5%) | 2 | 0 | 8 |

Shares are of funded starts (a birth at round 1). Each start counts once, when the event occurs on any read stage of its
first six rounds. The sample is 1,000 census starts at seed 20261202.

- **Every triple with a birth needed has a carrier.** Its needed laws alone bind it. Every needed law passed the
  record's knot test.
- **The fresh count does not matter.** A fresh distinction at every birth (FLOOR1) gives the same shares. Under the
  newest choice, 214 starts carry a carrier in both MN and N1, 29 only in MN and 43 only in N1. Zero-fresh births are not
  the ingredient.
- **The choice of distinction sets the rate.** Newest gives 26% to 28%, by count 8%, oldest 3%. Under the oldest choice,
  every carrier contains a start knot. Under the newest, most are made of births alone.
- **The carriers' shapes** (`out/carrier_kinds.json`, up to renaming).
  - The five-knot stage G5 is grown under every form. It is an open stage with one distinction held three times, which
    is the advisor's control. It appears on 31 (MO), 158 (MN), 51 (MC), 29 (M1) and 195 (N1) starts.
  - The commonest carrier under the newest choice is a six-law kind with two distinctions held three times (185 starts
    under MN, 220 under N1).
  - There are 4 to 50 kinds per form, of 4 to 14 laws.
- **A whole grown stage can be the carrier.** On census starts 568, 960 and 1567, from round 4 or 5, every law of the
  stage is needed: 8 to 11 knots on 11 to 14 distinctions.
- **When it first appears.** Under the newest choice the first carrier comes at round 3 (119 starts) or round 4 (72).
  Under the oldest choice it comes at rounds 1 to 3.
- **The advisor's bare chain** (f_{t−1}, f_{t−3}, f_t) binds strict majorities by itself from seven laws
  (`out/chain_probe.json`). But only 18 of the 6,908 carriers under MN are segments of it, none made of births alone
  (`out/chain_share.json`). The newest choice's carriers are not that one repeating pattern.

**Two layers.** No covering candidate, no Pasch candidate and no hit on any of 23,572 read stages. The cheap sign is
zero everywhere, and that alone excludes both classes (`sign_needed.py`, `out/sign_needed.json`, exhaustive):
- every set of crossing triples that binds the top contains two triples sharing exactly one block, the other four
  blocks apart;
- at most four crossing triples can avoid such a pair, and none of the 54 binding sets of four does;
- checked directly on every binding set of four to seven triples (54; 1,566; 27,702; 260,982).

The one screen that hit its node budget had sign zero, so it has no candidate either. The controls show the screen and
the exact check can see a hit: the 36-knot two-layer stage gives 16 covering candidates, each an exact hit with every
law needed.

**What was not read or run.**
- 452 stages over the 60-second reading limit (84, 123, 26, 103 and 116 by form).
- One screen that stopped at its node budget (MN).
- 39 MN starts and 50 N1 starts the 75-minute cut did not reach.
- Rounds past six.
- The other 6,075 census starts.
- The record's other outside-taking laws, reversed names, and other treatments of short members.

## Predictions (the advisor's, frozen)

| Prediction | Held? |
| --- | --- |
| (a) MO 2–8%, MN 15–32%, MC 2–20%, M1 0–1.5%, N1 10–27% | MO, MN, MC held; M1 (3.0%) and N1 (27.9%) above |
| (b) MO 1–7%, MN 10–28%, MC 1–18%, M1 at most 1%, N1 7–24% | MO, MN, MC held; M1 (3.0%) and N1 (27.9%) above |
| (b′) born carriers: MO at most 1%, MN 1–7%, MC at most 5%, M1 none, N1 1–6% | MO, MC, M1 held; MN (21.0%) and N1 (25.5%) far above |
| Every law of the stage needed: none | failed: 1, 2, 3, 0 and 2 starts |
| (c), (c′), (d): no two-layer candidate or hit | held under every form |
| N1 reproduces MN except zero-fresh joins | mostly: 214 shared, 29 and 43 not |

## Scaffolds tested

- **The choice of distinction** (oldest, newest, by count). The first layer survives all three, so its existence
  belongs to the law. Its rate changes, from 3% to 28%, so the rate belongs to the choice.
- **The fresh count** (FLOOR0, FLOOR1). Neither the layer nor its rate changes.
- **No second layer** survives all five forms. It holds on the sample and in six rounds.
- Expected to be replaced: the choice is a convention the model should not keep (A336). The census sample and the six
  rounds should give way to sampled starts under a named weighting at larger sizes.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower's first layer, grown by a law whose births take a shared distinction outside their parents | **made**: on 3% to 28% of funded census starts by round 6, carried by its needed laws alone, with a birth among them; most often as the five-knot stage |
| The tower's second layer, grown | **not made** on 23,572 read stages: no two bound triples share exactly one block with the rest apart, which every binding one layer up needs (checked exhaustively) |
| The tower on built stages | stands at every height (`TWO-STACK-20261130-001`) |

## Intuition (not evidence)

The smallest set of upper relations that binds the top uses four crossing triples on two readings of each upper block,
in the pattern 000, 011, 101, 110. Read on the two readings, those are the even words of length three: a parity check,
the classical even-weight code. Any two of its words agree in exactly one place. Every binding one layer up needs such
a pair: two first-layer triples meeting in one block (checked). The grown stages never meet that way. This repeats the chain-step finding that not-all-equal one layer up speaks parity (`CHAIN-STEP`, `why_eight.md`).
Cheapest test: build the four-triple pattern from four grown G5 carriers placed by hand, and read whether the top binds.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the outside-taking law | **Status:** STOP (one layer made; two layers screened out on the sample) | Five forms, 23,572 stages read |
| Local direction: the tower made by growth | Narrowed | Growth makes the first layer often, but its triples never interlock as a second layer needs |
| Long-term goal: G18 | Capability gained | Rival laws now differ by rate: outside takes 3% to 28%, rule Q 0, ordinary growth 0 |

**Next step:** Research directions.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Why grown bound triples never share exactly one block, which every second layer needs: a proof for carriers of the grown kinds, or a counterexample | 3/3 | 2/3 | Take the G5 carrier and the six-law kind; ask whether two strict bound triples on one stage can share exactly one block → proof or a built counterexample | Proposed |
| 2 | Longer growth under the newest choice: rounds 7 to 12 on the 243 starts that carry a first layer | 2/3 | 3/3 | Time a part, then run with the same screen → a candidate, or none with the sign still zero | Proposed |
| 3 | The four-triple parity pattern built from grown carriers placed by hand | 2/3 | 3/3 | Place four G5 carriers in the 000, 011, 101, 110 pattern → the top binds or not | Proposed |

**Corrections:** none.
**Goals:** G18 checkpoint row added.
**Assumptions:** A336 added before the run (the law as a scaffold). A335's history now records its test.
**Scaffolds:**
- The law's five forms (A336).
- The census sample and seed.
- Six rounds.
- The 60-second limits, the node budget and the 75-minute cut.
- The two two-layer classes.

**Advisor:** consulted before the freeze; its changes were adopted. Its ranges held for MO, MN and MC on (a) and (b). It
underestimated the controls and the carriers made of births alone. Its chain explanation does not fit the carriers
found.
