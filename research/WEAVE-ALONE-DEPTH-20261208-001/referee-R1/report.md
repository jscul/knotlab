# Referee report R1: WEAVE-ALONE-DEPTH-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort),
unchanged in substance. Its code is in this folder, outputs in `results/`, the archive dump in `data/`. Its A454 rule
(`a454.py`) was written from the register entry, not from `accretion.py`; the author's reader was run only as a labelled
comparison.*

## Verdict: confirmed with fixes

All the computed claims reproduce under the referee's own A454 rule and solver: the legality counts, the census counts,
the 40 checkpoints and the zero. Four statements go beyond the evidence (claims 3 and 5). The advisor's construction
(claim 4) does not give a ready close as predicted; a different pairing at the same final close passes every logical step
of the readiness test (A471), refused only by A471's naming rule that one output must not be born on the other.

## Claim 1: legality — confirmed, sharpened

3 of 10 legal on 47 originals (births 3, 6, 7), 6 of 22 on 139 (3, 6, 7, 13, 16, 17); both lowers replay as A454 histories.
Every archived old write holds pairs [0, 1, 0], so no reading makes it a close. Sharper: the final archived stages hold 4
pairs (47) and 9 pairs (139) in three knots each; A454 never holds a pair more than twice, so no reordering of these knots
is an A454 history. Context: births 3 and 7 are legal only on pairs made by illegal births 1 and 5; on a stage of only the
legal births so far, 1 of 10 is legal (birth 6) and 2 of 22 (6 and 16). Minor: an A454 close makes at most one new held
pair (the close of three once-held pairs makes none).

## Claim 2: census counts — confirmed, one typo

| Reading | Births read | Closes (0/1/2/3 base names) | Credited (by base names) |
|---|---:|---|---|
| seed 0, W = 100 | 1,339 | 289 (224/45/11/9) | 3 (2 base: 3) |
| seed 1, W = 100 | 1,357 | 307 (228/55/18/6) | 7 (2 base: 7) |
| seed 2, W = 100 | 1,343 | 293 (212/50/24/7) | 13 (0: 1, 1: 1, 2: 11) |
| seed 0, W = 200 | 1,209 | 259 (146/70/33/10) | 18 (0: 1, 1: 1, 2: 16) |

Old-write rows match row for row; every credit is depth one with operands already held together; all 41 credits pass the
referee's solver checks. Non-credits not checked. Fix: the preregistration's "145 to 228" should read 146.

## Claim 3: the zero — confirmed, three wording fixes

The referee's replay of the menu matches all 40 probe files exactly. Fix 1: "four part pairs" is one pair seen four times
(parts with outputs 227 and 320 on the close (227, 320, 629), checkpoints 5 to 8 at W = 200); the refusal is right (320 was
born on (220, 227)); with the naming rule lifted the joined reading has no state on the lower alone, so the rule hid
nothing. Fix 2: "no actual close touched two live outputs" is false as worded: the close (101, 327, 372) at birth 391 of
the W = 200 reading names live outputs 327 and 372, with an original third; Q3 holds only for closes on three upper-born
names. The other close counted as naming two live outputs, (45, 227, 320), also has an original third.

## Claim 4: the advisor's construction — legal, not ready as predicted

On all 16 samples at W = 100 and 200: 26 distinct stretches meet the counts; 52 of 62 oriented attempts are legal through
all eight births (10 fail at birth 3, the common-neighbour guard). The advisor's pairing (parts at a and b, free name m) is
testable on 2 distinct stretches and fails both as "joined word not prime": the write forces m, which with the two
bringing closes forces x2 = x3, which the joined reading forbids. A different pairing at the same last close (parts at
the close at x2, output m, and at x4, output b; free name a) passes every logical step of A471 on 2 of the 26 stretches
(seed 15 at W = 100, seed 10 at W = 200), keeps the six/eight words on both stages, is credited at depth two by the reader,
with parts from a reader-free search or the reader's records alike; A471's naming rule refuses it because b was born on
(m, x4). Caveat: the parts search is bounded (each operand through at most two lower knots).

## Claim 5: overclaims

- "On closes with three newer names the reader's rate matches A461, so the menu, not the reader, makes the difference" is
  refuted at matched W. Credited closes over closes by base names, A454 against A461: at W = 100, 0: 1/664 vs 54/2,158;
  1: 1/150 vs 391/2,075; 2: 21/53 vs 638/739; at W = 200, 0: 1/146 vs 36/362; 1: 1/70 vs 300/680; 2: 16/33 vs 347/412 (all
  p ≤ 1e-5). At W = 100 the menu accounts for about a factor of 2 and the within-class rates for about 4; the likely cause is
  the sparser A454 lower.
- "105 to 436 closings per history at comparable widths" is mis-sourced (those are W = 47 to the end and W = 400 to 2W);
  like for like: 351 to 369 at W = 100, 683 at W = 200.
- "Per write A454 would draw a ready close a thousandfold more often" is the weight of one offer if one were present, not
  an observed rate; word it as a conditional.
- "0.075 present on average" treats the 40 checkpoints as independent; closes persist, so the bound is looser. Σ 1/M is
  3.37 to 3.51 at W = 100 and 2.49 at W = 200.
- "Whose last close should be ready" is not borne out for the advisor's pairing.

## Not checked

The reader's non-credits; the general A454 six/eight-words invariant (two planted stages only); the A461 chance figures
(taken from READY-DEPTH-TWO's records); the preregistration's reading order (the file was last written 14 seconds after the
last probe file); the successor study.
