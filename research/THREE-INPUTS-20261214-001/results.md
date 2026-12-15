# Results

The eight-name law with complete menus (every pair inside a part can meet). Two engines: `code/law3.py` and the
referee's independent engine of KEPT-CHANGES, wrapped in `code/ref_engine.py`; they agreed on 6,000 stages in
SELF-ORGANIZE and agree on every tape here that both could run (`law3.py` stops at 22 variables a block, so it ran
*k* ≤ 5). Outputs are in [results/](results/). The referee replayed the tapes literally from the eight-place primitive (*k* = 3 to
6, A/B and A/C) and with its own exact engine (*k* = 3 to 12, 8,304 histories), and proved the result for every *k*
([report](referee-R1/report.md), [proof](referee-R1/parity_proof.md)).

## A later birth that needs *k* contributions

`code/tree.py` with `code/general.py` (design in [instrument.md](instrument.md)). "Decisive contributions" counts the
contributions whose way changes the probe's legality somewhere; "Births" counts the common births after the
contributions are grown.

| Contributions *k* | Variation | Engine | Histories | Probe legal in | Illegal only in all-B | Decisive contributions | Births | Unpaid names | Probe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | B | independent | 8 | 7 | yes | 3 | 14 | 100 | (68, 135) |
| 3 | B | law3 | 8 | 7 | yes | 3 | 14 | 100 | (68, 135) |
| 4 | B | independent | 16 | 15 | yes | 4 | 19 | 136 | (92, 189) |
| 4 | B | law3 | 16 | 15 | yes | 4 | 19 | 136 | (92, 189) |
| 5 | B | independent | 32 | 31 | yes | 5 | 24 | 172 | (116, 243) |
| 5 | B | law3 | 32 | 31 | yes | 5 | 24 | 172 | (116, 243) |
| 6 | B | independent | 64 | 63 | yes | 6 | 29 | 208 | (140, 297) |
| 7 | B | independent | 128 | 127 | yes | 7 | 34 | 244 | (164, 351) |
| 8 | B | independent | 256 | 255 | yes | 8 | 39 | 280 | (188, 405) |
| 9 | B | independent | 512 | 511 | yes | 9 | 44 | 316 | (212, 459) |
| 10 | B | independent | 1,024 | 1,023 | yes | 10 | 49 | 352 | (236, 513) |
| 11 | B | independent | 2,048 | 2,047 | yes | 11 | 54 | 388 | (260, 567) |
| 12 | B | independent | 4,096 | 4,095 | yes | 12 | 59 | 424 | (284, 621) |
| 3 | C | independent | 8 | 8 | no | 0 | 14 | 100 | (68, 135) |
| 4 | C | independent | 16 | 16 | no | 0 | 19 | 136 | (92, 189) |
| 5 | C | independent | 32 | 32 | no | 0 | 24 | 172 | (116, 243) |
| 6 | C | independent | 64 | 64 | no | 0 | 29 | 208 | (140, 297) |

* For every *k* from 3 to 12 the probe is legal in every history except the one where every contribution took way B.
  At all-B, switching any one contribution to A makes it legal: each of the *k* is decisive there.
* Under variation C (way B replaced by (*v*₁, *v*₁ + 1)), the probe is legal everywhere: neither way narrows its
  contribution, and the effect disappears, as the mechanism says.
* Every common birth was legal in every history (the engines refuse an illegal birth).

## Other choices of the joins and the probe

`code/matchings.py`, *k* = 3 with the seed paying (1, 2), (3, 4), (5, 6) and then (7, 8): every pairing of the six
outward names across contributions (8) and every join six as the probe's (3): all 24 give a probe decided by all three
contributions ([matchings_law3_k3_none.json](results/matchings_law3_k3_none.json)). With *k* = 4 issued by all four seed
births, none of the 240 combinations completes ([matchings_law3_k4_none.json](results/matchings_law3_k4_none.json)
records only "illegal"). The referee counted where each first fails ([scaffolds.json](referee-R1/scaffolds.json)): 192
at the third join (birth 15), and 24 each at births 24 and 28, later payments inside an issued six; 48 pass every join.
Keeping seed names 7 and 8 unpaid, as the tree prelude does, avoids the failures. The referee also found all 24 pairings
and probe choices at *k* = 3 work whether (7, 8) is left unpaid, paid right after the joins, or paid before the inside
choices, and that leaving out the fourth inside payment of the second join makes the probe legal in all eight histories:
the narrowing of the other joins matters.

