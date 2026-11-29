# The even-count bound: the law never reads short on patches whose counts off the selvage are even and at least six

Epic `EVEN-BOUND-20261129-001`, under G1 Space from a law, at the owner's go-ahead ("Yes let's do 1") on the kept-ruler
study's direction 1. A discovery root owned by the ruler study's scope (commits through
`commit_epic.py --id RULER-GROWN-20261128-001`). The proof ([proof.md](proof.md)), the design and the predictions are
frozen together before the checks run, after a review (section "Review before the freeze").

## Seen before the freeze

- **The proof** was written from the weave-heights proof. It was not checked against this study's computations except
  the two section-6 examples.
- **A search for the smallest examples used in the proof's section 6.** All patches to 12 knots with closings at any
  count of three or more were enumerated, and those with one distinction off the selvage were read by truth table. The
  smallest that read short:
  - a count of three at 4 knots (two steps);
  - four at 6 knots (three steps);
  - five at 7 knots (three steps);
  - seven at 10 knots (four steps);
  - none at nine within 12 knots.
- **Probes and timing,** outside the frozen readings:
  - 400 even patches to 11 knots and two grown patterns at seed 0, with no shortcut;
  - samples at 12 and 13 knots, and seeded patches at seeds 900,000 and up and 910,000 and up, read for timing only
    (their verdicts were not printed);
  - the probes' gates held except the controls, which need patches past the probe's sizes.
- **The pre-freeze reviewer's computations,** none on the frozen population:
  - 3,295 distinct even patches of 14 to 30 knots, read exactly, with no shortcut and every one faithful. 1,748 of them
    had two or more distinctions off the selvage, one at eight or more.
  - Hand-built patches with two to four distinctions at counts 8 to 12, and selvage distinctions of up to 11 knots: no
    shortcut.
  - Proposition 3 on 279,200 random sets of 698 even patches of 14 to 34 knots: no disagreement.
  - The lemmas' conclusions, with convex balls and the triangle condition, on 200 random even patches of 40 to 90 knots.
  - The growth rule outside the frozen settings: closing bias 0.3, seed 0; 0.6, seed 101; 0.9, seeds 101 and 102.
- **Earlier results this rests on:**
  - the weave-heights proof (refereed);
  - the kept-ruler study and its referee (every minimal four-step core used a cycle of fewer than six or of an odd
    count);
  - that study's pre-freeze ten-knot patch at a cycle of seven;
  - that study's reviewer's 25 growths with closings at 6, 8 and 10 only, which had no four-step shortcut.

Results follow in sections of their own; nothing above them changes except by a dated notice. The canonical K1–K3 test
is unchanged.

**Notice, 29 November 2026 (referee R1, [report](referee-R1/report.md); logged in `docs/CORRECTIONS.md`).** The frozen
text below stands as run, with these corrections to its prose:
- "Probes and timing, outside the frozen readings": they were pre-freeze probes, including inputs later covered by the
  exhaustive census.
- The growth for P3 "(its code and seeds)": it uses the free-growth study's proposal stream, selects closing biases 0.6
  and 0.9, extends its seeds 0–9 to 0–19, and keeps the cap of 80 knots or 400 refusals in a row.
- Gate (vi) samples 300 rows without replacement from the even and general lists joined, at eight knots and above.
- The four prior-work searches should end with `--exclude EVEN-BOUND-20261129-001`, since the study now finds itself.
- "The proof's lemmas, mechanically, on every patch read": the seven structural checks and faithfulness ran on the
  40,582 listed and seeded patches. The 40 grown ones were checked for shape, faithfulness and shortcuts.
- Review item 9: in this generality the height is on distinctions, each knot's equal pair shared or on the selvage.
  The same increments on even triangulations are Bodini and Rémila's, and the extension by minimum is Morales, Pak and
  Tassy's; Thurston treats regular-grid tilings. The binary projections and the residue-cycle criterion here have
  their own proof.

## The question

- **Where it comes from.**
  - The weave-heights proof shows that on patches of the endless six-regular weave every bond holding two
    distinctions has at least steps + 2 members.
  - The kept-ruler study (refereed) found that on its grown patterns every minimal core of every four-step witnessing
    bond uses a cycle of fewer than six or of an odd count. An even count above six occurred in such cores, never
    alone.
- **The question.** Does the bound hold on every patch whose distinctions off the selvage all hold an even count of six
  or more knots (an **even patch**, defined in the proof)?

## The proof in brief

On a disc, the weave-heights chain needs two things the six-regular case has, and each half of the condition supplies
one.
- **Evenness gives the classes** (Lemma C). A disc has three classes, one in each knot, exactly when its counts off the
  selvage are even: the literature's three-colouring of triangulations. With the classes come the forward orientation,
  the height reading of the states (Lemma 1) and the cyclic criterion for constrained sets (Proposition 3).
