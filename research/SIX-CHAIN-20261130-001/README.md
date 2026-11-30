# Every patch read faithfully to three steps, weighted equally: is six typical among the closed distinctions?

Epic `SIX-CHAIN-20261130-001`, under G1 Space from a law, at the owner's go-ahead ("Could you take on 1?") on direction
1 of the six-leads pilots (`SIX-LEADS-20261130-001`). A discovery root owned by the ruler study's scope (commits through
`commit_epic.py --id RULER-GROWN-20261128-001`). Design and predictions frozen before the run, after the advisor's and
an independent reviewer's reviews (section "Review before the freeze").

## Seen before the freeze

- **The exact listing** (`exact.py`, every patch up to 12 knots, once each up to relabelling; `exact_target.json`,
  `exact12.json.gz`).
  - At 12 knots, 11,754 patches are read faithfully to three steps. Swaps join them into three classes: one of 11,750
    patches, which holds both starts, and two that hold the other 4.
  - Under the chain's weighting there are 0.482 closed distinctions per patch, and 64% of patches hold none. Every one
    of the 7,528 listed patches with no closed distinction is in the class.
  - Four holds 0.665 of the closed distinctions, five 0.125 and six 0.140, with a mean count of 4.65.
  - Six's share was 0.111, 0.129, 0.130 and 0.140 at 9, 10, 11 and 12 knots.
  - The same patches weighted by the chain without its acceptance step give four 0.617, six 0.157 and 0.587 closed per
    patch. The weighting of one over the automorphisms gives four 0.669, six 0.137 and 0.473 closed per patch.
  - The chain's kernel is in detailed balance, in exact fractions, for every pair of these patches at every size up
    to 12 knots: 747,464 pairs at 12 knots, none out of balance.
- **Mixing pilots** (seeds outside the population; `pilots/`).
  - Mine: four chains of 20,000 steps at 24 knots and two of 10,000 at 36, half from each start. In their second
    halves:

    | Size | Four's share | Six's share | Closed per patch |
    | --- | --- | --- | --- |
    | 24 knots, pooled | 0.569 | 0.201 | 0.83 |
    | 36 knots, pooled | 0.57 | 0.199 | 1.26 |

    Per chain, six's share was 0.187, 0.201, 0.212 and 0.201 at 24 knots, and 0.220 and 0.183 at 36.
  - The reviewer's: 25,000 steps at 24 knots (seeds 52401 and 52402) and 12,000 at 36 (seed 53601). Six's share was
    0.190 and 0.222 at 24 knots and 0.150 at 36, and four's 0.616, 0.546 and 0.557.
  - Split R-hat was 1.00 at 24 knots across four chains. The autocorrelation lasted 1 to 3 samples (50 to 135
    steps). The weave start's closed distinctions at six were gone within 100 to 150 steps.
  - An earlier add-and-remove design (seeds 900–904) spent long stretches at one to three knots and was dropped.
- **The reviewer's checks** (outside the population).
  - The faster faithfulness test, the free-growth study's test and the truth table agreed on all 3,950 patches up to
    10 knots.
  - The exact transition matrix is symmetric at 7, 8 and 9 knots. It is not symmetric without the |Aut| factor.
  - A 60,000-step chain at 8 knots visited all 118 classes, with a total variation from uniform of 0.035, against
    0.140 for the weighting of one over the automorphisms.
  - 150 and 80 proposals at 24 and 36 knots were re-read by the old tests with no disagreement.
- **Timing** (outside the population). A step takes 5–6 ms at 12 knots, 17–23 ms at 24 and 36–56 ms at 36, the
  higher figures when several chains run together. A four-step reading takes 0.86 s at 36 knots.

Results follow in sections of their own; nothing above them changes except by a dated notice. The canonical K1–K3 test
is unchanged.

## The question

- **Where it comes from.**
  - The even-count study proved that the shortcut check accepts every patch whose closed distinctions all hold even
    counts of six or more. So whatever makes six typical must be a weighting.
  - Growth one knot at a time keeps closings at four, since every distinction passes four before six and refusals
    come late.
  - A growth that can also remove knots is not bound by that order. With the law's refusals as its only test it
    settles, in the long run, on every patch the law reads faithfully to three steps, weighted equally.