## How often random common births make joint control

`code/search.py`: joins at random across contributions, then common births with chance 0.7 inside one six, else a
uniform pair, legal in every history; every pair outside the contributions checked after every birth.

| Contributions | Trials | Births each | Completed | Over the 20 s cap | Engine limit | A pair depending on any contribution |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 200 | 30 | 184 | 13 | 3 | 0 |
| 3 | 200 | 40 | 165 | 26 | 9 | 2 (each on one contribution only) |

No completed trial produced a pair outside the contributions whose legality depended on two or more contributions; two
of the three-contribution trials produced pairs depending on one. No pattern was non-monotone. The files hold the counts, not the
individual tapes, so the negatives are counts under this procedure; a rate under free growth needs a rule for choosing
and comparing contributions inside freely grown histories (the referee's point). Under this weighting at these sizes, joint control did not arise unprompted; the constructions reach it by
narrowing every other block of the part, which random births rarely do.

## Why it holds for every *k* (the referee's proof)

Immediately before the probe there have been 9*k* − 4 births after the seed, so the part's missing words have total
parity *k* mod 2. The unpaid names fall into groups whose possible local parities are, from the primitive: each of the
*k* − 2 retained pairs (seed names 7 and 8, and the two left in each expanded six), odd only; each contribution after
both its outward names are paid, even or odd in way A, odd only in way B; each of the *k* − 1 narrowed joins, odd only;
the probe's join closure, even or odd, with the probe's two-flip possible only at even parity. At all-B the 3*k* − 3
odd-only groups fix the closure's parity odd, where the probe has no witness, so its two names fall in different parts.
If any contribution is A, its parity absorbs the difference and the closure can take the even parity. Under variation C
each contribution still allows both parities, so the probe is legal everywhere. The referee checked these local parities
on every history at *k* = 3 and 4 and on 16 chosen histories at *k* = 13.

**The menus differ.** The matched histories take the same births, but the pairs available at each step differ: at *k* = 3
the eight menus agree until the second join, and just before the probe they range from 742 to 1,894 pairs, 742 legal in
all eight. Competing births are controlled as births taken, not as menus. In the all-A history, paying the probe rather
than the legal rival (68, 130) removes the later pair (27, 131) and the pair (27, 147) on a freshly issued name: taking
the jointly permitted birth has a further consequence ([rivals.json](referee-R1/rivals.json)).

## Stronger forms: an "and" of two "or"s, and an "and" of three

The advisor predicted two further tapes before they were run; `code/witnesses2.py` ran them on both engines
([law3](results/witnesses2_law3.json), [independent](results/witnesses2_ref.json)), and the referee replayed both
literally from the eight-place primitive (R2, [report](referee-R2/report.md)): all 640 positive checks pass.

| Tape | Histories | Probe legal in | Pattern | Prediction |
| --- | --- | --- | --- | --- |
| Two contributions grown inside the six of (1, 2), untouched sixes left in the part; probe (13, 3) | 4 | 3 | refused only at BB | as predicted; literal |
| Four contributions, two inside the six of (1, 2) and two inside the six of (3, 4), the six of (5, 6) untouched; probe (13, 19) | 16 | 9 | legal exactly when (first or second is A) and (third or fourth is A) | as predicted; literal |
| The referee's: three stages, each a six paying a varied contribution, a contribution held at B and the next stage's six; six joins narrowed; probe (3, 75) | 8 | 1 | legal only at AAA | the referee's own (R2) |

The first shows that "every other block of the part narrow" is not needed. The second is a deeper monotone rule: each
contribution is decisive at 3 of the 8 settings of the others. The referee's parity proof: each parent six's two kept
names can flip alone only if one of its two contributions allows both parities, so a probe flipping one name at each of
two parents needs both. The third refutes the advisor's conjecture that a common sequence reads at most an "and" of two
"or"s: an "and" of three single contributions occurs. A majority of three did not occur at any of the 31 cuts the
referee checked along that tape (434,186 pair tests); whether a common sequence can make one is open.

## What was not run

*k* above 13; variations with three or more births inside; other narrowing patterns
for the other joins; nesting gates (a jointly permitted birth feeding a later gate), which needs histories whose paid
births differ.
