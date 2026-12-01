# Births that take a shared distinction outside their parents: what stands

`OUTSIDE-TAKE-20261201-001`. Frozen in commit 8a3277ce21. Results are in `out/run/`, counts in `out/summary.json`.

> **Referee R1: refuted (Block on one claim; the main results reproduce and the second-layer none is extended).**
> - **Block.** Not every triple with a birth needed is bound by its needed laws alone: 16 of 68,964 fail (1, 4, 11, 0, 0
>   by form). Every start with such a triple still has a qualifying carrier, so the shares stand.
> - **Shares, completed.** Reading the 452 timed-out stages and the 89 starts the cut did not reach gives 32, 245, 73,
>   29 and 261 of 966 funded starts per form (3.3%, 25.4%, 7.6%, 3.0%, 27.0%).
> - **Second layer, extended.** On the whole six-round sample no stage has two strict triples sharing exactly one block
>   with the rest apart. Of 3,208,272 pairs sharing exactly one whole block, every one also shares a distinction
>   between its other blocks. With arbitrary upper relations and every grouping of nine disjoint blocks drawn from
>   bound triples, an equal top word is always allowed.
> - **A grown sign outside the five forms.** Changing only the release rule, so a member keeps loose distinctions owed
>   to a cancelled group, gives one stage in 4,160 with ten such pairs (census entry 1297, round 6, by-count choice).
>   Two copies of the five-knot carrier placed by hand also share a block this way. So no argument from the carriers'
>   shape alone can exclude it.
> - Narrowings: the ration changes which starts grow a carrier; the treatment of short members also changes the rate;
>   the by-count choice still reads the names' order; the shapes are counted as sufficient subsets, and the six-law
>   kind leads on the completed panel; what the sign excludes is the crossing reading on free readings.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-01.

**Answer: yes to one layer, and no second layer on any stage read.** Under the recorded meeting rule, a birth may take
a shared distinction its parents do not hold. Growth then makes the tower's first layer from small census starts under
every form tested:
- three strict block majorities bound by exactly not-all-equal;
- bound by the needed laws alone;
- with a birth among those laws.

How often depends on which distinction is taken, from 3% to 28% of funded starts by round 6, and also on the fresh count
and on how short members make offshoots. Growth contains the five-knot control as a sufficient subset under every form.
No stage of the 23,572 read carries a two-layer candidate of either class. On every stage, no two bound triples even
share exactly one block with their other blocks apart.

| Form | Funded starts | (a) A triple with a birth needed | (b) A carrier bound alone, a birth in it | (b′) A carrier of births only | Every law of the stage needed | Two-layer candidates | Most holders |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MO, oldest, FLOOR0 | 966 | 32 (3.3%) | 32 (3.3%) | 0 | 1 | 0 | 23 |
| MN, newest, FLOOR0 | 935 | 243 (26.0%) | 243 (26.0%) | 196 (21.0%) | 2 | 0 | 8 |
| MC, by count, FLOOR0 | 966 | 73 (7.6%) | 73 (7.6%) | 13 (1.3%) | 3 | 0 | 23 |
| M1, oldest, FLOOR1 | 966 | 29 (3.0%) | 29 (3.0%) | 0 | 0 | 0 | 23 |
| N1, newest, FLOOR1 | 922 | 257 (27.9%) | 257 (27.9%) | 235 (25.5%) | 2 | 0 | 8 |

Shares are of funded starts (a birth at round 1). Each start counts once, when the event occurs on any read stage of its
first six rounds. The sample is 1,000 census starts at seed 20261202.

- **Every start with a birth-needed triple has a qualifying carrier.** Sixteen individual birth-needed triples fail
  the carrier test (corrected by the referee; this read "every triple with a birth needed has a carrier"). Every needed
  law passed the record's knot test.
- **Both rations make a first layer. The shares and the contributing starts differ.** On the referee's completed paired
  panel under the newest choice, 219 starts carry a carrier under both rations, 26 only with fresh distinctions as the
  arity needs and 42 only with one at every birth (corrected; this read "the fresh count does not matter").
- **The choice changes the rate at fixed treatment and ration.** Newest gives 26% to 28%, by count 8%, oldest 3%. How
  short members give rise to offshoots also changes it: with waiting instead, the referee finds 5, 18, 15, 0 and 7 per
  1,000. Under the oldest choice, every carrier contains a start knot. Under the newest, most are made of births alone.
- **Taking outside the parents is what makes the layer under these settings.** The referee's matched controls give
  zero strict triples when the parent-taking clause of rule Q replaces the meeting rule (28,561 stage records), or when
  a parent-held distinction is substituted for each outside take (24,839).
- **The carriers' shapes** (`out/carrier_kinds.json`, up to renaming; counted as sufficient subsets of the stage, at
  most 20 stored per stage).
  - Growth contains the five-knot control G5 as a sufficient subset under every form: an open stage with one
    distinction held three times. It appears on 31 (MO), 158 (MN), 51 (MC), 29 (M1) and 195 (N1) starts. It is never
    the whole grown stage.
  - A six-law kind with two distinctions held three times is as common: on the referee's completed panel it leads by
    occurrences (5,319 to 5,069), G5 by form/start pairs (466 to 441).
  - There are 4 to 52 kinds per form, of 4 to 14 laws.
- **A whole grown stage can be the carrier.** On census starts 568, 960 and 1567, from round 4 or 5, every law of the
  stage is needed: 8 to 11 knots on 11 to 14 distinctions; and on the eight-law stage grown in round two from census
  entry 5805 under the by-count choice.