- **At least six gives the disc and the metric identity** (Lemmas A, B and 5). It excludes a closed pattern, makes the
  patch flag (by the literature's combinatorial Gauss–Bonnet theorem) and its pair graph bridged, which excludes level
  knots. Then D(x, y) + D(y, x) is exactly three times the steps (Lemma 6).
- The bound follows as before. Section 6 gives a patch at a cycle of four and one at a cycle of seven, each reading
  short, so neither half can be dropped.

## Words

- An **even patch** (the proof's setting): knots connected through shared pairs, each pair in at most two knots, one
  group of knots at each distinction, Euler count 1, and every distinction off the selvage at an even count of six or
  more. Its distinctions on the selvage may hold any count.
- A **closing** is a knot that turns a distinction on the selvage into one off it; the **count** is its number of knots.
- A **shortcut** (the glossary's word): a pair whose bond distance is below steps plus one, so a pair in a bond of at
  most steps + 1 members.
- A **general patch**: the same, but with closings at any count of three or more.
- A **wheel** (the literature's word): one distinction off the selvage with its k knots and nothing else.

## Population and readings

- **Every even patch from 2 to 13 knots** (38,862), up to relabelling.
  - Patches are built from one knot. Each new knot either puts a new distinction on a selvage pair or closes a selvage
    distinction at an even count of six or more. Every triangulated disc can be built so (the literature's
    shellability of discs). Every patch on the way is even, since a closed distinction already holds its final count.
  - Each patch is kept once by a canonical code: the least traversal over every knot and orientation.
  - Each is read by truth table over all its allowed states. For every pair two or more steps apart, its least bond
    of three to steps + 1 members is sought among all such sets. Pairs and single distinctions are covered by
    recording whether the patch is faithful (no frozen distinction, no tied pair, every constrained triple a knot).
- **A seeded sample of larger even patches,** new to that list.
  - A generator picks a selvage distinction and a target count of 6, 8, 10 or 12. It puts new knots on its selvage pairs
    until it can close it at the target, closes it, then moves to a co-knotted selvage distinction. About one step in
    seven instead adds a new distinction on a random selvage pair.
  - Seeds 1,000,000 to 1,001,999 with at most 18 distinctions, and 2,000,000 to 2,000,399 with at most 21.
  - Duplicates and patches already in the list are dropped, and the rest are read the same way.
- **The proof's lemmas, mechanically,** on every patch read:
  - flagness and no four pairwise co-knotted distinctions (B);
  - three classes (C);
  - no level knot (5);
  - the two cited bridged-graph facts it uses: every ball convex, and the triangle condition;
  - D + D = 3 steps (6);
  - faithfulness (Corollary 4 with B).

  **Proposition 3 set by set,** against the truth table: on every even patch from 3 to 9 knots for every set of up to
  six distinctions, and on 100 seeded patches (drawn with seed 13) for every set of up to five.
- **Grown even patterns.** The free-growth study's disc-rule growth (`GROW-COUNT-20261111-001`, its code and seeds), at
  closing biases 0.6 and 0.9, seeds 0–19. Any knot that would close a distinction at a count other than an even count
  of six or more is refused (a new scaffold entry). Every pair three and four steps apart is read exactly by the
  kept-ruler study's reader.
- **Controls and a map.**
  - Every general patch from 2 to 11 knots, read the same way and sorted by its counts off the selvage: all even and
    six or more; some under six; or some odd above six and none under six.
  - Wheels with k = 7, 8, 9, 10 or 11 knots. For any set of those knots, each gets a new knot on its pair that does
    not hold the closed distinction, counted up to rotation and reflection. Each is read exactly at two to four steps,
    its whole span.
- **Counts.** One vote per unordered pair per patch for shortcuts; one per patch for the lemma checks; one per set for
  the criterion.

## Prior work in the program

`python3 -B scripts/track.py objects "bond distance lower bound on triangulated discs with even degrees of six or more" --until 2026-11-30`

`python3 -B scripts/track.py objects "three-colourable patches height functions not-all-equal states" --until 2026-11-30`

`python3 -B scripts/track.py objects "weave heights theorem beyond the six-regular weave nonpositive curvature" --until 2026-11-30`

`python3 -B scripts/track.py objects "patches with distinctions at cycles of eight bond distance" --until 2026-11-30`

The relevant records:
- `WEAVE-HEIGHTS-20261118-001` (refereed): the six-regular case, and the chain extended here.
- `DOUBLE-MEET-20261118-001`: the cyclic criterion's sketch and unbonded pairs.
- `RIM-EXCESS-20261118-001`: bond distance above steps plus one at the selvage.
- `CUMULANT-DIST-20261118-001`: cumulant distance on knot trees.
- `KEPT-RULER-20261128-001` and `SHORT-CAUSE-20261128-001` (refereed): the counts at shortfalls.
- `GROW-COUNT-20261111-001`: the growth.

Also returned and not relevant: `KNOTS-ALONE-20261111-001`, `RULER-FLAT-20261111-001`, `FREE-READ-20261118-001` and
`BOND-METRIC-20261118-001` (closed weaves, free sets and the triangle inequality).

The literature, cited in the proof:
- the classification of surfaces, Schoenflies, the combinatorial Gauss–Bonnet theorem and shellability of discs;
- the three-colourability of triangulations with even counts (after Heawood);
- Thurston's height functions;
- bridged graphs (Chepoi), their convex balls (Soltan and Chepoi; Farber and Jamison) and the triangle condition
  (Chalopin, Chepoi, Hirai and Osajda);
- the systolic class (Januszkiewicz and Świątkowski);
- the height mapping of the triangular Ising antiferromagnet (Blöte and Hilhorst).

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) the patches with no distinction off the selvage number, by knots, the literature's 1, 1, 1, 3, 4, 12, 27, 82, 228, 733, 2282, 7528, 24834 (OEIS A000207);<br>(ii) the canonical code is unchanged by relabelling (300 patches);<br>(iii) every patch enumerated as even satisfies (a)–(e);<br>(iv) the controls: for each of the counts 3, 4, 5 and 7, a general patch with that one count off the selvage reads short;<br>(v) every grown pattern is an even patch, faithful at its end;<br>(vi) on faithful patches among 300 sampled, the truth table agrees with the kept-ruler reader at three and four steps, and some of the pairs compared read short;<br>(vii) every wheel read is faithful. | any gate fails |
| P1 | No even patch has a shortcut, at any count of steps: none from 2 to 13 knots, and none in the seeded sample. | one shortcut |
| P2 | On every even patch read (the list and the seeded sample), the lemmas hold: B, C, 5 with its two cited facts, 6, and faithfulness. Proposition 3 agrees with the truth table on every set checked. | one exception |
| P3 | No grown even pattern has a shortcut three or four steps apart. | one shortcut |
| P4 | Measured: general patches by their counts off the selvage, with and without shortcuts; the smallest single-count patch reading short at each count; the wheels by k, with the least step count of a shortcut. | — |

**Why P1–P3.** The proof says so. A gap in it could show, within these patches, as a failing lemma (P2) or a shortcut
(P1, P3).

**What each outcome would say.**
- P1 and P2 holding: the proof's lemmas and its conclusion hold on every patch read, beside the proof itself, which
  the referee checks. Lemmas A, 1 and 2 and Corollary 4 are checked only through their consequences.
- P1 failing: a counterexample, and the proof has a gap. P2 failing alone: a lemma's proof is wrong, though the bound
  may stand.
- P3 checks large grown patterns. P4 maps the counts that read short, and asks whether every odd count does (nine did
  not within 12 knots).

## Scaffolds

- **The bounds of the exhaustive reading:** 13 knots for even patches, 11 for general ones, and 9 knots with sets of
  up to six for the criterion.
- **The seeded generator:** its rules, targets, seeds and distinction caps; it favours long selvage runs and closed
  distinctions next to each other.
- **The growth rule for P3 (A324, a new scaffold entry):** the free-growth disc rule with closings only at even counts of six
  or more; its closing biases and seeds.
- **The wheel family:** new knots only on the wheel's knots, so pairs at most four steps apart.
- **The cited theorems on bridged graphs:** accepted from the literature as in the weave-heights proof, their primary
  texts not read here. Their two conclusions used are checked mechanically.

## Compute

Timed on samples, one thread:
- enumeration to 13 knots, 189 s;
- reading every even patch with the lemmas, about 1,500 s;
- the seeded sample, about 700 s;
- the criterion, about 60 s;
- general patches, about 2 minutes;
- wheels, seconds;
- 40 grown patterns, about 60 minutes.

Run with four worker processes under an 8 GiB cap: about 30 to 40 minutes, registered in `docs/LONG_RUNNING.md`.
Outputs: `gates.json`, `summary.json`, `patches.json.gz`, `wheels.json.gz` and `grown.json.gz`.

## Review before the freeze

The advisor was unavailable (claude-fable-5-2 not recognized, claude-fable-5-1 at its usage limit; logged). An
independent reviewer read the proof, the design and the code. It reasoned by hand and computed only outside the
frozen population (above). It found no Block: every lemma held under its checks, it found no counterexample to 30
knots, and the code is exact where it claims to be. Its findings, all adopted:
1. **Coverage.** The list to 13 knots holds no patch with two distinctions above six, and 92% of it has no
   distinction off the selvage. The seeded sample of larger patches, and Proposition 3 on 100 of them, were added.
2. **Pairs and ties.** The reader never tries sets of two, so faithfulness is now recorded for every patch, and the
   wording says which sets are searched.
3. **The cited bridged-graph facts** are now checked mechanically (convex balls and the triangle condition).
4. **Gate (vi)** now reports the faithful patches it keeps and the shortcuts among the pairs compared, and requires
   some.
5. **Lemma C's homotopy step** is written out: the dual graph, passing as a homomorphism to the permutations of the
   classes, and the use of (c).
6. **The two halves** split the work only on a disc. "At least six" also excludes a closed pattern, and a closed
   pattern with even counts and three classes exists (the literature's barycentric subdivision of its six-distinction
   projective plane). The proof and this README now say "on a disc".
7. **The README's claims** are narrowed to what the checks reach.
8. **Words.** "Edge" is replaced. "Wheel", "disc", "surface", "boundary", "simple closed curve" and "triangle condition"
   are marked as the literature's, "vertices" became "distinctions", and the six-regular case is named as the endless
   six-regular weave.
9. **Literature.** Lemma 1 and Proposition 3 in this generality are Thurston's height functions and extension
   criterion, now cited; the three-colouring is cited in the proof; Lemmas A to C are named as resting on known
   results.

## Results (run of 29 November 2026, 1,811 s with four workers, peak 244 MiB in the parent)

Run as frozen at `e6f490793` (unit `even-bound-run`).

**Gates: all seven hold.**
- (i) The patches with no distinction off the selvage number the literature's counts at every size from 1 to 13 knots.
- (ii) The canonical code is unchanged by relabelling (300 patches).
- (iii) Every patch enumerated as even satisfies (a)–(e).
- (iv) Each control count (3, 4, 5, 7) has a general patch with that one count off the selvage that reads short.
- (v) All 40 grown patterns are even patches, faithful at their end.
- (vi) 268 of 300 sampled patches are faithful. On them the truth table and the kept-ruler reader agree at all 8,434
  pairs compared, 16 of which read short.
- (vii) All 298 wheel patterns are faithful.

**P1 holds.** No even patch has a shortcut.
- The list: 38,862 patches from 2 to 13 knots. 368 have a distinction off the selvage above six, and 24,031 have a
  selvage distinction of six or more knots.
- The seeded sample: 1,720 distinct new patches of 16 to 23 knots. 862 have two or more distinctions off the selvage,
  one above six.
  - Their closed distinctions pooled: 1,049 at 6, 844 at 8, 591 at 10 and 383 at 12.
  - Pairs read: 112,708 two steps apart, 83,481 three, 24,505 four, 2,636 five and 93 six.

**P2 holds.** On all 38,862 listed and 1,720 seeded patches, every check passes:
- flagness and no four pairwise co-knotted distinctions (B);
- three classes (C);
- no level knot (5), with every ball convex and the triangle condition;
- D + D = 3 steps (6);
- faithfulness.

Proposition 3 agrees with the truth table on every set checked: 437,126 sets on the 376 even patches from 3 to 9 knots,
and 1,658,780 sets of up to five on 100 seeded patches.

**P3 holds.** None of the 40 grown even patterns has a shortcut, over 23,964 pairs three steps apart and 30,339 four.
None closed into the four-knot pattern, since a closing at three is refused. Their closed distinctions: 61 at 6, 7 at 8
and 3 at 10. Their largest selvage distinction holds 13 knots.

**P4, measured.**

| General patches from 2 to 11 knots, by their counts off the selvage | With a shortcut | Without |
| --- | --- | --- |
| All even and six or more | 0 | 3,599 |
| Some under six | 8,818 | 1,425 |
| Some odd above six, none under six | 6 | 72 |

- The smallest patch with one distinction off the selvage that reads short, by its count: three at 4 knots, four at 6,
  five at 7 and seven at 10, as found before the freeze.
- Wheels with new knots on the pairs of their knots that do not hold the closed distinction, by k: 7, 8 of 18
  configurations read short (at four steps); 8, none of 30; 9, none of 46; 10, none of 78; 11, none of 126.

What the results say:
- The bound holds on every even patch read, and every lemma of its proof holds there too.
- Among odd counts, only seven read short in the wheel family. Nine and eleven had no shortcut there, within its span
  of four steps; the referee found they also attain equality at every pair (R1).
