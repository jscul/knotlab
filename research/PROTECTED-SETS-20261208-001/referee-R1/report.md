# Referee report R1: PROTECTED-SETS-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort; the
harness refused its own write), unchanged in substance. Its code (`recount.py`, `compare.py`, `b0_check.py`) and outputs
(`out/`) are in this folder. The authors' code ran only as a black box: `grow_walk.grow` and `grow_chance.grow` at
b = 0.01 and 0.1 (seeds 0–31, 560 births, held in memory), and `growth.Held.bad_fan` on its b = 0 sampler.*

## Verdict: confirmed with fixes

Every count reproduces exactly with own code (94 histories, two reads each, every field of `counts/*.json` and every
median of `analysis.json`, 0 mismatches); P1 fails and P2–P4 hold as scored; the claim rule is met. The yardstick reduces
exactly to n/(m(m+1)) at b = 0; an own b = 0 sampler matches it within 2% in every class; law A grown with the authors'
grower matches it within 2% at b = 0.01 and 12% at b = 0.1. Fixes are scope and wording.

## 1. The count: confirmed exactly

Arm lists rebuilt from the contract equal the author's (long walk seeds 0–14 and 16, seed 15 stalled, disclosed in the
finding, not the contract). Stages identical to `fringe.py`'s. 0 mismatches over 188 reads and 932 stored five-largest
rows. Medians at 500: knots a name 1.294 / 1.414 / 1.707 / 1.328 / 2.464 / 2.656; sets 296.5 / 265.5 / 187 / 268 / 113 /
60.5; largest 13 / 6.5 / 3 / 6 / 3 / 2; histories with an 8+ set 16 / 6 / 0 / 0 / 0 / 0 (walk 1/2, long walk, law A 1/2,
law A 3/10, walk 9/10, law A 9/10). Five-largest rows with an old write: 65 / 21 / 0 / 1 / 12 / 0 (61–69, 20–26, 0–1, 1,
8–17, 0 over tie orders). At matched size, sets of 4–7 holding an old write at 500: 51 of 296 (walk), 6 of 125 (long
walk), 0 of 102 (law A 3/10), 0 of 10 (law A 1/2). Old writes a name inside 8+ sets 0.081 and 0.069. Out of sample: walk
1/2 seeds 16–19 each hold an 8+ set (20 of 20). Seed 7's sets on (19,31), (19,38), (19,54) are one nested chain.

## 2. The definition: parts as registered; the prose admits unions

`fringe.py` counts parts (components) of what remains when a held pair is removed, except the largest; every counted set
meets the cut condition and is cut off by exactly one held pair (each knot brings at most one new name on a held pair, so
a set without a founding name is cut off only by its oldest name's birth pair). Sets cut off by two names sharing no knot:
none (every unheld pair tried on 8 histories at both reads, about 31,000 and 125,000 pairs each). The prose "every knot
touching C has its other names in C or in that pair" admits unions of parts on one pair (the theorem also protects such
unions). Histories with a union of 8+ names at 500: 16 / 9 / 4 / 0 of 16 (walk, long walk, law A 3/10, law A 1/2); the law-A
control's unions of 8, 8, 10 and 11 names are two or three parts each. One-sided Fisher: short walk against the control
8·10⁻⁶; long walk against the control 0.074 on unions, 0.009 on parts (post hoc); long walk against law A 1/2 0.0004.

## 3. Density control and yardstick: confirmed, two qualifiers

Old writes a name at 500: 0.298 / 0.418 / 0.711 / 0.332. Each walk old write adds 1.24 (s = 1/2) or 1.55 (s = 1/5) new held
pairs against 1.91 under law A at 3/10. The formula is the fringe recursion p_m(1 + m(a + c)) = (m − 1)a·p_(m−1) with
a = 1/(1+ρ), c = ρ/(1+ρ) + ρ (law A's uniform third). Own b = 0 sampler (400 histories): 248.9, 124.9, 62.3, 60.9 against
249, 124.5, 62.25, 62.0. Tiny b with the authors' growers: law A at 0.01 and 0.1 match within 2% and 12%; the walk at 0.1
already exceeds the yardstick at 4–7 and 8+. Qualifier 1: law A falls below the yardstick in the tail at 1/2 and 3/10
(4–7 at 1/2: 0.62 against 1.38; 8+ at 3/10: none against 4.6 expected over 16). Qualifier 2: the yardstick is law A's
(uniform third); under the walk the third lands by partners, and a heuristic gives the short walk's 8+ excess as 4–5
times, not 8. Medians hide tails: means at 500 (1, 2–3, 4–7, 8+): walk 207.4, 71.5, 18.5, 3.44; long walk 205.5, 52.6,
7.8, 0.62; law A 3/10 205.1, 52.9, 6.4, 0; law A 1/2 164.8, 21.9, 0.62, 0. "0.30 of its old offers against 0.72–0.78" is
writes per raw old draw at 500 (long walk 0.418); the gate admits 0.49 and 0.57 of walk offers reaching it against 0.69
and 0.88.

## 4. Predictions and claim rule: scored correctly

P1 fails on the walk half (median 1); P2, P3, P4 hold; the claim rule is met at equal b. Against the control only the tail
separates the long walk (median largest 6.5 against 6, Mann–Whitney p = 0.20; 8+ histories 6 against 0, p = 0.009, chosen
after reading).

## 5. Overclaims and words

Title unscoped: law A at b = 0.1 (1.09 knots a name) holds an 8+ set on 32 of 32 histories (median largest 13); the
contrast holds at b = 1/2 and about 1.3 knots a name. Define a protected set as one part and report unions. "1 of 460"
pools law A's 9/10 arm. Correction entry: say where the long walk separates (tail of parts, post hoc; not on unions,
p ≈ 0.07). Goals entry: "one part", the scope. Decision intuition: the founding knot weighs 3 to 2; "exactly its fringe
subtrees" except a subtree larger than the rest at its pair; series–parallel ratios checked by hand only to two cases.
Words: none from a space of two or three dimensions; "protected set" has no glossary entry; mark "fringe" as the
literature's in the finding; prefer "steps from the pair" to "locality".

## Fixes

1. Scope the title and goals lead to b = 1/2 and about 1.3 knots a name; note law A at b = 0.1.
2. Define one part; report unions (16 / 9 / 4 / 0; long walk against control p ≈ 0.07 on unions, 0.009 on parts, post hoc;
   level on the median largest).
3. Replace "1 of 460" by the b = 1/2 and control rows and the matched-size shares.
4. Yardstick: keep "(law A's uniform third)"; means beside medians; "within a third" for one to three names only.
5. "Per raw old draw"; add the long walk's 0.42; the gate's admitted shares.
6. Drop the "other cuts" scaffold (empty class).
7. Seed 7: one nested chain.
8. Glossary link or entry; "fringe" marked; "steps from the pair" for "locality".
9. Record the seed-16 replacement as a contract deviation.

## Not checked

The growers' gate and stored histories beyond the birth structure; direction #1's lemmas and bounds; the series–parallel
statement beyond two cases; persistence beyond seed 7; other reads and cuts by three names; whether the theorem's protected
attempts make up a share of the counted sets.
