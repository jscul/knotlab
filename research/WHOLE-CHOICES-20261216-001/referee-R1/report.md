# Independent referee report R1: WHOLE-CHOICES-20261216-001, foundations

**Verdict: upheld with fixes.**

The theorem of `counts.md` survives every check I made of the seven claims in the brief:

- claims 1 and 2 by exhaustion over 971 whole tables;
- claims 3 and 4 by exhaustive search over future records, with every relabelled rival included;
- claims 5 to 7 by recomputation;
- a step-by-step reading of the proof.

No check failed, and there is no Block.

Two summary sentences in `decision.md` state limit results without the divergence hypothesis their proofs need. `counts.md` and `review/foundation.md` do state that hypothesis. Without it, both sentences are false, and fixes 1 and 2 give an example for each. Fixes 3 to 7 are wording or presentation; fix 7 notes that the pooled-name criterion is always met at matched h.

## Fixes

**1. Narrowing (claim 6).** File `decision.md`, section "Foundations", fifth bullet.

Sentence to change:

> "With different h the infinite laws are singular."

Proposed wording:

> "When the reciprocal populations have divergent sum, the infinite laws with different h are singular. With a convergent sum they can share positive mass."

*Why.* `counts.md` proves singularity "under divergence". The sentence in `decision.md` drops that condition, and the claim fails without it.

The example uses two whole openings with ten names each and the identity matching:

- **S** is all mixed even words on names 1–6 times all mixed even words on names 7–10, with h = 4. It is reached from the m = 4, k = 2 seed by paying (1,2) issuing six, then the remaining opposed pair issuing four.
- **R** is exact weight three on names 1–6 times the same four-name factor, with h = 5. It is reached from the m = 8, k = 4 seed by paying (1,2) issuing four.

What makes the two laws overlap:

- No legal pair crosses from the common four to the other six, on either side.
- Every name is eligible on both sides.
- On every record inside the four and its descendants (checked to depth three), each inside pair has the same exact price on both sides. The chance that the next draw stays inside is also the same on both sides.

Now take q_j = 2^(j+3), a schedule with convergent reciprocal sum. The chance of paying only inside forever is the product of (1 − 6/N_j), which is at least 0.163 on each side. On that event the two laws are equal, so the laws are not singular. [`limits.py diffh`, `limits_quartet_diffh_sameh.json`]

**2. Narrowing (claim 5).** File `decision.md`, "Foundations", fourth bullet.

Sentence to change:

> "For matched h, the laws have positive overlap exactly when there is one pairing of all the opening names, with h opposite pairs and the rest equal, for which **all** orientations of the pairs are missing on both sides."

Proposed wording:

> "Under that condition, for matched h, the laws have positive overlap exactly when there is one pairing of all the opening names, with h opposite pairs and the rest equal, for which **all** orientations of the pairs are missing on both sides. Such a pairing gives positive overlap under any schedule; without the divergent sum the converse can fail."

*Why.* `counts.md` says "Conversely under divergence", and the review says "without divergence the paid sufficiency direction still holds". The bullet drops the condition.

The example uses ten names and the identity matching:

- **S** is the opposed pair (1,2) times exact weight two on names 3–6 times all mixed even words on names 7–10. Its h is 5, and it is reached from the m = 4, k = 2 seed by three payments, each issuing four.
- **R** is S with names 2 and 3 exchanged.

An exhaustive search of all 945 pairings finds no common pair product. Even so, the common-four argument of fix 1 gives the two laws a common part of mass at least 0.163 under q_j = 2^(j+3). [`limits.py sameh`]

The advisor proposed a smaller version, which I checked. Take the review's second eight-name cut, opposed (3,4) × opposed (7,8) × weight two on 9–12 (h = 4), against itself with names 4 and 7 exchanged. There is no common pair product, no pair crosses the common quartet, and the inside prices are equal on every inside record to depth three. The shared mass is at least the product of (1 − 4/N_j), which is at least 0.26.

**3. Not a block (claim 6).** File `decision.md`, "Foundations", fifth bullet.

Sentence to change:

> "Exact weight four on eight names can still have every finite payment record accepted by weights two, four or six."

Proposed wording:

> "Exact weight four on eight names can still have every finite payment record accepted by the seed that misses weights two, four and six."

