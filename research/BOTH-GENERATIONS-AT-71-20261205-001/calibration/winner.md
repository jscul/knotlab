# Why the offered knot settles 46

The first qualifying offer was rank 134. It writes (9,15,46) on (15,46), a pair supplied only by the birth (12,15,46) that introduced 46 at 71. On the tested quartet (0,3,32,46), it removes 0011 and 1100. The other 14 words survive.

Set the retained values (0,3,32) to 001. Birth 3, the law (0,3,9), already forces 9 to 1. The frozen reading R=(0,3,32,15) excludes 0010, which forces 15 to 1. Thus the new law (9,15,46) requires 46 to be 0. In the opposite bin 110, the same two facts force 9 and 15 to 0 and the new law requires 46 to be 1. These implications use only the prefix and the proposed law. The following exact states show where the new law actually changes what was possible.

| Fixed history | Target 0011, operand words before → after | Target 1100, operand words before → after | Restored originals per sign | Old Q words on the restored states |
| --- | --- | --- | ---: | --- |
| Intact, omit M alone, or omit K alone | 111 → none | 000 → none | 0 | — |
| Omit 51 | 101, 111 → 101 | 000, 010 → 010 | 14 | 0010, 1101 |
| Omit M and K together | 101, 111 → 101 | 000, 010 → 010 | 20 | 0000, 1111 |
| Omit D alone | 101, 111 → 101 | 000, 010 → 010 | 20 | 0000, 1111 |
| Omit J alone | 101, 111 → 101 | 000, 010 → 010 | 20 | 0000, 1111 |

The operand order is (9,15,46). All four restoring cuts permit **15** to take the opposite value from 46. The restored words on R are exactly 0010 and 1101. Forbidding just those words removes the restorations. Forbidding only the old Q words removes them in all three ancestral cuts. In the immediate 51 omission Q already ruled out its old words, and the returning original inputs take the other Q values shown. Birth 3 supplies an elementary explanation for the fixed value of 9. Its indispensability was outside this comparison. [All signed partner cells and full states](winner_ports.json)

**Each losing full assignment can keep every other name fixed.** In the lower bin, any losing assignment already has 15=46=1. The old birth (12,15,46) then requires 12=0. Flipping 46 alone satisfies that birth and the proposed new knot, and every older law omits 46. The complementary sign gives the mirror argument. Two exact counterexample queries per sign also checked that no formerly allowed completion can violate either law after the flip. There were 36 complete original inputs per sign. For example, original `0x3cbc730` admits losing full state `0x5807f3cbc730` before the new knot and `0x1807f3cbc730` after, differing only at 46. [Per-input single-flip witnesses](winner_ports.json)

**Every restoring original from the corresponding source at 51 reappears.** For each cut and sign, the set of complete original inputs permitting the forbidden R word at the historical 51 stage equals the set restoring the lost target after the offered knot. This is exact set equality in all eight signed comparisons. Per sign, the paired M/K removal and J removal restore identical sets of 20. D restores a disjoint 20. The 14 immediate originals are disjoint from each ancestral set. The 36 intact supporting originals are separate again: they have the opposite value of original 15. [Original-input lists and intersections](winner_ports.json)

The pre-birth single-name test agreed with the direct post-birth relations on every physically lawful knot assessed through rank 134. There were 134 payer labels for 125 distinct knots, of which 25 labels for 22 knots passed the intact and all paid gates. Four readings at two lawful knots lost exactly a complementary pair and retained every supporting original. Only the winning reading had exclusive restoration through the immediate source, and it passed all ancestral cuts. The result is a finite prospective choice from one retrospectively identified stage; the registered weighting did not freely draw this nominee. [Reached-prefix counts and forced-name certificates](force_results.json.gz) · [Method and archived calibration](method.md)

Reproduce the signed mechanism and the bound from the repository root with the commands below.

```sh
d=research/BOTH-GENERATIONS-AT-71-20261205-001/calibration
.venv/bin/python -B "$d/diagnose.py" archived --write
.venv/bin/python -B "$d/diagnose.py" released --revision e861747297537ac23f2f27dee9c74e604c98b267 --bound 134 --write
.venv/bin/python -B "$d/winner_ports.py"
```
