# One-knot tests on the saved birth-58 continuations

A target word fixes the value of its reused distinction (h) to a bit (b). A knot on (h,x,y) removes every completion of the word exactly when both (x) and (y) equal (b) in every intact completion. Its only rejected states with (h=b) have (x=y=b). A name absent from the prefix has an unconstrained value and therefore cannot contribute to this single-knot exclusion. A triple formed by two such forced names and (h) is unwritten, since the word is still present. The census tries the opposite value for each existing name by SAT, then checks the three possible paying pairs against the physical prefix.

Across the eight saved continuations, 104 complete readings had all eleven paid histories live and an admissible common value of (h) in the three source comparisons immediately before a direct reuse. This gave 140 complementary word pairs. Sixty-seven pairs had a possible one-knot closure with a held payer. The other 73 split into 20 with fewer than two forced names and 53 with no held payer on any forced pair. Deduplication gave 217 prefix-and-knot choices with 234 exact paying spellings. The recorded draws included none of these choices at its corresponding prefix. The forced-value criterion also reproduced all 12 word losses across 7,472 present words in the actual direct readings, including the two actual 16-to-14 changes. The missing words on those two readings already lacked simultaneous source support before the actual write. [Pre-birth census](result.json)

The second check filtered the existing complete states by each of the 217 proposed constraints. It kept every other law fixed, apart from the designated literal omission in each comparison. It considered every post-58 distinction in the proposed knot that was already present, including any additional eligible distinction beyond the one that supplied the candidate. This gave 681 direct readings, 286 exact 16-to-14 changes, and 40 prefix choices with a reading passing every signed check. On the independent test of the 234 paying spellings, 38 prefix choices admitted an exact payer in all eleven histories. Three choices occurred in both sets, using four spellings. [Signed filters](signed_counterfactual.json) · [Exact payer overlap](intersection.json)

| Saved continuation and prefix | Proposed knot | Exact paying pairs | Target and excluded words | Original siblings per sign | Returning originals per sign, omit 58 / D / J |
|---|---|---|---|---:|---:|
| Fourth, immediately before 65 | `(3,44,46)` | `(3,46)` | `(46,4,44,25)`, `0001` / `1110` | 137/137 | 12 / 1 / 2 |
| Fourth, immediately before 102 | `(3,44,56)` | `(3,56)` | `(56,4,44,25)`, `0001` / `1110` | 111/111 | 10 / 1 / 2 |
| Eighth, immediately before 95 | `(21,25,45)` | `(21,25)` or `(25,45)` | `(3,4,44,45)`, `0111` / `1000` | 2/2 | 8 / 1 / 1 |

In all three cases, every original assignment restored by omitting birth 58 remains possible after the intact filter with the same value of (h) and the opposite value of 44. Every intact completion of each of those original assignments requires the opposite 44 even with (h) released. Reimposing only R eliminates all immediate returns. Reimposing only Q eliminates all D returns and, separately, all J returns. Those three restoration sets can contain different original assignments. The paid prefixes have exact real projections by their fixed private lifts. Filtering each lifted state by the same condition on its mapped real names preserves that projection equality. The payer audit additionally checks whole-stage legality and the indicated payer in all eleven histories. [Complete assignments and paid comparison](intersection.json)

Among the 434 signed candidate–word instances that begin with simultaneous source support and would disappear, 400 are in exact 16-to-14 readings. Of those, 292 keep every original sibling, 278 also return after omitting birth 58, and 272 return only through R and permit (h) to stay fixed with 44 reversed. Of those 272, 238 return after omitting D and 82 do so exclusively through Q. All 82 also return after omitting J, and 80 do so exclusively through Q. Seven additional all-eleven cases passed eight of the nine signed checks on each sign. Five had a return through D that survived reimposing Q, one had such a return through J, and one had an immediate return surviving reimposition of R. The observed study still has zero fully qualifying draws. The three successful static filters identify specific offers that would have worked at their saved prefixes. [Signed counts and nearest cases](intersection.json)

Reproduce from the repository root with the installed Python environment.

```bash
.venv/bin/python -B research/FREE-READING-FROM-58-20261205-001/one_birth/count.py
.venv/bin/python -B research/FREE-READING-FROM-58-20261205-001/one_birth/count.py --release da45a66aab45f7ddc8043217a3207efe41bd1021
.venv/bin/python -B research/FREE-READING-FROM-58-20261205-001/one_birth/discriminate.py --pilot 10
.venv/bin/python -B research/FREE-READING-FROM-58-20261205-001/one_birth/discriminate.py
.venv/bin/python -B research/FREE-READING-FROM-58-20261205-001/one_birth/join_payments.py
```