**4. Not a block (claim 2).** File `decision.md`, "Foundations", first bullet.

Sentence to change:

> "Two names can meet just when two of the original minimum words differ on that pair alone."

Proposed wording:

> "Two names can meet just when two of these minimum words differ on that pair alone."

*Why.* "Original" reads as the seed's words. The statement proved, and checked here on 971 tables, is about the current table's words of weight h.

**5. Not a block (claim 4, presentation).** File `counts.md`, section "What a future payment can force". The merger bound rests on three facts that the proof carries from other records:

- (a) "Every viable piece admits zero privately";
- (b) every piece with both private signs has a changeable name;
- (c) every internal offered partner of a changeable name is changeable.

Proposed addition, after "This uses complete parts only in the auxiliary system.":

> "These three facts are carried from the cited records. The bound below is attained with equality, for example on the exact-balance six after paying (1,2), two names of its issue, two names of the next issue and then (3,4): at fourteen names, d = 4 > h = 3 and the merger chance is exactly 2/14."

*Why.* The bound is attained with equality at some states, so it has no slack there. I tested (a), (b) and (c) only finitely, and found no failure. I give a partial direct argument for (a) under claim 4 below.

**6. Not a block (claim 3).** File `counts.md`, section "What a future payment can force".

Sentence to change:

> "An odd-sized piece has both signs by complementing its input and all private letters."

Proposed wording:

> "An odd-sized piece has both signs or neither, by complementing its input and all private letters; on a viable tape it has both."

*Why.* Complementing exchanges the two signs, so it gives both signs or none. I checked this on every reached piece. The advisor raised the point.

**7. Not a block (claim 5, pooled names).** File `counts.md`, section "A paid test for a common matching".

Sentences to change:

> "Pooled overlap under divergence occurs precisely when a common pair product exists for some fixed initial bijection. Without one all rivals have refused by that same cut, and its observable refusal event separates the laws."

Proposed wording:

> "Pooled overlap occurs precisely when a common pair product exists for some fixed initial bijection. At matched h one always exists, since each table contains a pair product with h opposite pairs and a renaming carries one onto the other; so with pooled opening names the matched-h laws always overlap."

*Why.* By the paragraph that opens the same section, every missing word lies in a pair product with h opposite pairs. Two such products differ only by a renaming. So the "without one" branch is empty. I checked this on every pair of whole openings with six and eight names: in all 53 pairs of representatives, some relabelling shares a common pair product (`extras.py advisor`). The advisor raised the point. The `decision.md` sentence "If old names are pooled there can be one consistent initial renaming" is correct, but readers should know that pooling at matched h never separates the laws.

## What I checked, and how

All code is my own, written from the definitions in `counts.md`. I import none of the authors' modules, and every probability is an exact rational.

- A table is the set of missing words.
- A payment applies the rule: (s, y) is missing exactly when y is mixed and (s, p) was missing for both payer fillings p of parity 1 + parity(y).
- The brief's statement of the law agrees with `counts.md`, `principle.md` and `check_counts.py`.

### Claims 1 and 2: exhaustive

**Search.** `exhaust12.py` takes the seeds m = 4, 6, 8 and 10 with every k. It follows every legal sequence of payments up to 14 living names. Issue sizes are 4 or 6, chosen freely at each step, so they change between payments. That is depth 5 from m = 4, depth 4 from m = 6, depth 3 from m = 8 and depth 2 from m = 10.

**Symmetry.** The search uses one rigorous symmetry. A transposition of two unpaid seed names, or of two unpaid names of one issue, is an automorphism of the current table. So I pay one representative pair per pair of such classes, and expand identical tables once.

**Result: 971 distinct tables.** Every one of them passes all six checks:

- the least missing weight is k + r;
- the stated decoder, fed only the weight-h words with their places, returns the table exactly (402,165 retained partitions in all);
- the pairs that can pay are exactly those on which two weight-h words differ alone;
- every name has a partner;
- the table is invariant under complementing all letters;
- one-letter erasures are full.

**Decoder pruning.** The decoder enumeration prunes with two conditions that every retained partition must satisfy. On all 207 tables up to 12 names, its retained counts equal those of an unpruned run.

