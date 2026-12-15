# Results

The eight-name law with complete menus. Engine: the referee's KEPT-CHANGES engine (`code/ref_engine.py`); the second
engine, `code/law3.py`, reproduces the two-gadget level-two results and ran out of memory on the three-gadget tape even
with its block limit raised to 28 ([log](results/levels_law3_g3_four_memoryerror.out)). The referee replayed both hand
tapes literally and the automatic runs with its own incidence engine ([report](referee-R1/report.md)); its findings
change the reading of the levels and are in the last section.

**A reading fix (the advisor's).** The first reader counted a pair as refused when the paying rule had already spent one
of its names in some history. The tables below marked "live" read only names unpaid in every history; files marked
`live0` used the first reader and are kept for the record. Outputs are in [results/](results/). Design in [instrument.md](instrument.md).
Notation: G1, G2, G3 are the level-one gates, each legal exactly when either of its gadget's two contributions allows
both parities ("is wide"); a gate is *paid* when each history pays it where legal and a fixed rival elsewhere.

## Level two: a permission that reads two level-one permissions

Two gadgets (16 histories), level-one gates G1 = (7, 13) and G2 = (19, 21) paid with rivals (22, 23) and (24, 25)
([first reader](results/levels_ref_g2_g2_two_gates_live0.json), [live](results/levels_ref_g2_g2_two_gates_live.json),
[second engine](results/levels_law3_g2_g2_two_gates_live.json)). Pairs read afterwards, by the least set of gates they
are a function of (first reader; with names unpaid everywhere only (20, 219) and (26, 219) remain among the two-gate
and negative rules):

| Pairs (examples) | Legal exactly when | Monotone in the contributions? |
| --- | --- | --- |
| (22, 23), (8, 14) | G1 | yes |
| (20, 24), (24, 25) | G2 | yes |
| (20, 22), (22, 24) | G1 and G2 | yes |
| (20, 219), (24, 219) | G2 and not G1 | **no** |
| (26, 219) | not G1 | **no** |

Name 219 is the first name issued by G1's payment. "G2 and not G1" is legal exactly when both of the first two
contributions narrowed and one of the second two did not: a level-two permission reading two level-one permissions,
each reading two contributions. No shared sequence of births gives it, since on a shared sequence every rule is monotone
(SELF-ORGANIZE, L5); what makes it possible is that the histories paid different births at G1.

## Levels three and four by hand

Three gadgets (64 histories): G1 = (7, 13), G2 = (19, 33), G3 = (25, 31) paid with rivals (34, 35), (36, 37), (328, 329);
then the level-two gate Q = (20, 327), legal exactly when G2 and not G1, paid with rival (334, 335); then the
level-three gate R = (328, 36), legal exactly when G3 and Q, paid with rival (346, 347)
([three levels](results/levels_ref_g3_g3_three_levels_live0.json), [four levels](results/levels_ref_g3_g3_four_levels_live0.json),
[four levels, live](results/levels_ref_g3_g3_four_levels_live.json)). The referee found that R's reading is the same
before and after Q is paid: R is not caused by Q (see the last section).

| Gate | Legal in | Reads |
| --- | --- | --- |
| G1, G2, G3 | 48 of 64 each | two contributions each |
| Q (level two) | 12 of 64 | G2 and not G1 |
| R (level three) | 9 of 64 | G3 and Q |

After R is paid, pairs read the level-three gate with another: (36, 37) is legal exactly when G2 and not R; (330, 38)
exactly when neither G1 nor R. After Q alone, all four combinations of G3 and Q with either sign occur: (328, 36) G3 and
Q, (339, 36) Q and not G3, (327, 328) G3 and not Q, (327, 339) neither.

## Further levels by a fixed rule

`code/auto.py`: after the three level-one gates, each level's gate is picked at random (seeded) among the pairs that
are a function of the newest gate and one other gate, both mattering; it is paid where legal, with a seeded random
rival elsewhere. No hand choice after level one. Two rival rules:

| Rival rule | Seeds | Levels asked | Levels built beyond level one (seeds) |
| --- | --- | --- | --- |
| Two unpaid names of one six issued by an earlier gate payment (or the untouched six), legal in every history | 1–8 | 6 | 6 levels: 6 seeds; 4: 1; 3: 1 |
| the same | 101–120 | 8 | 8: 9 seeds; 7: 2; 6: 1; 3: 3; 2: 1; 1: 4 |
| Any pair legal in every history | 101–120 | 8 | 0: 17 seeds; 1: 2; 2: 1 |

([inside, seeds 1–8](results/auto_ref_inside_live0_1_9_6.json),
[inside, 101–120](results/auto_ref_inside_live0_101_121_8.json),
[any, 101–120](results/auto_ref_any_live0_101_121_8.json), first reader.) Read with names unpaid in every history
([live](results/auto_ref_inside_live1_101_121_8.json)), the same rule built 1 further level in 12 of 20 seeds, 2 in 2, 3
in 2, 4 in 3 and 5 in 1. Under the first rival rule the chain usually runs as
far as asked: in 9 of 20 seeds all eight further levels, each gate reading the one before it and another gate, often
another gate above level one (for example, seed 6's level-seven gate reads the level-six and level-four gates). Under the second it rarely starts.
The rival is a scaffold the result depends on.

**What does not grow.** Every gate above level one is a function of the three level-one values (G1, G2, G3), so the
chain recombines the same three answers: 256 possible rules in all. A chain whose levels take in new independent
contributions would need new gadgets and more histories (the four-gadget base failed; not run otherwise).

## What the referee found

* **Level two is enforced by the law, given the paying rule, and depends on the rival.** Where G1 was paid, every missing
  word has parity on 219–224 equal to letters 8 and 14 added, and flipping 219 with 20 or 26 breaks it; where G1's rival
  was paid another equation holds. Substituting the rival (124, 125) makes both pairs illegal in all 16 histories; paying
  the original rival in every history makes (20, 219) read G2 alone. On a shared sequence these gadgets cannot give it:
  the missing words with a contribution grown B are a subset of those with it grown A, and shared payments keep that.
* **The hand levels are not a causal chain.** R = (328, 36) has the same 64 values before and after Q is paid, and with
  Q's rival paid everywhere: it reads a name issued at G1. The refusals of (36, 37) after R are spent names. The real
  effect of paying R: (330, 38) goes from 16 legal histories to 7 with both names unpaid, and paying R's rival everywhere
  keeps all 16.
* **The automatic levels are mostly not caused by the payment before them.** Over 107 added readings (the "inside"
  arm, seeds 101–120), changing only the preceding payment to its rival changed the reading somewhere in 74, with both
  names unpaid in 32; 28 used a name from the preceding payment's six.
* **One product of a jointly allowed birth enables the next permission** (corrected after publication: in all 27
  histories the rival lay outside 334's part before the payment, so the six joined the gate's part instead; the advisor's
  check, `../ENABLING-CHAIN-20261214-001/code/artifact_check.py`). Seed 120: H = (34, 335) is paid in the 27
  histories where all three level-one gates hold and issues 351 there; (334, 351), both names unpaid, is legal in all 27,
  and paying H's rival there refuses it in all 27 (literal check on the all-A history). Across 195 saved readings, 13 of
  the 66 that use the immediately preceding six are legal somewhere because the gate itself issued that name, 6 of them
  lose it under the rival, and **no run has two such readings in a row**.
* **Information.** For a fixed seed and rule every selected reading is a function of the three level-one values (at
  most 256 rules); the full histories hold more, since private names still distinguish histories with the same gates.

## What was not run

The second engine at these sizes (running); a literal check (the referee's); levels that bring in new contributions; a
rate under free growth (the paying rule is supplied; the law never pays a gate selectively by itself).
