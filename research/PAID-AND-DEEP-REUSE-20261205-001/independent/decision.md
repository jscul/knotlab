# Independent replay of the two free-growth samples

| Scope | Verdict | Why |
| --- | --- | --- |
| Revised-payment sample | **Status:** Successful | Group 3 preserved all 23 original inputs on each sign at birth 92 |
| Earlier grown distinction sample | **Status:** Failed | One three-omission reading passed physically, with an earlier gate failure in the paid comparison |
| Payment repair | Obstruction learned | The ordinary comparison also passed the winner. An extra private knot can cause a later gate failure |
| G18 Comparing growth laws | Capability gained | A fresh lower layer and actual upper sequence give a paid direct reuse with complete original input survival |

The replay checked all 17 lower attempts, 16 selected layers of 31–35 knots, all 179 archived comparisons per selected layer, and all 120 pairwise comparisons among the new layers. None of the 120 pairs was isomorphic under the registered typed relabelling. All 16 upper sources were selected before a continuation was recorded. The revised-payment sample enrolled at births 1–2 and the earlier-distinction sample at births 13–29. [Donors](donors_verified.json) · [Revised-payment formation](formation_paid_verified.json) · [Earlier-distinction formation](formation_deep_verified.json)

The revised-payment formation scan verified 219 new four-name knots, 569 pairs of a new knot and a restoring starting omission, and 69 source attempts. Exactly ten attempted pairs were missing one payer. Eight enrolled and two could not pay the real source after the starting omission. The earlier-distinction scan found 6,942 new four-name knots and 26,202 pairs with a restoring starting omission. In the reached order 24,259 such pairs were considered, with 149 earlier-grown operands tested and 13 signed pairs restored by removing their introducing birth. The private referee checks private source eligibility and the separate funded comparisons. [Revised-payment details](formation_details_paid.json.gz) · [Earlier-distinction details](formation_details_deep.json.gz)

| Reached continuation | Later accepted births | Before/after readings | Complementary losses | Signed physical omission cells |
| --- | ---: | ---: | ---: | ---: |
| Revised payment, groups 0–3 | 378 | 19,900 | 45 | 180 |
| Earlier grown distinction, groups 0–7 | 768 | 66,868 | 135 | 810 |

The independent Glucose replay regenerated every raw proposal in the reached tapes from its registered upper seed. It checked 3,101 refusals, every accepted pair, and every accepted whole-stage gate, with exact gates on endpoints and preceding equal-word witnesses for later writes on already-held distinctions. It enumerated original input identities in each lost sector by blocking only the original values. The paid group-3 window stops at the winning birth. Four paid groups were enrolled and their continuation windows remained unopened. [Revised-payment reuse](later_paid_verified.json) · [Earlier-distinction reuse](later_deep_verified.json)

At group 3 birth 92, `(5,22,46)` removes `0001` and `1110` from `(2,46,10,13)`. Either the source birth or the named starting omission restores both words. The two exclusions from the source reading alone exclude them again in both cuts. Each of the 46 full original inputs survives with the same three retained values and the opposite value of 46. Both payment comparisons pass using `(5,22)`. The initially missing pair `(2,21)` recurs at birth 40, paid by `(11,21)` even in the starting omission. Birth 65 can then spend `(2,21)` in the ordinary comparison. [Signed states](later_paid_3_verified.json.gz) · [Payment boundaries](payment_boundaries.json)

Three deep readings have an exclusive restoration when their earlier introducing birth is omitted. In group 3 birth 65, neither of the other two cuts restores the target, and 82 of 82 original inputs survive per sign. In group 6 birth 113, the source cut gives no restoration and the starting cut has a bypass, with 12 of 12 inputs surviving per sign. Group 7 birth 101 is exclusive in all three cuts. It removes `0101` and `1010` from `(1,8,9,35)`, with five of five original inputs per sign surviving. The physical offer is `(4,33,60)`, so the use is indirect. The earlier introducing birth was 12, `(10,20,28)`. [Exact deep readings](later_deep_verified.json) · [Group 7 signed states](later_deep_7_verified.json.gz)

The group-7 neutral comparison first fails at birth 72 with its payer still available. The unconditioned word `010` on `(10,29,44)` forces 30 to be 1 via the translated birth 72, then 20 to be 0 via the neutral knot `(20,29,30)`. Translated birth 59 `(10,20,44)` is then all zero. This proof applies to every companion in the registered template. In paid group 1, two compensation knots force 1 and 23 to be 1 on the private word `001` at `(10,30,33)`. Translated birth 59 `(1,23,33)` is then all one. The ordinary comparison at that birth passes. Both failures follow by literal elimination of forced values. Preservation of every old state can coexist with an unavailable required word on a reading that includes a private distinction. [Payment boundaries](payment_boundaries.json)

The canonical checker confirms the sixteen selected source relations and the four decisive later relations. The exact paid and deep tables, individual proof checks, and code are reproducible from the repository root with the following commands. [Canonical check](native_checks.json)

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
audit_dir=research/PAID-AND-DEEP-REUSE-20261205-001/independent
donor_seal=f96a9d6960e9e2ee0bbd2278d9a811a7cbaab7ff
formation_seal=3ff6930aca9081dce3c02046c24b0a9a065f8067
.venv/bin/python -B "$audit_dir/audit_phases.py" donors --donors "$donor_seal"
for comparison_arm in paid deep; do
  .venv/bin/python -B "$audit_dir/audit_phases.py" formation --arm "$comparison_arm" --donors "$donor_seal" --enrollment "$formation_seal"
done
.venv/bin/python -B "$audit_dir/audit_later.py" paid --donors "$donor_seal" --enrollment "$formation_seal" --terminal d12c64d86ade55352cd094408544f6138c171104
.venv/bin/python -B "$audit_dir/audit_later.py" deep --donors "$donor_seal" --enrollment "$formation_seal" --terminal c2b08e02c07b3114dd287c3e85d60734d93c67c6
.venv/bin/python -B "$audit_dir/control_fixture.py"
.venv/bin/python -B "$audit_dir/payment_boundaries.py"
.venv/bin/python -B "$audit_dir/native_checks.py"
```

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Explain the neutral comparison's first lost word | 2/3 · Separates state preservation from valid growth | 3/3 · Exact three-knot proof | Verify both signs at births 71 and 72 → complete | Alternative · completed in this replay |

**STOP.** The registered paid stop and deep exhaustion agree with the sealed records. The independently verified group-7 failure concerns the fixed neutral construction and preserves the physical three-omission result.

**Corrections:** No outcome correction from the independent replay. Reimposition in the signed audit means adding back the two source exclusions, as the frozen contract stipulates.

**Goals:** G18 gains a prospective paid, direct later reading with exact input survival and an exact obstruction in a deeper comparison.

**Assumptions:** These counts are conditional on the registered seeds, starting roster rule and 0.9 existing-name weighting.

**Scaffolds:** Both private comparison constructions, the chronological comparison protocol and the ordering of the measured words are supplied by the frozen design.