**The authors' own receipt.** All 81 entries of `counts.json` recompute with no mismatch. Its totals match `controls.md`: 75 states, 4,426 pairs, 6 refusals, 38,305 partitions, 148,208 lock settings, 54,196 live, 5,232 unique and 528 retained.

**The review's ten-name checks reproduce exactly.**

- At k = 1: minimum three, with 210 and 224 minimum words, and all 120 pairs offered with opposite minimum witnesses.
- At k = 5: the old-plus-fresh pair is refused. The fresh pair gives minimum seven, 3,360 minimum words and 56 offers.

**Inclusions.** For all relabelled whole tables with six or eight names and equal h (376,814 ordered pairs), the minimum words of S lie among those of R exactly when S lies in R.

### The column statements: exhaustive on every partition

`cells.py` runs over every whole table with 6, 8 and 10 names (5, 12 and 34 tables). It takes every set partition and every setting of zero locks on even cells. At ten names that is 3,943,150 partitions, 20,777,774 lock settings and 2,707,419 live settings. Every live setting passes:

- every viable list has at least h ones;
- every viable product has a least number of zeros of at least h;
- d ≥ h;
- d = h gives exactly one viable list, all ones (152,555 tests);
- d > h gives every viable list a viable partner differing on exactly two cells.

The authors checked up to eight names; this is one size past.

### Claim 3: exhaustive search for a counterexample

**Search.** `futures.py` starts from every whole opening on N names. The rivals are every relabelled table of every whole opening with the same N and h, whatever its history. Every rival receives the same record under the identity matching. The search follows every future record of legal payments of size four and stops a branch at the first d = h. Records are reduced by two symmetries that act on S and on the whole rival set at once:

- relabellings of opening names that fix S and the record;
- permutations of the unpaid names of one issue.

**How d is computed.** The private count uses the record alone. For each piece I run its own payments, starting from the table of all words of each sign on its opening names. A direct replay checks this incremental update at every fifth state.

**Coverage.**

| Openings | h | Depth | Rivals each | States | First stops | Rival survivals at the stop |
| --- | --- | --- | --- | --- | --- | --- |
| all 5 with six names | 1–3 | 5 | 0–15 | 8,598 | 951 | 6,020 |
| all 3 with eight names | 4 | 5 | 245 | 1,013 | 70 | 630 |
| 3 of 5 with eight names | 3 | 5 | 553 | 9,079 | 230 | 12,190 |
| the other 2 | 3 | 4 | 553 | 3,348 | (d = 3 not reachable by depth 4) | 0 |
| all 3 with eight names | 2 | 4 | 98 | 3,169 | (d = 2 not reachable by depth 4) | 0 |
| 2 of 3 with eight names | 4 | 6 | 245 | 4,532 | 378 | 3,402 |

At depth 6 for h = 4, the third opening (the exact-balance eight) was cut by the time limit and is **not run** at that depth; it passed at depth 5.

**Results.** Nothing failed at any state:

- The actual table of S, and of every surviving rival, equals the union over viable sign lists of the products of the private good sets. Each rival's own union is checked for every surviving rival at six names, and for up to five per state at eight names.
- d ≥ h, and d never increased along a record.
- No piece had sign one without sign zero, and every odd piece had both signs or neither.
- At d = h there was exactly one viable sign list, every piece had even size, and **every surviving rival had exactly the same present table**.
- Every rival that was ever equal to S had a common pair product with S. Equality also occurs before d = h, which matches "A particular rival can refuse or agree earlier".

**"d is read from the record alone."** This holds by construction: G_i depends only on the piece's own payments and sizes. The check above shows one set of G_i reproducing the table of S and of every surviving rival, so the same d serves every rival.

### Claim 4: the merger chance, exact at every reached state

At every state above with d > h, I computed the exact merger chance under the stated weighting and compared it with two bounds: 2/N, and 2ps/(N(p+s−1)) maximised over the pairs of pieces on which two viable lists differ alone. In every case:

- such a pair of pieces existed;
- every flexible piece had a changeable name;
- internal offered partners of changeable names were changeable;
- each changeable name of one piece could pay with each changeable name of the other;
- the exact chance was at least both bounds.

