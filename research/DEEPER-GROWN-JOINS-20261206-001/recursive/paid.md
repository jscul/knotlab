# Paid controls on the fixed two-copy supply

The 22-write construction on the two supplied copies passes all 41 matched true/fresh comparisons. The copies share original distinction `11` alone, yielding 53 original distinctions. The actual final pays `(59,67)` to offer old distinction `66`, after the preparation on `(55,59)` introduced `67`. The matched controls keep all retained actual payers and the original order of the two parent histories. [Supply registration](../independent_supply.md) · [Real signed histories](two_copies.json) · [Paid receipt](paid.json)

| Comparison | Forks passed | Entire decoded tables compared |
| --- | ---: | ---: |
| Final in the intact history, two parent omissions and eight original omissions | 11 of 11 | 22 |
| Earlier comparison at each parent close and each original omission, replaying the actual tail | 10 of 10 | 20 |
| Final inside each already paid earlier true and fresh arm | 20 of 20 | 40 |

Only two decoded 12-name tables occur. The intact true ending has 4,094 words, excluding `000111001110` and `111000110001`. Its final fresh arm has all 4,096. Each individual omission restores the full table with the true final retained. The complete earlier and nested paid projections give those same tables in the corresponding roles. Both signs are lifted at their verified complete original inputs. For the intact final and the two parent restorations the first signed input is `0x1ff837c7fe06f8`. The lower omissions keep their own original inputs. [Exact tables, donor positions and signed states](paid.json)

Every current and nested final uses the clean original anchor `(4,12)`. Earlier comparisons use the recorded local anchors in their own copies. The earlier control names start at 53 for original reinstallation, 60 for the left parent close and 67 for the right parent close. The actual later names shift by two at each earlier comparison. The final uses names 68 and 69 on the real rosters and 70 and 71 inside earlier compensated arms.

For a true or fresh arm, the encoded real rows are exactly the corresponding literal history when the private names are forgotten. If the private sponsors are paid on `(a,b)` and then `(a,p)`, the real state lifts by choosing the first private name `p` opposite `a` and the second private name opposite the actual offered third. The replay checks every ternary projection involving either private name, with the remaining projections inherited by that lift from the native literal prefix. For a literal omission, the terminal signed return violates precisely its omitted knot among the real written rows. Its state and complement witness the newly unwritten triple on all applicable earlier prefixes. Eighty-two entire decoded tables were compared by SAT across 108 encoded or literal rosters. The pilot took 1.03 seconds and the full run 5.12 seconds on one CPU. [Reproduction](paid.py)

```bash
taskset -c 0 prlimit --as=3221225472 -- .venv/bin/python -B research/DEEPER-GROWN-JOINS-20261206-001/recursive/paid.py --pilot
taskset -c 0 prlimit --as=3221225472 -- .venv/bin/python -B research/DEEPER-GROWN-JOINS-20261206-001/recursive/paid.py
```
