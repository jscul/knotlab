# Independent assessment of two all-grown births after 66

None of the six archived readings at birth 66 admits the registered two-birth transfer. For the primary replacement, omitting birth 66 never restores either missing word. Each aligned return on the three other replacements also returns on a word the birth-66 reading already allowed. The other rotated returns have retained values incompatible with either excluded birth-66 word. These are failures of the necessary literal omission test, before any stronger payment or same-input requirement. The conclusion is bounded to these six prefixes and two successive births with all participants born during upper growth. [Frozen design](../../../proofs/GROWN-RECURSION-20261205-001P/GROWN-RECURSION-20261205-001P-P001_original_helpers/plan.md)

## Exact counts

| Replaced distinction | Exact 16→14 | Retained values agree with birth 66 | Both words return on omission | Both return through the aligned birth-66 words | Both aligned, neither bypasses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 48, primary | 54 | 54 | 0 | 0 | 0 |
| 45 | 36 | 16 | 36 | 16 | 0 |
| 44 | 30 | 12 | 30 | 12 | 0 |
| 46 | 30 | 12 | 30 | 12 | 0 |
| Rotated replacements | 96 | 40 | 96 | 40 | 0 |
| All four replacements | 150 | 94 | 96 | 40 | 0 |

The table counts a source, two written knots and a replacement slot once, regardless of how many pairs could pay the closing knot. Across all slots the 150 incidences represent **82 distinct source-and-two-knot histories** or **94 histories with each closing payer recorded separately**. The 96 rotated incidences come from **40 distinct histories**, with one payer each. All 40 have an aligned return with a bypass at some rotated replacement. In 32 of these histories, a different replacement has retained values incompatible with both birth-66 signs. The 56 incompatible cases count slot incidences and all 56 give literal returns. [Direct crosscheck](crosscheck.json)

The six sources expose 60 legal introductions on held pairs of upper-grown distinctions. They give 2,836 possible source/introduction/closing-knot histories and 2,940 possibilities with the closing payer recorded. Of those, 2,400 payer-labelled possibilities use a pair written by the introduction and absent beforehand. These denominators precede screening for a 16-word opening table. [Independent census](census.json.gz)

## Why the omission fails

For the primary replacement the common reading at birth 64 excludes `0100` and `1011` on `(45,47,44,46)`. In particular, setting `(45,44,46)` all equal to `d` forces `47=d`. All 54 exact primary histories lose `0000` and `1111` on `(45,49,44,46)` and close with `(a,47,49)` for `a` one of `44,45,46`. The old restriction still holds after omitting birth 66. Either returning word would require `a=47=49=d`, forbidden by that closing knot. This contradiction also covers payer aliases supplied solely by the introduction. [Direct crosscheck](crosscheck.json)

For a rotated example at the first source, the introduction `(44,45,49)` and closing knot `(45,47,49)` lose `0111` and `1000` on `(49,48,44,46)`. The pair `(45,49)` was first written by the introduction. In the birth-66 omission, the complete state `0x1f79399007fc1` returns `0111` through the older `1111` while `0x1d3039f407fc1` returns the same target through the already allowed older `0111`. The recorded model places distinction 0 at the least significant bit. This is a projection example. The literal bypass settles the registered omission test. [Witness record](crosscheck.json)

One way to see the restriction is to pin the new distinction at `s`. An introduction on `(u,v)` and a closure on `(p,q)` then require `(u≠s or v≠s)` and `(p≠s or q≠s)`. When the pairs share precisely `x`, this is the condition `x≠s or (both other names differ from s)`. In the primary cut the older reading fixes the relevant closing names at `s` before that condition is applied. This Boolean conditioning is an explanation of the obstruction on these prefixes. [Independent certificate](certificate.py)

## Reconciliation and authority

The independent census reconstructed both written knots and each possible payer from the six sealed birth-66 rosters. A second explicit SAT calculation activated the two not-all-equal clauses of a closing knot while keeping the newly introduced distinction free. It checked 9,402 post-tables, covering 9,702 slot and payer incidences. Comparison to the sealed producer receipt matched all six source digests, 24 source-and-slot rows, 240 opening tables, 150 exact slot histories and all 162 exact slot-and-payer incidences. It also matched both signs' literal and aligned return classes and bypass verdicts. No random offers were drawn. The receipt join made no SAT calls. [Independent crosscheck](crosscheck.json) · [Reconciliation](reconciliation.json)

The producer separately recorded introductions payable in all 23 comparison histories. The independent conclusion uses the necessary literal omission, so eligibility in the stronger payment histories cannot change the zero. This review leaves longer routes and other sources open. [Sealed producer receipt](../../../proofs/GROWN-RECURSION-20261205-001P/GROWN-RECURSION-20261205-001P-P001_original_helpers/result.json.gz)
