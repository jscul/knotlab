# One starting knot and two later births uniquely explain the sixth stream’s reading

**Starting knot (3,13,25), birth 46 on (4,13,29), and birth 77 on (25,29,50) are the unique inclusion-minimal subset of the 111 actual knots sufficient to exclude `0111` and `1000` on (3,4,29,50).** This retrospective attribution uses the sixth continuation from birth 46, seed 202612052385005. The designated starting knot in the prospective test was a different one, (4,13,21). [Complete single-deletion and signed-state receipt](core.json)

On `0111`, 4=29=1 forces 13=0 at 46. Since 29=50=1, birth 77 forces 25=0. The starting knot would then have 3=13=25=0. The other sign reverses all values. Enumerating all 64 assignments on these six distinctions shows that the three laws allow every other target word. Each of their seven proper subsets allows all 16. The finite knot checker confirms that forgetting any one target distinction leaves the other three free. [Truth table for each subset](core.json)

This also settles uniqueness in the full history. Removing any one of the three from the intact roster restores both words. Therefore every sufficient subset must contain all three. Those three already suffice. The other 33 starting knots and 75 upper knots retain the exclusion upon each single deletion. This sufficiency concerns allowed states on named distinctions. Other births introduced those names and paid for the physical writes.

## Complete original inputs

Counts are per sign. Reimposing Q forbids `0110/1001` on (3,4,18,25); reimposing R forbids those words on (3,4,29,25).

| Single omission | Original inputs returning | Returned inputs still possible intact | Returning after Q alone is reimposed | Returning after R alone is reimposed |
|---|---:|---:|---:|---:|
| Starting knot (3,13,25) | 69 | 0 | 29 | 0 |
| Birth 46 | 12 | 9 | 12 | 0 |
| Birth 77 | 89 | 89 | 89 | 89 |

On `0111`, deleting the starting knot permits only 000 on that knot. All three of its distinctions are original, so none of those 69 original inputs can survive intact. Forty read forbidden Q word `0110`, and the other 29 read allowed word `0100`. They all read `0110` on R because 77 fixes 25=0. This explains why reimposing R always works for the lower deletion and why Q alone does not. Deleting the designated starting knot or birth 20 restores zero. [Complete original identities under both signs](core.json)

Of the 12 inputs returned by omitting 46, nine can keep the returned value of 50 with every physical knot reinstated. On every one of these nine, 29 must reverse, even when 50 is released. For original `0x7ff1`, an omitted-46 state is `0xc0087b8007ff1` with (29,50)=11, and an intact state is `0xe218f98007ff1` with (29,50)=01. All 89 pre-77 originals keep the target’s sibling with only 50 changed within the reading. [Literal paired assignments](core.json)

## Gate and payment

Deleting starting index 21 left **all 78 supplied rosters faithful**, from the reduced starting layer through the recorded birth 77. The first 31 actual births still had their drawn payer. At birth 32, (13,25,29) drew (13,25) from the deleted knot, its sole donor. Its other two pairs, (13,29) and (25,29), were also absent. Changing an earlier payer while retaining each written knot cannot change this fact. If birth 32 is supplied anyway, it is the sole donor of the actual pair at both 46 and 77. The assigned payment fails at 32, while the static deletion still has the exact signed returns above. [Every gate and recorded payer](payment.json)

The inherited paid starting-knot comparison requires the omitted starting knot to be reintroduced before birth 24 in its compensated arm, before trying the supplement for a requested pair. At that point the deletion leaves **none** of (3,13), (3,25) or (13,25) held. This alternate lower knot therefore cannot enter that inherited comparison. The earlier paid true/neutral comparison for removing **46** did reach 77. A fresh payment design for removing the alternate starting knot would answer a separate question. [Source-payment check](payment.json) · [Inherited repayment rule](../../PROSPECTIVE-LOWER-REUSE-20261205-001/preregistration.md)

Reproduce the static and chronological checks from the repository root.

```sh
d=research/ONE-READING-AFTER-46-20261205-001/alternate_lower
.venv/bin/python -B "$d/core.py" --write
.venv/bin/python -B "$d/payment.py" --write
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'x3 x13 x25; ~x3 ~x13 ~x25; x4 x13 x29; ~x4 ~x13 ~x29; x25 x29 x50; ~x25 ~x29 ~x50' --loops x3 x4 x29 --contact x50 --witnesses x13 x25 --json
```