- **The question.** Under that weighting, how are the closed distinctions' counts spread at 24 and 36 knots? Up to 12
  knots six's share rose at every size. Does it keep rising, or settle well below four's?

## Words

- A **patch**, a **closed distinction**, a **selvage distinction** and a **shortcut** are as in the even-count and
  kept-ruler studies.
- **Faithful to d steps** (added to the glossary's Faithful entry, on the advisor's advice): the law reads the patch
  faithfully, and no two distinctions at most d steps apart are a shortcut. Faithful to two steps is plain faithful.
  This study's chains keep patches faithful to three steps (A323's check). The four-step check (A325) is read on
  samples. The code and its JSON call this property `admissible`, A3 and A34.
- **The weighting.** Every patch of n knots read faithfully to three steps gets the same weight, each counted once up
  to relabelling, within the class that swaps connect to the start. "Typical" here means most common under this
  weighting, one vote per closed distinction.
- **A swap** removes a knot whose removal leaves a patch, then adds one of the moves that extend a patch: a new
  distinction on a selvage pair, or a closing across a selvage distinction. These are the even-count study's moves,
  exactly the knots whose addition keeps a patch, since the Euler count must stay 1.
- **The chain** (the literature's Markov chain) proposes a swap uniformly: a removable knot, then a move of what is
  left. It accepts the new patch when the law reads it faithfully to three steps, with Metropolis–Hastings probability
  min(1, |Aut(new)| R(old) / (|Aut(old)| R(new))).
  - R is a patch's number of removable knots.
  - |Aut| is its number of relabellings onto itself that keep its knots (automorphisms).
- **The two starts.**
  - The weave start is a patch of the endless six-regular weave: 12, 24 or 36 knots, with 2, 6 or 10 closed
    distinctions, all at six.
  - The open start is n knots in a row, (i, i + 1, i + 2), with no closed distinction.
  - Both are faithful to every count of steps, by the even-count theorem.
- A closed distinction is **surrounded** when all its co-knotted distinctions are closed.

## Argued by hand (each checked in the run)

1. **The acceptance rule gives the weighting.**
   - For a patch C of n knots and D of n − 1, pairs (a move of D, a relabelling of D plus it onto C) match one to one
     with pairs (a removable knot of C, a relabelling of D onto C without it). So
     n_add(D → C) |Aut(C)| = n_rem(C → D) |Aut(D)|.
   - A swap C → D → C′ is proposed with chance n_rem(C → D) n_add(D → C′) / (R(C) A(D)), where A is the number of
     moves.
   - The reverse over the forward is then |Aut(C′)| R(C) / (|Aut(C)| R(C′)) for every D. So the rule gives detailed
     balance for the uniform weighting route by route.
   - A proposal of the same patch, literally or after relabelling, is a step from a class to itself. A new
     distinction's label is always unused.
   - Gates (iii) and (vi) check the identity and the kernel exactly.
2. **The faster faithfulness test is exact.**
   - Every patch has a state: patches are the literature's planar discs, so four classes with no two co-knotted
     distinctions alike, merged two and two, give one. The law's states are closed under flipping every distinction,
     so no distinction is ever frozen.
   - Faithfulness then needs no tied pair and every constrained triple a knot. Both are read on the kept-ruler
     reader's flip-closed pool. The solver is asked about every pattern the pool does not show.
   - Gate (i) checks it, and gate (vii) checks the chains' refusals.
3. **Everything recorded is a patch.** Removals are allowed only when they leave a patch, and the moves keep one.

## Population and readings

- **Sizes and chains.** n = 12, 24 and 36 knots, with 16 chains at each size, 8 from each start. Seeds are 1000n + i,
  i = 0 to 15.
  - Steps: 50,000 at 12 and 24 knots, and 30,000 at 36.
  - A sample is recorded every 50 steps, and the first half of each chain is discarded.
- **Each sample** records:
  - the closed distinctions by count, the distinctions, those on the selvage, and the surrounded distinctions by
    count;
  - |Aut|;
  - every 500 steps, the four-step check: how many four-step shortcuts the patch has;
  - every 2,000 steps, the patch itself.
- **Refusals.** Every 100th refusal of each kind is kept, with the refused patch, up to 10 per chain.
- **Counts.** One vote per closed distinction per sample. A size's shares are the mean of its 16 chains' own shares,
  each chain one unit, and their standard errors come from the spread of the chains (t at 15 degrees of freedom). The
  pooled counts are also given. The mean of chain ratios differs from the pooled ratio by well under 0.001 here.

## Prior work in the program

The search, with two more after it:

`python3 -B scripts/track.py objects "uniform weighting over admissible patches; reversible growth adding and removing knots" --until 2026-11-30`

The other two:
- "Markov chain sampling patches of knots at a fixed size; swap moves";
- "degree distribution of random patches weighted equally; closed counts typical six".

The relevant records:
- `SIX-LEADS-20261130-001`, the pilots: the exact uniform weighting up to 12 knots.
- `SIX-WEIGHT-20261129-001` (run, not yet scored), `KEPT-RULER-20261128-001` and `EVEN-BOUND-20261129-001`: the
  growth's weighting, the checks and the theorem.

Also returned and not relevant:
- `RIM-EXCESS-20261118-001` (bond excess at a weave patch's selvage);
- `WEIGHTINGS-20261119-001` (starts under seven weightings, read for their growth classes);
- `RANDOM-FATES-20261112-001` (what ends a growth);
- `QUIET-RETURNS-AND-SIGNAL-FRACTIONS-20261122-001`, `MEET-ADDED-20261118-001`, `MEET-ORDERS-20261118-001`,
  `MEET-TWIST-20261118-001`, `INFLUENCE-CONE-20261120-001`, `CUMULANT-DIST-20261118-001`,
  `SIBLING-ANNOUNCEMENTS-AND-RECEIVER-BIRTHS-20261121-001` and `LOCAL-EDIT-POLICIES-20261123-001`.

No record samples patches at a fixed size by a reversible chain, or weights such patches equally beyond the pilots'
listing.

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) the faster faithfulness test agrees with the free-growth study's on three kept patches from each chain's second half at each size (the listing's 3,950 patches up to 10 knots agreed before the freeze);<br>(ii) the automorphism code equals the even-count study's canonical code on every patch listed up to 10 knots, and its count equals a graph-matching count on every patch listed up to 7 knots;<br>(iii) n_add(D → C) \|Aut(C)\| = n_rem(C → D) \|Aut(D)\| for every pair of listed patches up to 10 knots;<br>(iv) at 12 knots, the chains' shares at four and at six and their closed distinctions per patch lie within three standard errors of the exact values of the class, and at least one differs by more than three from the chain without its acceptance step;<br>(v) every chain's final patch is a patch, read faithfully by the free-growth study's test, with no three-step shortcut by the short-cause study's reader;<br>(vi) the chain's kernel is in detailed balance, in exact fractions, for every pair of patches read faithfully to three steps at each size up to 12 knots;<br>(vii) every kept refusal at 24 and 36 knots is confirmed: those for faithfulness by the free-growth study's test, those at three steps by that test and the short-cause study's reader. | any gate fails |
| C | Convergence, the condition for scoring a size:<br>• the weave and open starts' estimates of the shares at four and at six, and of closed distinctions per patch, differ by less than three standard errors;<br>• split R-hat is at most 1.05 for the closed distinctions, the fours and the sixes per sample;<br>• each of these has at least 400 effective samples. | a size that fails it is reported as not converged and P1 is not scored there |
| P1 | Six's share levels off: its share at 36 knots differs from its share at 24 by less than 0.03. Scored three ways from the two sizes' standard errors (t at 15 degrees of freedom): **holds** when the 95% interval of the difference lies inside (−0.03, 0.03); **fails** when the difference is 0.03 or more either way; **inconclusive** otherwise. | the difference is at least 0.03 in either direction |
| P2 | Replication of the pilots, the study's answer: at 24 and at 36 knots, four is strictly the most common count of a closed distinction and six holds less than a third. | another count has at least as many as four, or six holds a third or more |
| P3 | Measured at each size: the shares of every count; the mean count; closed distinctions per patch and the share of patches with none; the closed share of distinctions; the surrounded distinctions by count; six's share at 36 knots against the exact 12-knot share; the share faithful to four steps and the counts among those; acceptance and refusals; mixing. | — |

**Why P1.** The pilots put six's share at 0.19–0.22 in six chains at 24 knots and at 0.15–0.22 in three at 36. The
closed distinctions per patch grow (0.48, 0.83 and 1.26 at 12, 24 and 36 knots), but most of them have co-knotted
distinctions on the selvage, where the shares need not change with size. The reviewer proposed the opposite reading:
the listing's rise from 9 to 12 knots comes from a six needing six knots, an effect that weakens with size. Under
that reading six keeps rising past 24 knots, which fails P1. The run resolves a difference of about 0.015.

**Why P2.** It is the pilots' answer to the study's question, replicated on the population, and it could hardly fail
given them. It is labelled as a replication.

**What each outcome would say.**
- **P1 holding with P2.** Under the law's own weighting at these sizes, six settles near a fifth of the closed
  distinctions and four near three fifths. Six is not typical under this weighting.
- **P1 failing upward.** Six still gains with size. Larger sizes, or a weighting by the size of the closed part,
  become the next test.
- **P1 failing downward.** Six's share falls after 24 knots. The listing's rise was a size effect that has already
  run out.
- **P2 failing.** The pilots misled; some count displaces four.

## Scaffolds

- **The weighting (A330, a new scaffold entry).** Uniform over the patches read faithfully to three steps, each once
  up to relabelling, within the class that swaps connect to the starts. Its challenge: weight each patch by its
  labelled copies, by the four-step check, or by a weight per closed distinction.
- **The swap chain (A331, a new scaffold entry).** Fixed sizes 12, 24 and 36, the two starts, the steps, the thinning
  and the discarded first half, and P1's margin of 0.03. Its challenge: other starts, longer chains, larger sizes, or
  add-and-remove moves with a weight per knot.
- **The checks:** faithfulness to three steps for the chain (A323), and the four-step check on samples (A325).
- **The pools:** 300 sampled states per reader, with their flips, as witnesses only.

## Compute

The 48 chains run in 20 worker processes, longest first, under a 12 GiB cap with RuntimeMaxSec 7200.

- **Time per chain.** At the slower, crowded timings, a chain at 12, 24 and 36 knots takes about 5, 18 and 28
  minutes, plus 1 minute of four-step readings at 36. That is about 850 chain-minutes, or 45 to 60 minutes of wall
  time.
- **After the chains.** The summary in the parent process reads gates (i), (v) and (vii): about 150, 48 and 320
  patches, a few minutes.
- **Outputs.** Each chain's result is appended to `results.jsonl` as it finishes, and a restart skips finished chains.
  The outputs are `results.json.gz`, `gates.json` and `summary.json`.

## Review before the freeze

The advisor (Fable 5.2) answered twice: on the design, and on the word for "admissible". An independent reviewer read
the design and code and computed outside the population. Their findings and what changed:

1. **Blocking (both): the draft P1, "four strictly first", could hardly fail.**
   - It is now P2, labelled a replication.
   - The new P1 asks whether six's share levels off between 24 and 36 knots. The reviewer proposed the opposite
     direction, "keeps rising"; the pilots point to a level share, and P1 fails under the reviewer's reading.
   - The draft P2, six at 36 knots against the exact 12-knot share, is now measured: it could not tell "keeps rising"
     from "rose once".
2. **Blocking (reviewer): the summary would have crashed on the regenerated target file.** It now reads the new keys,
   and gate (vi) is read into the gates.
3. **Gate (iv) had no power floor (advisor).** It now also requires the chains to differ from the chain without its
   acceptance step. Both found it blind to the |Aut| factor: only 408 of the 11,750 patches at 12 knots have a
   non-trivial automorphism. Gates (iii) and (vi) carry that check.
4. **The convergence condition tested only forgetting the start (both).** The starts' difference is gone within about
   150 steps. C now also requires split R-hat of at most 1.05 and 400 effective samples per quantity.
5. **No gate could see a wrong refusal (both).** Gate (vii) now re-reads kept refusals, faithfulness ones included,
   and gate (i) reads kept patches spread over the chains' second halves.
6. **Words.** "Admissible" clashes with the foundation's admissible base, so on the advisor's advice the README now
   says "read faithfully to three steps", and the glossary's Faithful entry defines it. "Strip" is now the open start,
   "rhombus" is gone, and "more room" is reworded.
7. **Compute (reviewer).** The first estimate was low, so the steps are cut to 50,000, 50,000 and 30,000. The
   autocorrelation of 1 to 3 samples leaves thousands of effective samples.
8. **Notes adopted.**
   - The provenance of the target file: `exact.py` now writes it, and was rerun before the freeze with the start's
     new name and no reliance on fork.
   - The stated premise that every patch has a state.
   - Which way the ratio in hand item 1 runs.
   - The mean of chain ratios against the pooled ratio.
   - A restart that skips a line cut short.
   - The surrounded distinctions and the closed share of distinctions in P3.
   - Hand items 1 and 2 were confirmed by both reviews, and the starts were found to share one class.

## Results (run of 30 November 2026, 5,737 s on 20 workers, peak 43 MiB in the parent)

Run as frozen at `5c1a788f2` (unit `six-chain-run`). All 48 chains and both gate tasks finished. The 24-knot chains
took 28 to 62 minutes each, slower than timed, under the machine's other load. Outputs: `results.json.gz`,
`gates.json` and `summary.json`.

**Gates: all seven hold.**
- (i) The faster faithfulness test agreed with the free-growth study's on 144 of 144 kept patches.
- (ii) The automorphism code agreed on 3,950 of 3,950 listed patches, and the count on 119 of 119.
- (iii) The identity held on 14,985 of 14,985 pairs.
- (iv) At 12 knots the chains are within three standard errors of the exact class values. Closed distinctions per
  patch differ from the chain without its acceptance step by 15.6 standard errors.

  | At 12 knots | Chains (mean, standard error) | Exact |
  | --- | --- | --- |
  | Four's share | 0.656 ± 0.010 | 0.665 |
  | Six's share | 0.151 ± 0.006 | 0.140 |
  | Closed distinctions per patch | 0.470 ± 0.007 | 0.482 |

- (v) Every final patch passed.
- (vi) The kernel balanced exactly at every size to 12 knots.
- (vii) 320 of 320 kept refusals were confirmed.

**Convergence: every size converged.** The weave and open starts agree within three standard errors on all three
quantities at every size. Split R-hat was at most 1.014, and the effective samples were at least 2,234 per quantity
per size.

| Knots | Four's share | Five's share | Six's share | Seven's share | Mean count | Closed per patch | Patches with none | Closed share of distinctions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12 | 0.656 ± 0.010 | 0.126 | 0.151 ± 0.006 | 0.044 | 4.66 | 0.470 | 64% | 0.035 |
| 24 | 0.581 ± 0.014 | 0.102 | 0.183 ± 0.008 | 0.075 | 4.95 | 0.876 | 44% | 0.035 |
| 36 | 0.531 ± 0.012 | 0.095 | 0.203 ± 0.006 | 0.096 | 5.14 | 1.259 | 30% | 0.034 |

Shares carrying a standard error are means over chains; the others are pooled.

**P1 is inconclusive.** Six's share rose from 0.183 at 24 knots to 0.203 at 36. The difference is 0.019, with a 95%
interval of −0.001 to 0.040: not inside (−0.03, 0.03), and not 0.03 or more.

**P2 holds** (replication). At 24 and at 36 knots four is strictly the most common count, and six holds less than a
third. The summary file records this check under P3's key, an inconsistency of naming only.

**P3, measured.**
- **Shares and mean count.** Four's share falls with size and six's and seven's rise; the mean count rises toward
  six.
- **Closed distinctions per patch.** They grow almost in proportion to size, so the closed distinctions stay about
  3.5% of all distinctions at every size. About 96.5% of the distinctions lie on the selvage.
- **Surrounded distinctions.** No closed distinction is surrounded at 12 or 24 knots, and one is at 36, a four.
- **Faithful to four steps.** 797 of 800, 781 of 800 and 454 of 480 sampled patches are.
  - The patches with a four-step shortcut hold sevens most of all: 3, 19 and 30 of their 7, 34 and 60 closed
    distinctions.
  - Among the patches faithful to four steps, seven's share halves: 0.062 to 0.037 at 24 knots and 0.091 to 0.046 at
    36. Six's share rises a little, 0.182 to 0.188 and 0.229 to 0.239.
  - These are the samples read at four steps, one in ten.
- **Six at 36 knots against 12.** Six's share at 36 knots, 0.203 ± 0.006, is above the exact 12-knot 0.140.
- **The run.** Acceptance was 64% to 70%. Patches with a non-trivial automorphism were 3.4% of samples at 12 knots and
  none at 24 or 36.
