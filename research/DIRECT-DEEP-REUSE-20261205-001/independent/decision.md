# Independent replay of the direct deeper-use sample

| Scope | Verdict | Why |
| --- | --- | --- |
| Full paid direct reuse | **Status:** Failed | All eight 96-birth continuation windows ended without a qualifying case |
| Same-input reuse across three single omissions | No case | The only three exclusive restorations were indirect and erased all eight supporting originals |
| Direct reuse with two exclusive omissions | Six readings | Five restored under M and J. One restored under D and J with all 68 originals surviving |
| G18 Comparing growth laws | Obstruction learned | A second physical birth can recover the source restriction while an earlier genuine paying pair still depends on the first birth |

The replay independently regenerated all eight first-attempt donors, checked the 195 archived rosters and found no typed equivalence among the 28 new donor comparisons. Every source reached its first eligible tuple in the order of birth, original reading, omitted starting knot and grown distinction. The 162 source births produced 5,047 original four-name knots and 17,144 restoring choices of such a reading and a starting knot. At reached ranks, 220 grown operands were examined and 41 complementary pairs passed the literal J source omission. Eight sources passed both the old private comparisons and the smaller-endpoint J comparison, at births 34, 10, 22, 23, 13, 11, 18 and 31. The source seal contained no continuation. [Donors](donors_verified.json) · [Formation](formation_verified.json)

All eight groups reached 96 more accepted births. The independent check covered 62,284 before-and-after readings, 3,112 direct reading opportunities, 116 complementary losses at 59 physical births, and 696 signed single-omission cells. The 75 direct losses span 51 physical births in eight groups. Forty-nine direct losses have a new 16-to-14 relation and full original input survival. Zero direct or indirect losses have both same-input survival and three exclusive single restorations. The whole physical tapes, including enrollment, contain 930 accepts, 1,874 gate refusals and 264 repeats. Every held payer and refusal was checked under the native proposer. [Later replay](later_verified.json) · [Aggregate and native source checks](aggregate_verified.json)

| Near case | Actual physical result | Independent payment result |
| --- | --- | --- |
| Group 5, birth 75 | Indirect 16-to-14 loss on `(6,7,18,37)`. Each of M, D and J restores both signs exclusively. Zero of four supporting originals per sign survives | The fixed J comparator passes through 75. The M-omitted comparison has already lost a payer at 38 |
| Group 6, birth 99 | Direct 16-to-14 loss of `0111` and `1000` on `(0,1,45,10)`. All 34 originals on each sign survive. D and J restore exclusively. M alone cannot restore either | All four existing comparison chronologies and the exact drawn payer `(42,45)` pass through 99 |

The fixed smaller-endpoint J comparator stays lawful through the cap in groups 0, 6 and 7. Each of the other five first loses an exactly drawn payer. The archival rehearsals checked both paid indirect reuse at birth 101 and the direct birth-29 reading whose restorations survive the two source exclusions. A separate small example retained the drawn payer and the full real projection while failing its whole-stage gate on a word that included the private distinction. [Chronological replay](later_verified.json) · [Archived and synthetic calibrations](calibration.json)

## Retrospective group-6 diagnostic

With source birth 18 removed, birth 22 `(6,13,21)` is the first to exclude both old Q words `0101` and `1010` on `(0,1,6,10)` again. Keeping birth 99 and removing only 18 or only 22 leaves both target words absent. Removing both returns the signed target words and each requires the corresponding old excluded Q word. The full signed witnesses violate both removed knots and preserve D, J, N and every other physical law. Both words again disappear on reimposing only the earlier two Q exclusions. [Independent signed diagnostic](joint_omissions_diagnostic.json)

The static deletion has a separate chronological limit. With 18 skipped and 22 still in the future, the first retained offer that cannot be paid is birth 20 `(3,13,28)`. Its actual drawn pair `(3,28)` was held only by birth 18 `(3,7,28)`. Neither of the other two pairs is held. All 18 earlier retained steps pass the unpinned gates. This explains why matching the original signed table and preserving the observed order require two separate checks. [Independent chronological diagnostic](joint_omissions_diagnostic.json)

The following uses the independent Glucose reading and gate checks, the archived donor generator and deterministic proposal replay. All scored inputs come from the four Git seals named by the script.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
audit_dir=research/DIRECT-DEEP-REUSE-20261205-001/independent
for study_phase in donors formation later aggregate; do
  .venv/bin/python -B "$audit_dir/run_b373.py" "$study_phase"
done
.venv/bin/python -B "$audit_dir/actual_comparison.py"
.venv/bin/python -B "$audit_dir/joint_omissions_diagnostic.py"
```

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Explain the closest direct miss | 2/3 · Locates the second physical restriction | 3/3 · Exact signed and payer checks | Replay the two omissions through the first failure → complete | Completed |

**STOP.** The fixed sample is exhausted. The group-6 diagnostic establishes a second restriction and a lost payer on that recorded history.

**Corrections:** None to the registered endpoint or the group-6 static diagnostic.

**Goals:** G18 gains a finite example of a direct later loss that is preserved under either individual source removal and releases under both, together with its first historical payment obstruction.

**Assumptions:** The eight-group result is conditional on the registered 0.9 existing-name weighting, fresh donor seeds and accepted-birth limits.

**Scaffolds:** The source order, all-support requirement and fixed private comparisons specify the measured population and endpoint.