The lowest ratio of the exact chance to the bound is **exactly 1**, so both bounds are attained. Example: the exact-balance six after the record (1,2), two names of its issue, two names of the next issue, (3,4). At fourteen names, d = 4 and h = 3, and the chance is 1/7 = 2/14. The partner counts there are 1 for six names and 3 for eight names, so the bound holds with irregular partner counts. Partner counts were irregular at most reached states, for example 6,801 of the 8,598 six-name states.

**Facts (a), (b) and (c) directly.** `privates.py` checks them on private histories of one piece, with every opening name paid and all joined. Every history was allowed, legal or not, as long as some sign stayed alive, which gives more histories than real growth reaches.

Exhaustive runs:

| Opening names | Sizes | Living names, depth | Pieces |
| --- | --- | --- | --- |
| up to 4 | 4 and 6 | up to 16, depth 6 | 15,652 |
| 2 and 3 | 4 | up to 18, depth 7 | 5,773 and 7,546 |
| 5 and 6 | 4 | up to 18, depth 7 | 4,286 and 2,934 |

The run for four opening names at 18 names, depth 7, was cut by its time limit and is **not run**.

Sampled runs with stated seeds (each step a uniform pair among those that keep a sign alive):

| Opening names | Samples | Seed | Living names, depth | Pieces |
| --- | --- | --- | --- | --- |
| 4 | 1,500 | 1 | up to 20, depth 8 | 4,015, one with sign zero only |
| 6 | 800 | 2 | up to 20, depth 7 | 249 |

No failure.

**A direct partial argument for (a).** Suppose a piece's last payment joins two pieces A and B, with payers x in A and y in B. Then the joined piece has a word of either sign exactly when x is changeable in A and y in B. The free parity of the issue then gives both signs, so the joined piece has both signs or none. So (a) can fail only through an internal last payment. `privates_lastjoin.py` confirms the joined case on 414 histories (up to four opening names, 14 names, depth 5, sizes 4 and 6): 264 had both signs, 150 had none, and none had one sign only.

**From the bound to "almost surely".** The step needs five things:

1. The bound holds given the whole past at every step while d > h. It does, because it is a function of the current state.
2. The populations N_j are fixed in advance and common to the rivals. Then "the sum of 2/N_j diverges" is a deterministic condition, and the product of the (1 − 2/N_j) from any step on is zero. With sizes chosen from the record, one would instead need divergence along almost every path, by Lévy's extension of Borel–Cantelli (the literature's name).
3. d falls at most N − h times.
4. The process never halts. This uses q ≥ 4: after a legal payment, the newest issue holds two missing mixed words of one parity that differ in two places.
5. The sum of 1/N_j diverges.

The text uses all five and names the last.

### Claim 5: the common pair product, both directions

**Sufficiency.** `limits.py tape` implements the paid test as written:

1. pay every matched pair;
2. for each equal pair, pay two of its issue names;
3. then pay each further tested name with one slot of the immediately preceding issue.

It covers every pair of whole openings with a common pair product: six names, and eight names with h = 3 or 4. Sizes were all four, all six, or alternating four and six. All **3,551 runs** were legal on both sides, ended at d = h, and left equal tables. Another 5,890 runs would exceed 22 names and are **not run**.

**The converse sentence.** A word of S outside R lies in a pair product of S whose tape R refuses. This held in all 58 six-name cases.

**Necessity.** Every rival that survived to d = h, or was ever equal to S, had a common pair product. Necessity holds only under divergence; fix 2 shows it fails under a convergent schedule.

### Claim 6: different h

- The weight-four seed on eight names lies inside the weights-two-four-six seed. The rule is monotone in the missing set, so every record legal on the first is legal on the second. I checked this on every class-symmetric record to depth three.
- The unbalanced control of `controls.md` reproduces. On weight four the prices are 1/28, 1/25 and 1/18, product 1/12600. On the lower opening they are 1/28 and 1/45, and then the third payment is refused.
- Singularity needs divergence (fix 1).

### Claim 7: the limits

**The supplied start with an inactive eight-name factor.** Both twelve-name tables:

- have a missing and an allowed word and full one-letter erasures, which is how I read K1–K3;
- have h = 1 and the same four minimum words;
- give partners only to the four active names;
- have identical offers and prices.

**Two mixed triples with odd total against all odd words on six names.** Minima 3 and 1.

