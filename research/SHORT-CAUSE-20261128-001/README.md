# What makes grown weaves read short at three steps?

Epic `SHORT-CAUSE-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Yes, let's do 1") on the
direction proposed after direction 1's first step (the law-or-history study's direction 1, three or more holders). A
discovery root owned by the ruler study's scope (commits through `commit_epic.py --id RULER-GROWN-20261128-001`).
Design and predictions frozen before the run, after a review (section "Review before the freeze").

Seen before the freeze:
- **On the archived population:** the smallest grown base of each rule (by distinctions present), read at two and
  three steps with code written for the look:
  - the shortcuts: none at two steps; at three, 52 of 113 pairs on the free base, 111 of 178 on the open base and 34
    of 456 on the disc base;
  - whether each shortcut's bond holds a pair in three knots: 33 of 52 on the free base, none on the other two;
  - the departures among the distinctions on each three-step pair's shortest routes. On the disc base 31 of the 34
    shortcuts had a distinction at a cycle of fewer than six there, against 156 of the 422 other pairs. On the open
    base the figures were 35 of 111 against 8 of 67;
  - on the disc base, the knots at each distinction of the shortcuts' bonds, whether it is on the selvage, and the
    patterns excluded.

  P1 is reported with and without that disc base.
- **Outside it:**
  - six fresh bases grown by the free-growth study's own code at seeds 50 and 51, closing bias 0.6 (the archive holds
    seeds 0–9), read in full by this code;
  - the pre-freeze reviewer's 63 fresh bases at seeds 60–79;
  - the reviewer's hand-built patterns.

No core of the archived population had been extracted. Results follow in sections of their own; nothing above them
changes except by a dated notice. The canonical K1–K3 test is unchanged.

**Notice, 28 November 2026 (referee R1, [report](referee-R1/report.md); logged in `docs/CORRECTIONS.md`).** The frozen
text below stands as run, with these corrections to its prose:
- "On its grown bases ... some pairs are shortcuts ... under every rule": the earlier reading (`OVERLAP-READ-20261111-001`)
  read 26 free-rule bases; this archive supplies the evidence on open and disc.
- Words: under the free rule a group of knots at a distinction can also branch, and a closed group at a split
  distinction counts as a cycle of fewer than six only in its own group.
- Item 2 holds for a core of a bond witnessing the shortfall. A different, longer bond through the same pair can have
  its core in a patch (free base, bias 0.3, seed 1, pair {5, 7}).
- "What this adds": a necessary core feature on disc and a measured comparison on free and open.
- "The rule keeps the Euler count at 1": all 24 disc bases read have Euler count 1 and one selvage.
- "Only the comparison with the null speaks to cause there": the null measures how often the same readings occur in
  the sampled comparison cores. It does not speak to cause.
- **Block.** "A growth that reads its steps beyond two would then have to keep cycles of six" is withdrawn. A short
  cycle can coexist with exact bond distance: the referee's seven knots 012, 023, 034, 045, 015, 126, 167 grow
  faithfully under the disc rule with no shortcut, and end with a cycle of five at distinction 0.
- Prior work: the declared search also returns `REREAD-BIRTHS-AND-MIXED-LAWS-20261123-001`,
  `KNOTS-WITHIN-REACH-20261125-001` and `IDLE-PHASE-AND-TREE-CLOSURE-20261121-001`. They study growth with mixed
  laws, counts within reach and closure on trees, not shortcuts on grown bases.

## The question

- **The finding to explain.** The free-growth study (`GROW-COUNT-20261111-001`) grew knot patterns of three-place
  knots one knot at a time, keeping each knot only while the not-all-equal law read the pattern faithfully, under three
  rules:
  - free;
  - open: at most two knots on a pair;
  - disc: also the knots at every distinction in one cycle or one path (the record's name for the rule).

  On its grown bases the not-all-equal bond distance between distinctions two steps apart is steps plus one at every
  pair read. At three steps some pairs are **shortcuts** (bond distance below steps plus one; `OVERLAP-READ-20261111-001`:
  52 of 291), under every rule.
- **The question.** What in a grown base makes a three-step pair a shortcut?

## Words

The knots at a distinction fall into one or more groups joined through shared pairs, each a cycle (each knot sharing
a pair with the next, closing) or a path. A distinction is:
- **on the selvage** (the glossary's word) when its knots form one path;
- **at a cycle of fewer than six, six, or more than six** knots when they form one cycle. These are the literature's
  positive, zero and negative curvature, named here once;
- **split** when its knots fall into two or more groups (the free-growth study's pinched link).

A **pair in three knots** is a pair of distinctions in three or more knots. A **triple with no knot** is three
pairwise co-knotted distinctions that hold no knot (not the glossary's hollow triple). An **unfilled cycle** of a base
is a cycle of its co-knotted pairs that is no sum, over GF(2), of its knots' cycles (the glossary's word, here for
bases that need not be two-fold).

## Argued by hand (each checked in the run)

1. **The weave-heights theorem (prior work).** Take a patch (the glossary's word) of the endless six-regular weave: a
   finite set of the weave's knots meeting through shared pairs, with no split distinction and Euler count 1 (the
   proof's disc). On it, every bond holding two distinctions has at least steps + 2 members, with steps counted in the
   patch (`WEAVE-HEIGHTS-20261118-001`, Theorem 7).
2. **A core passes the bond on (hand).** Let F be a bond of a base, and K a set of the base's knots that already
   excludes a pattern of F (a **core** when minimal).
   - F lies among K's distinctions. If some f were outside them, K would exclude the pattern restricted to F∖{f},
     against K2 in the base.
   - F is a bond of every set R of the base's knots holding K: it is constrained in R, every proper subset of F is free
     in the base and so in R, and R has states.
   - If R is a patch of the endless six-regular weave, item 1 gives |F| ≥ d_R(x, y) + 2 ≥ d(x, y) + 2, since R's
     co-knotted pairs are among the base's.

   So no set of the base's knots that holds a shortcut's core is such a patch, and some departure from the endless
   six-regular weave sits at every shortcut's core. Gate (iii) tests every set between the core and the base's knots
   on the core's distinctions.
3. **No shortcut at two steps (hand).** Every archived base is faithful at its end: no ties, and every constrained
   triple is a knot. A two-step shortcut needs a bond of three, which is then a knot, and its pair would be one step
   apart. So at three steps a shortcut is exactly a pair in a bond of four. Gate (iv) checks this.

## Population and readings

- **Bases.** The free-growth study's 90 bases grown under not-all-equal (three rules × closing bias 0.3, 0.6, 0.9 ×
  seeds 0–9). The 23 closed patterns of four knots hold no pair two or three steps apart and are left out, which leaves
  67: free 26, open 17, disc 24, each of 80 knots and 35 to 82 distinctions. One vote per unordered pair of
  distinctions per base.
- **Shortcuts.** At every pair two and three steps apart, the least bond holding both with at most steps + 1
  distinctions is sought exactly.
  - Candidates are tried in a fixed order.
  - A pool of 400 sampled states per base only witnesses that a pattern extends; every exclusion is proved by
    satisfiability.
  - K2 is checked on every subset.
- **Cores.**
  - For each shortcut, the first excluded pattern of its first bond (by candidate order) is fixed, and a minimal set of
    knots excluding it is found by deletion, in the knots' order and in reverse.
  - At the disc rule's shortcuts, every bond of four through the pair is read this way (P1's scope).
- **What a core uses.**
  - two or more of its knots at a distinction at a cycle of fewer than six;
  - its knots in two groups of a split distinction;
  - three of its knots on one pair;
  - its pairs holding all three pairs of a triple with no knot;
  - a cycle of its pairs that is an unfilled cycle of the base.

  What is present among its distinctions is also recorded: the distinctions' kinds, with several labels a distinction
  where they apply, and triples with no knot.
- **The null.** Per base, up to 30 three-step pairs that are not shortcuts, drawn with seed 1000 + the base's seed. For
  each, its first bond of five among the distinctions within two steps of either member, with a core found and read the
  same way.

## Prior work in the program

`python3 -B scripts/track.py objects "growth distinctions three or more holders knots sharing a distinction" --until 2026-11-29`, with three narrower searches (grown overlapping bases; weave growth; faithfully grown bases read).
- `GROW-COUNT-20261111-001`: the growth and its 180 archived runs.
- `OVERLAP-READ-20261111-001`: the two- and three-step reading of the grown bases (767 of 767; 239 and 52).
- `WEAVE-HEIGHTS-20261118-001`: Theorem 7 on patches of the endless six-regular weave.
- `RIM-EXCESS-20261118-001`: on patches, bond distance exceeds steps plus one only at facing selvage pairs.
- `RULER-20261111-001`, `RULER-FLAT-20261111-001`, `LONG-LOOP-20261111-001`: the ruler on the endless and closed
  weaves, with shortcuts around unfilled cycles below a third of the margin.
- `BOND-BALLS-20261111-001`, `FOLD-20261112-001`: shortcuts on periodic bases with overlap.

What this adds: the cause, base by base, of every three-step shortcut on the grown bases.

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) on the smallest archived base of each rule (by distinctions present), the pooled reader's shortcuts at two and three steps equal those of plain enumeration by satisfiability;<br>(ii) every core excludes its pattern and is minimal;<br>(iii) no set of knots between a shortcut's core and the base's knots on its distinctions is a patch of the endless six-regular weave (item 2), every such set enumerated up to a gap of 12 knots and only the largest beyond (the null's cores are the test's positive control);<br>(iv) no shortcut at two steps (item 3). | any gate fails |
| P1 | On the disc rule's bases, every core of every bond of four through a three-step shortcut (both deletion orders) uses a cycle of fewer than six: two or more of its knots at one such distinction. | one such core |
| P2 | Measured, by rule: shortcut cores (first bond, first order) and null cores, the share using each defect and using any; what is present among their distinctions; core sizes; whether the two orders agree. | — |

**Why P1.** It is a judgment.
- On the disc rule a base is two-fold where it is grown, so its departures from the endless six-regular weave are
  cycles of fewer or more than six and paths of six or more. The record says that free growth leaves the count of six
  to the law (`GROW-COUNT-20261111-001`).
- More knots around a distinction should lengthen bonds, not shorten them.
- The rule keeps the Euler count at 1, so a disc base has no unfilled cycle.
- On fresh disc bases every shortcut core used a cycle of fewer than six: 34 cores of 17 bonds here, and the reviewer's
  198 of 198 against 144 of 2,138 null cores (6.7%). The reviewer's hand-built cycles of four and five knots made
  shortcuts at every core. Cycles of seven and eight made none, nor did paths, nor a weave of cycles of six closed
  around one unfilled cycle (the literature's flat cylinder).
- The failure to look for first: a cycle of fewer than six just outside the core, with the core using its triple with
  no knot (the reviewer's three-knot cycle).

**P2 is measured, not predicted.** Under the free and open rules nearly every set of distinctions holds a split
distinction, a pair in three knots or a triple with no knot. Only the comparison with the null speaks to cause there.

**What each outcome would say.** If P1 holds, a disc-grown base reads short at three steps only where a core takes
two knots of a cycle of fewer than six, the departure that free growth leaves. A growth that reads its steps beyond
two would then have to keep cycles of six. If P1 fails, a disc base can read short through a cycle of fewer than six that
its core does not use, or through some other departure.

## Scaffolds

- **The population.** The free-growth study's archive: its rules, closing biases, seeds and 80-knot cap.
- **The core reading** (A322, a new scaffold entry):
  - the first excluded pattern (the others are its complement for all but 3 of 934 bonds on the reviewer's fresh bases);
  - the first bond by candidate order, at the free and open rules (the disc rule reads every bond);
  - the two deletion orders.
- **The null.** Thirty non-shortcut pairs per base, a stated seed, and bonds sought among distinctions within two steps.
- **Gate (iii)'s cap.** Every set between, up to a gap of 12 knots, and only the largest beyond.

## Compute

The six fresh bases took 5 to 10 s each to read. Gate (i)'s plain enumeration on the smallest of each rule took most
of the 187 s in all, at a peak of 22 MiB. Every one of the 67 archived bases holds 80 knots, like the fresh ones. The
whole run is estimated at 10 to 20 minutes, under a 4 GiB cap with one thread, and is registered in
`docs/LONG_RUNNING.md`. Outputs: `gates.json`, `summary.json`, `bases.json`, `rows.jsonl.gz` and `null.jsonl.gz`.

## Review before the freeze

The advisor was unavailable (the Fable usage limit; logged). An independent reviewer read the design and the code,
reasoned by hand, and computed only outside the archived population. It grew 63 fresh bases at seeds 60–79 and built
patterns by hand. Its findings and what changed:

1. **Blocking: the draft's P1 (no two-step shortcut) could not fail.** A three-member bond of a faithful base is a knot.
   It is now item 3 and gate (iv).
2. **Blocking: the draft's P2 was near-vacuous under the free and open rules.**
   - The draft's P2: every shortcut core holds a cycle of fewer than six, a split distinction, a pair in three knots
     or a triple with no knot among its distinctions.
   - Null cores hold one too (free 447 of 447, open 434 of 443).
   - It is now measured against a declared null, and reads what a core uses, not what is present.
3. **Should fix, adopted.**
   - P1 is sharpened from "holds a cycle of fewer than six" to "uses one" (198 of 198 against 6.7% null on fresh disc
     bases). Its premise is measured rather than assumed, and the draft's unfilled cycle is dropped from it, since
     disc bases have Euler count 1.
   - P1 is reported with and without the archived disc base seen before the freeze.
   - The population is 67 bases: the 23 closed patterns of four knots are left out, and the census's distinction
     count is not used to rank bases.
   - Paths of six or more knots are labelled apart. A patch of the endless weave has at most five knots at a selvage
     distinction.
   - Distinctions carry several labels.
   - Gate (iii) enumerates every set of knots between the core and the base's knots on its distinctions, with the
     null's cores as a positive control.
   - The choice of bond is listed as a scaffold, and P1 reads every bond.
   - P1's score requires disc shortcuts, and the minimal flag re-checks the exclusion.
   - Words: the glossary's shortcut, selvage, patch, unfilled cycle and the endless six-regular weave; no new coined
     words; the code's output keys match.
4. **Notes adopted.** Item 2 now says why F lies among the core's distinctions, and why steps counted in a patch are
   at least the base's.

## Results (run of 28 November 2026, 602 s on one thread, peak 30 MiB)

Run as frozen at `dffa62ab0` (unit `short-cause-run`). Pair counts give one vote per unordered pair per base. P1 gives
one reading per pair, bond and order, and P2 one per retained pair (R1). 5,856 core readings were taken: free 2,916 and
open 1,838 (two per shortcut, first bond), disc 1,102 (two per bond occurrence, every bond; 551 occurrences of 461
distinct bonds, 340 distinct core sets).

**Gates: all four hold.**
- (i) On the smallest base of each rule (free, closing bias 0.9, seed 2; open, 0.9, seed 3; disc, 0.9, seed 9), plain
  enumeration and the pooled reader agree:
  - two steps: no shortcut among 350, 413 and 312 pairs;
  - three steps: 52 of 113, 111 of 178 and 34 of 456.
- (ii) Every one of the 5,856 cores excludes its pattern and is minimal.
- (iii) No set of knots between a shortcut's core and the base's knots on its distinctions is a patch of the endless
  six-regular weave. 274 cores had a gap above the cap, and only the largest set was tested for them (free 93, open
  156, disc 25). Positive control: 300 of the 2,007 null cores have a set between that is such a patch.
- (iv) No shortcut at two steps on any of the 67 bases (31,732 pairs).

**P1 holds.** On the disc rule's 24 bases, every core of every one of the 551 bonds of four through the 194 three-step
shortcuts uses a cycle of fewer than six: 1,102 of 1,102, both deletion orders. Without the base seen before the freeze
(34 shortcuts, 145 bonds, 290 cores), 812 of 812.

**P2, measured.** First bond, first order. One null core per sampled pair for which the five-member bond search
succeeded (2,007 of 2,010; R1). Each entry is shortcut cores / null cores.

| | free | open | disc |
| --- | --- | --- | --- |
| Bases; three-step pairs; shortcuts | 26; 16,662; 1,458 | 17; 11,096; 919 | 24; 14,147; 194 |
| Null cores | 779 | 510 | 718 |
| Uses a cycle of fewer than six | 15 / 5 | 177 / 39 (175 / 38 read in the core's own group, R1) | 194 / 119 |
| Uses a split distinction | 1,244 / 415 | 909 / 380 | 0 / 0 |
| Uses a pair in three knots | 120 / 14 | 0 / 0 | 0 / 0 |
| Uses a triple with no knot | 1,161 / 270 | 877 / 211 | 0 / 0 |
| Goes around an unfilled cycle | 1,309 / 326 | 917 / 236 | 0 / 0 |
| Uses any of the five | 1,316 / 440 | 919 / 383 | 194 / 119 |
| A cycle of fewer than six present among its distinctions | 22 / 8 | 345 / 99 | 194 / 330 |
| Core knots, median (largest) | 7 (25) | 9 (31) | 5 (20) |
| The two orders' cores use the same departures | 1,301 | 841 (843 with the corrected label) | 194 |

What P2 says:
- On the disc rule a cycle of fewer than six is necessary at every shortcut core read, but not sufficient: 119 of the
  718 null cores use one too.
- Under the reported weighting, all five shares are higher for shortcut cores on free, and four on open (three knots
  on one pair cannot occur on open). No one of them separates the two samples. The five together are used by 90% of
  free shortcut cores against 56% of null cores, and by 100% of open ones against 75%. The comparison is descriptive:
  bond sizes, core sizes and base weightings differ, and reweighting the free null by each base's share of shortcut
  pairs reverses the short-cycle comparison (1.03% against 1.29%; R1).
- On the free rule 142 shortcut cores use none of the five as frozen.

## After the run (not frozen)

`posthoc.py` writes `posthoc.json`. It rebuilt the null cores from their stored bonds, and at 2,007 of 2,007 they give
the run's stored readings. The readings below were chosen after the results were seen.

- **The 142 free cores.** Each takes two knots on a cycle of fewer than six knots around a distinction where the base
  also has a pair in three knots. The frozen label read cycles only at distinctions without such branching, so it
  missed these. Each of the 142 also holds all three pairs of a knot of the base without holding that knot.
- **A departure of the base at every shortcut core.** Cycles are now read around a distinction whether or not it
  branches. Every one of the 5,856 shortcut cores uses at least one of three departures of the base:
  - two of its knots on a cycle of fewer than six knots around one distinction;
  - a triple with no knot;
  - an unfilled cycle.

  Every core read also used one of the three, so none rested on split distinctions or pairs in three knots alone.
  Null cores use one of the three at 376 of 779 (free), 236 of 510 (open) and 119 of 718 (disc).

  | Two knots on a cycle of fewer than six around a distinction | free | open | disc |
  | --- | --- | --- | --- |
  | Shortcut cores, every core read | 1,736 of 2,916 | 368 of 1,838 | 1,102 of 1,102 |
  | Null cores | 248 of 779 | 38 of 510 | 119 of 718 |
- **A base knot's pairs without the knot.** Cores holding all three pairs of a knot of the base without it, shortcut /
  null (first bond, first order): free 1,293 / 362, open 751 / 199, disc 194 / 182. On the disc rule, 1,100 of the
  1,102 cores of every bond hold one.
- **Disc bases.** The 5 disc bases with no three-step shortcut are exactly the 5 with no distinction at a cycle of
  fewer than six. All 19 that have one have shortcuts, from 2 to 34. The bases are mostly selvage: 34 to 82 of their 58
  to 82 distinctions are on it. Four of the five bases without a shortcut have no distinction off the selvage at all
  (closing bias 0.3, seeds 4, 7, 8 and 9). The fifth (0.6, seed 3) has one cycle of six and one of more than six. So
  the base-level match rests on one base with inside distinctions and none at a cycle of fewer than six.
