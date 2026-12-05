# Why the paid omission of birth 12 failed at birth 72

Any persistent source knot that kept the pair `(20,28)` held at birth 12, while freeing the real knot `(10,20,28)`, would fail the whole-stage gate by birth 72 on this history. The actual proposed birth had a payer. The failure came from two required mixed words. [Sealed history and comparison](../../../artifacts/PAID-AND-DEEP-REUSE-20261205-001/PAID-AND-DEEP-REUSE-20261205-001-E001_two_arms/summary/deep-7.json)

Write `a=10`, `b=20`, `g=28` and `x=42` in physical names. Birth 12 introduced `g` on the pair `(a,b)` already held by birth 11. Birth 59 introduced the fresh `x` on that same pair, writing `(a,b,x)`. Birth 72 wrote `(a,g,x)` on the pair `(a,x)` from birth 59. A source that kept `(b,g)` held must retain some written knot `(b,g,d)`. Whenever `a=x`, the two later knots force `b=g=1−a`. The donor then forces `d=a`. Thus the words `010` and `101` on `(a,d,x)` are impossible. The registered gate requires both mixed words on every triple of distinct names, including written triples. Additional retained knots cannot restore them. [Truth table and birth receipts](receipt.json)

| Word on `(a,d,x)` | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Full five-name assignments satisfying the three knots | 1 | 3 | 0 | 3 | 3 | 0 | 3 | 1 |

The donor requires three distinct names, so `d` differs from `b` and `g`. If `d=a`, the donor writes the omitted knot itself and excludes the two equal real words needed to free it. If `d=x`, the four-name relation permits all eight words on the old `(a,b,g)`, but this choice would require distinction 42 at birth 12. It first appears at 59. Any other old real name or fresh private source name is distinct from these later real distinctions. The registered identity map keeps old real names below 28 fixed, assigns private names 28 and 29, and maps real 28 and 42 to 30 and 44. A coincident numerical label in a different naming scheme would still represent distinct identities. [Four-name exceptions, source switch and checked name map](receipt.json)

In the chosen comparison `d=29`. Every signed word on `(10,29,44)` was feasible at 71. Exactly `010` and `101` disappeared when the paid history attempted 72. Full before states for those two words were `0xbfbd802f` and `0x1078ce8405fe`. In three separate static checks, omitting just `(20,29,30)`, just birth 59’s image `(10,20,44)`, or just birth 72’s image `(10,30,44)` restored all eight words. Each of the three knots is therefore necessary in the complete roster for the observed exclusion. Together they suffice, so they form its unique inclusion-minimal explanation. The receipt also checks every one- or two-knot subset and every way two distinct three-name knots can share names. [Complete signed states and deletion checks](receipt.json)

| Explanation or alternative | What the sealed history supports |
|---|---|
| Repaying the unused pair `(20,28)` | Decisive. Any genuine early donor for this pair meets the same obstruction. |
| Missing actual payment at 72 | All three records retain its drawn `(10,42)`, mapped to `(10,44)` in the paid comparison. |
| The choice of companion 6 | A different companion still leaves the obstruction whenever the early pair stays held and the omitted knot stays free. |
| Preserve only the payers actually drawn | A different comparison could dispense with `(20,28)`. All 60 actual payers through 72, and all 110 through 122, remained available with the original birth 12 deleted. Neither `(20,28)` nor `(10,28)` was drawn after 12. The bare deletion also admits both equal words on the omitted knot before and after 72. A separately funded introduction of `g` under this weaker condition remains untested. |

This diagnostic concerns one recorded source, its required pair, and these two later knots. The physical history accepted birth 72. The registered paid comparison stopped at its failed gate. The code reads sealed artifacts and reproduces the receipt with `.venv/bin/python -B research/PAID-AND-DEEP-REUSE-20261205-001/pair_obstruction/check.py`. [Replay code](check.py)