**The 94-name cut.** I recomputed the arithmetic only:

- N_0 = 8 + 28·4 = 120;
- h = 2 + 28 = 30;
- exterior b = 114;
- local cut 120 − 26 = 94;
- under q_j = 2^(j+3), the product of (1 − 114/N_j) is at least 6.6·10^−5, so it is positive.

**The common balanced quartet control** (`controls.md` and the review) is the same failure at eight names. I reproduced it in full:

- the preparations cost 1/6·1/3 = 1/18 and 1/6·1/9 = 1/54;
- h = 4 on both sides, with 36 and 24 words and 12 and 8 offers;
- the pair (5,7) pays only on the first;
- no pair crosses, and inside prices are equal;
- after two inside payments d = 6 > 4 and the tables differ;
- the product of (1 − 4/N_j) is at least 0.26 under q_j = 2^(j+3).

This control does have a common pair product, so it does not bear on fix 2.

**The population example.** From m = 4, k = 1, one issue of six and two issues of four both give eight names, with h = 2 and h = 3.

**The review's changing-size pricing reproduces exactly.**

- Every pair is legal at every step.
- The charges are the reciprocals of 15, 28, 66, 153, 190, 276 and 325, with product 1/72282089880000.
- The k = 3 exact-balance seed refuses the last pair.
- The piece {3,4} ends with sign zero only.

### The proof in `counts.md`, step by step

| Step | Hypotheses it uses | Middle case | Reading |
| --- | --- | --- | --- |
| One equation per reversed issue | full one-letter erasures (no constant issue word) | partly contained cells fit either constant; otherwise an even contained cell of sign one, or two odd contained cells of opposite signs | complete |
| Joined label 1 + Σ | the rule (payer sum = 1 + issue sum) | — | complete |
| Seed minima a+u and a+v, of equal parity | m even | — | complete |
| k − 1 witnesses and the total | k ≥ 1 | k = 1 (total alone); exact balance on odd cells | complete |
| Ones fall by at least one per reversed step | — | two touched ones fall by exactly one | complete |
| Zeros bound by complementing | m even, q even | — | complete |
| N/2 − h ≥ 0 | k ≤ m/2, q ≥ 4 | equality at k = m/2 with all sizes four | complete |
| Column argument (rank h; every column a basis column) | the bounds above | a column equal to one basis column; zero columns excluded by the total; an equation made trivial by locks is excluded by rank ≥ h | complete |
| d = h exactly when one viable list remains | the column argument | — | complete |
| Column classes even | q even (a reversed join changes size by q − 2), m even (the total) | — | complete |
| Decoder, converse | both seed bounds; m and q even | a class split across several cells; a cell holding whole classes and one split class | complete |
| Offers from minimum words | the column certificate | k = 1, r = 0 | complete |
| Present table as a union of products of private good sets | each piece joined, every opening name in it paid (spanning tree) | singleton pieces | complete |
| (a) to (c) | carried from cited records | — | finite evidence only (fix 5) |
| Merger bound | eligible count ≤ N_j; internal partners ≤ p − 1 by (c) | p = s = 1 gives exactly 2/N, and it is attained | complete, given (a) to (c) |
| Almost sure stop | the five hypotheses listed under claim 4 | — | complete |
| Paid test | q ≥ 4 (at least three tested names, spare slots) | N = 2h (no locks) | complete, checked |
| Refinement to a pair product at d = h | even pieces at the stop | — | complete |

### The summary sentences of `decision.md`

These say no more than is proved:

- the opening paragraph;
- the first three Foundations bullets, apart from the wording of fix 4;
- the "Final report as sent" paragraph, which places its almost-sure claim under "the specified draw for every fixed even issue size" and names the failure when growth outruns service.

The fourth and fifth bullets need fixes 2 and 1.

## What I could not check

