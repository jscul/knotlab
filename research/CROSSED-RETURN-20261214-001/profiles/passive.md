# Checking passive returns to an independent even six

The mark stays on the same issued names until all six have been spent. It then moves to the six issued by the actual last payment of the old mark. The replay prescribes candidate draws to test their consequences. The probabilities use uniform eligible name followed by uniform legal partner. [Physical and primitive checker](passive.py) · [Waiting test](../plan/waits.md)

## Three routes and an interruption before the first use

| Starting case | Prescribed payments | Checked outcome |
| --- | --- | --- |
| Reachable independent even six 39–44 | (39,40), (41,42), (45,51), (43,44) | A separate opposite pair 43,44 followed by an independent mixed even 63–68 |
| A bare mixed odd six, evaluated as a local relation | Three disjoint doubles | One 18-name part with three ordinary mixed sixes and even total |
| A fresh six in a larger part | Four singles, each spending one marked name, then redeem the remaining marked pair | An independent mixed even six in all three starts |

For the odd case, the primitive update yields the complete displayed relation and every pair meets. A single on the latest six has chance 72/153 on the next isolated family draw. Conditional on an immediate marked hit the chance is 24/29. The calculation starts from the odd relation as a condition. The checker supplies a seed replay for the even and larger cases.

The larger cases start from a seed double, a double in an ordinary four and a double in an independent even six. In each, the second, third and fourth singles use the first slot of the previous issue. At each current cut, if the mark retains $r$ names in a part of $s$, the counts of singles and hits are $r(s-r)$ and $r(s-r)+\binom r2$. The conditional chance of a single at that cut is $2(s-r)/(2s-r-1)$. The global chance uses the pair price $2/[N(s-1)]$, where $N$ includes every available part.

The size needs to be measured at the actual pre-hit cut. From the seed, pay (1,2), (3,9), (4,10), (5,6), marking 27–32 in the resulting part of 24. The probe (27,12) is offered and the single chance conditional on a mark hit at that cut is 36/41. Outside payment (7,11) leaves both probe names available but refuses their meeting. It detaches the entire untouched mark as a mixed even six from the remaining 22, reducing that mark's single chance to zero. Both the primitive Boolean projection and named physical menus check the refusal. The exact weight of the outside payment was 1/276. A bound based on the size when the mark is issued can therefore give the wrong conditional chance after waiting.

## Interruptions after a marked single

At each of the three larger starting routes and each cut with 5, 4 or 3 names of the mark still present, insert every legal payment avoiding those residual names. Then retain the original named suffix. The checker compares the incremental and factored menus with the physical incidence menu at each step.

| One-payment wait | Payments across the nine cuts | Result on the fixed suffix |
| --- | ---: | --- |
| Avoids the latest issue, in the same part | 864 | Every residual marked name still meets every name of that issue. All reset. |
| Avoids the latest issue, in a separate part | 834 | Every residual marked name still meets every name of that issue. All reset. |
| Touches the latest issue but preserves the next named partner | 660 | All reset in this set. |
| Spends the next named partner | 159 | The fixed suffix has a missing input. |

Among the 864 same-part protected waits, 198 split off old survivors. After (27,12), the five residual marked names and the 33–38 issue share a part of 26. The wait (11,15) changes the global sizes from 2 and 26 to 2, 2 and 28 and detaches 13,14. The five residual marked names still meet all six names of 33–38. Across the 2,517 interruptions the 159 failed replays all had missing inputs.

There is a local reason for protected waits. For an untouched issued six, the missing relation is its mixing condition times a predicate on its parity and the exterior. A single requires both assignments of its marked input. Consequently all the remaining original names must still mix. Fixing the exterior of its new issue and the original remainder leaves a condition on their combined parity. While at least three original names remain, each of these two mixed groups realizes either parity and supplies a flip across them. Work touching neither group preserves this form. After four actual singles the two remaining original names must be opposite and their pair is independent. Redeeming them gives a mixed even issue. This argument applies to realized four-single sequences, while the first-hit control shows why the next single cannot be assumed from the original larger part alone.

The first-cut pilot took 0.10 seconds and the full checker took 1.26 seconds and 22,048 KiB under a 1 GiB cap. The check enumerates one wait in the stated nine cuts. It supplies no frequency of long runs under free draws.

```sh
ulimit -v 1048576
.venv/bin/python -B research/CROSSED-RETURN-20261214-001/profiles/passive.py
```