- **When it first appears.** Under the newest choice rounds three and four account for 191 of 243 first carriers; all
  six rounds contribute. Under the oldest choice it comes at rounds 1 to 3.
- **The advisor's bare chain** (f_{t−1}, f_{t−3}, f_t) binds strict majorities by itself from seven laws
  (`out/chain_probe.json`; it misses at eight and nine laws and binds from ten on). But only 18 of 7,938 carriers on
  the newest-choice reads are segments of it, none made of births alone (`out/chain_share.json`, corrected count). The
  newest choice's carriers are not that one repeating pattern.

**Two layers.** No covering candidate, no Pasch candidate and no hit on any of 23,572 read stages. The cheap sign is
zero everywhere, and that alone excludes both classes (`sign_needed.py`, `out/sign_needed.json`, exhaustive):
- every set of crossing triples that binds the top contains two triples sharing exactly one block, the other four
  blocks apart;
- at most four crossing triples can avoid such a pair, and none of the 54 binding sets of four does;
- checked directly on every binding set of four to seven triples (54; 1,566; 27,702; 260,982).

This excludes a top forced by crossing strict not-all-equal triples on otherwise free readings, in either class or any
other: the referee counts 324 binding six-law families holding seven readings and 2,754 holding eight that contain no
binding four-law family, and zero sign excludes them too. The one screen that hit its node budget had sign zero, so it
has no candidate either. The controls show the screen and the exact check can see a hit: on the 36-knot two-layer
stage, the unfinished search returned 16 exact hits, each with every law needed.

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
| N1 reproduces MN except zero-fresh joins | partly: 219 shared, 26 and 42 not (the referee's paired panel); on 32 of the 42 the hits came after growth under the arity floor had stopped |

The 30 pilot starts per form and the positive controls were seen before the freeze; four pilot starts reappear in the
sample, and removing them changes no verdict (the referee). The controls establish sensitivity, not prediction credit.

## Scaffolds tested

- **The choice of distinction** (oldest, newest, by count). The first layer survives all three, so its existence
  belongs to the law under these settings. Its rate changes, from 3% to 28%, so the rate is a fact about the choice
  until a choice that follows from the model replaces it. The by-count choice still reads the order of the names
  (exchanging two shared names changes its positives from 73 to 61).
- **The fresh count** (FLOOR0, FLOOR1). The layer survives; the starts that grow it differ.
- **The treatment of short members** (the referee's test). With waiting instead of offshoots, the rate falls to 0 to
  1.8%; the layer is not removed in four of five forms.
- **The release rule** (the referee's test). Keeping owed loose distinctions instead of releasing them gives the only
  grown stage with two bound triples sharing exactly one block. So the second-layer none is about the registered
  release rule, not the meeting rule in general.
- **No second layer** survives all five registered forms. It holds on the sample and in six rounds.
- Expected to be replaced: the choice is a convention the model should not keep (A336). The census sample and the six
  rounds should give way to sampled starts under a named weighting at larger sizes.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower's first layer, grown by a law whose births take a shared distinction outside their parents | **made**: on 3% to 27% of funded census starts by round 6, on a carrier of needed laws that bind alone, with a birth among them; the five-knot control is contained in it under every form |
| The tower's second layer, grown | **not made** in the six-round sample under the registered forms: no two bound triples share exactly one block with the other four blocks apart, which every top forced by crossing triples on free readings needs (checked exhaustively); with arbitrary upper relations an equal top word is always allowed. One grown stage under a changed release rule has such pairs, but no third compatible triple |
| The tower on built stages | stands at every height (`TWO-STACK-20261130-001`) |

## Intuition (not evidence)

The smallest set of upper relations that binds the top uses four crossing triples on two readings of each upper block,
in the pattern 000, 011, 101, 110. Read on the two readings, those are the even words of length three: a parity check,
the classical even-weight code. Any two of its words agree in exactly one place. Every binding one layer up needs such
a pair: two first-layer triples meeting in one block (checked). The grown stages under the registered release rule
never meet that way: when two of their bound triples share a whole block, their other blocks also share a distinction.
This repeats the chain-step finding that not-all-equal one layer up speaks parity (`CHAIN-STEP`, `why_eight.md`).
Cheapest test: build the four-triple pattern from four grown G5 carriers placed by hand, and read whether the top binds.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the outside-taking law | **Status:** STOP (one layer made; two layers screened out on the sample) | Five forms, 23,572 stages read |
| Local direction: the tower made by growth | Narrowed | Growth makes the first layer often; under the registered release its triples never interlock as a second layer needs, and under the changed release they begin to (one stage) |
| Long-term goal: G18 | Capability gained | Rival laws now differ by rate: outside takes 3% to 28%, rule Q 0, ordinary growth 0 |

**Next step:** Research directions.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Why grown bound triples never share exactly one block, which every second layer needs: not the carriers' shape (the referee's built pair), so what in the release rule keeps the other blocks overlapping | 3/3 | 2/3 | Compare the release rule's held and released histories at census entry 1297 → the step that separates the other blocks | Proposed (coordinator's go-ahead) |
| 2 | Longer growth: rounds 7 to 12 on the starts that carry a first layer, and on the changed-release stage | 2/3 | 3/3 | Time a part, then run → a third compatible triple, or none | Proposed (background) |
| 3 | The four-triple parity pattern built from grown carriers placed by hand | 2/3 | 3/3 | Place four G5 carriers in the 000, 011, 101, 110 pattern → the top binds or not | Proposed |

**Corrections:** one Block and four Narrowings from referee R1 (`docs/CORRECTIONS.md`, 2026-12-01).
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