- **Facts (a), (b) and (c) as general statements.** Checked finitely only, with a partial argument for (a) and the advisor's unverified closed form (below). A lock of a piece with four or more opening names appeared once in my searches (one sampled case), plus the advisor's deliberate lock tape, which I ran. The cited records `../BEYOND-EIGHT-20261215-001/reduction/proof.md` and `../ISSUE-SIZE-20261216-001/four.md` were not re-refereed.
- **The 120-name and 94-name states themselves.** Only their arithmetic was recomputed, plus the eight-name analogue in full.
- **Pooled opening names.** I checked only that some relabelling always gives a common pair product (fix 7). I read the argument that the consistent relabellings shrink along a record, but did not run it.
- **Searches not run:** six-name future records beyond depth five; the exact-balance eight at depth six; eight-name records with h = 2 beyond depth four (no stop reached); records with sizes six; tapes over 22 names (5,890); tables over 14 names for claims 1 and 2; partition statements over 10 names.
- **K1–K3 with the canonical checker.** Not run. I read K1–K3 as "a missing word, an allowed word, full one-letter erasures".

## Advisor

I made one consultation through the shared queue (ticket 20261216T211544Z-referee-whole-counts). I asked for counterexamples to (a), (b) and (c), any skipped middle case, and the divergence question. What it claimed, and what I did with each claim:

- **A closed form for the private good words, and from it a proof of (a), (b) and (c).** The closed form says: a word is good unless some issue is constant at b while every "wholly later" component of that payment has charge b·c_D. It claims to use only even sizes. I did not verify the proof. I tested one prediction exactly. It proposed a private tape that locks four opening names at size four: (1,2) (3,5) (4,6) (7,8) (9,10) (11,12) (21,25) (13,14) (15,16) (33,37), names by birth. My own private run gives sign zero only, with 381,024 good words on 24 living names. That equals 6 · 252 · 252, the count implied by its stated good set. This is a nontrivial test of (a) that my searches had reached only once by sampling. [`extras.py advisor`]
- **"An odd-sized piece has both signs" should read "both or neither".** Checked; this is fix 6.
- **Pooled overlap at matched h is automatic.** Checked on all six- and eight-name pairs; this is fix 7.
- **Fixes 1 and 2 need divergence for one direction only, and its smaller eight-name example for fix 2.** I checked the equal-h example (fix 2) by computation. Its different-h eight-name example is not checked.
- **No skipped middle case in the other steps.** This agrees with my own reading; I did not take it as evidence.

The advisor added an entry to `docs/ADVISOR_HIVEMIND.md` itself. I wrote nothing outside this folder.

## How to rerun

From this folder, with `PY='prlimit --as=8589934592 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B'`. Times are as measured on one core.

**Claims 1 and 2**

| Command | Time |
| --- | --- |
| `$PY exhaust12.py 14 10 4,6` | 4.9 min |
| `$PY exhaust12.py 14 10 4,6 10,1 10,2 10,3 10,4 10,5` | 66 s |

**Column statements**

| Command | Time |
| --- | --- |
| `$PY cells.py 10` (also 6 and 8) | 87 s |

**Claims 3 and 4**

| Command | Time |
| --- | --- |
| `$PY futures.py 6 5 4 16` | 250 s |
| `$PY futures.py 8 5 4 18 4 - 1 5` | 40 s |
| `$PY futures.py 8 5 4 18 3 - 1 5 4,3,2` | about 17 min |
| `$PY futures.py 8 4 4 16 3 - 1 5 0,1` | 148 s |
| `$PY futures.py 8 4 4 16 2 - 1 5` | 86 s |
| `$PY futures.py 8 6 4 20 4 - 1 5` | over 19 min; two of three openings finished in the log |

Arguments: names, depth, sizes, name cap, h, rival limit ('-' for none), rival-union interval, rival-union cap, openings.

**Facts (a), (b) and (c)**

| Command | Time |
| --- | --- |
| `$PY privates.py 4 16 6 4,6` | 44 s |
| `$PY privates.py 6 18 7 4 5` | 3 min |
| `$PY privates_sample.py 4 20 8 1500 1` | 6 min |
| `$PY privates_sample.py 6 20 7 800 2` | 48 s |
| `$PY privates_lastjoin.py 4 14 5 4,6` | 1 s |

**Claims 5 to 7 and the controls**

| Command | Time |
| --- | --- |
| `$PY limits.py`, then `$PY limits.py varying` | under 40 s each |
| `$PY extras.py receipt`, `ten`, `inclusion`, `triples` | under 10 s each |
| `$PY extras.py advisor` | 40 s |

Results are in the `.json` files of the same names and in the `run_*.log` files.
