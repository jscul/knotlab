# Independent replay of further use after birth 51

| Scope | Verdict | Why |
| --- | --- | --- |
| Paid direct use of the birth-51 reading | **Status:** Failed | All eight fixed continuations completed 96 accepted births |
| Full local physical use | One | Group 2 birth 101 changes a four-name reading from 16 to 14, preserves 18/18 originals per sign and needs birth 51 |
| Earlier payment | Obstruction learned | Both the literal omission and the fresh-pair null lose the exact drawn payer at birth 75 |
| G18 Comparing growth laws | Capability gained | The fixed local reading has a further direct physical use on the same original inputs and retained values |

The independent replay recovered the archived actual prefix of 51 births after 149 raw draws. The first lawful fresh-pair comparison uses original pair `(4,6)`, rank seven of 30 eligible pairs. Both source writes and comparison forks pass the whole-stage gate. Their projections preserve every complete real state and their real payer inventories agree with the respective actual and literal-omission rosters. [Fixed parent and paid fork](frozen_matched_parent.json)

Each suffix was replayed independently with its own registered seed. The eight 96-birth windows contain 2,954 raw draws, 768 accepts, 2,041 gate refusals and 145 repeats. The audit checked 92,360 four-name readings, including 3,804 direct opportunities. All 44 complementary losses at 23 physical births have the 16-to-14 form. Twenty-two of them are direct, at 17 physical births. The canonical checker agrees on the fixed source and all 44 changed readings. Five readings restore both signs exclusively through R in the literal 51 cut. The four indirect readings have no surviving original inputs at the required sibling. [Whole-window receipts](further_checked.json) · [Canonical and complete-state checks](aggregate_checked.json)

At group 2 birth 101, `(9,34,46)` on payer `(9,34)` removes `0011` and `1100` from `(0,3,32,46)`. Holder 46 first appeared in this suffix at birth 71. All 18 original inputs per sign retain the same value of grown 32, the same other retained values and the opposite value of 46. Erasing 51 restores both target signs on eight further original inputs per sign, disjoint from the supporting originals. Adding only the two old R exclusions removes every restoration. The distinct birth-55 case preserves 28 originals per sign and releases 12 in the literal 51 cut, with allowed-R bypasses `1010` and `0101`. [Group 2 exact cohorts and signed models](group_2_near_cases.json)

The fixed comparison used the actual drawn payer at every retained step. At birth 75, `(6,19,32)` draws `(19,32)`. Its only donor in the actual preceding roster is birth 51, zero-based index 82. The null and bare omission have no donor for that pair. Starting knot `(6,17,19)` at index 23 still holds the alternate `(6,19)`. The stronger ancestral case also fails. In the separate M/K and J cuts, at birth 79 the R signs `0010` and `1101` force birth 80's operands `(16,25,33)` to `111` and `000` respectively. The new law excludes both. The D and 51 cuts retain a mixed word for each sign. [Birth-75 payer provenance](group_2_near_cases.json) · [Signed ancestral timing at births 79 and 80](ancestral_timing.json)

Both changed-32 readings occur at group 6 birth 90 and are indirect. For holder 37, 10 of 25 originals per sign remain possible by changing 32, with both holder values available. For holder 46, 16 of 31 originals per sign remain possible by changing 32, with only the old holder value available. Each reading erases 15 originals per sign. In each case zero originals have a sibling with the retained 32 fixed. [Exact changed-32 classes](aggregate_checked.json)

All eight true private histories reach the cap. Seven nulls lose an exact payer. Group 1's bare omission reaches the cap, and its null fails the whole-stage test at 75 while retaining the payer. On the private word `001` of `(40,41,42)`, the sponsor and substitute force 4 and 32 to be 1. The new mapped knot `(4,32,42)` then reads `111`. Complementation gives the other missing required word. [Null gate explanation](aggregate_checked.json)

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
audit_dir=research/REQUEST-AND-FURTHER-USE-20261205-001/independent_further
.venv/bin/python -B "$audit_dir/calibration.py"
.venv/bin/python -B "$audit_dir/run_b376.py" verify
.venv/bin/python -B "$audit_dir/run_b376.py" aggregate
.venv/bin/python -B "$audit_dir/near_group2.py"
.venv/bin/python -B "$audit_dir/ancestral_timing.py"
```

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Explain the local case's earlier ancestry and payment failures | 2/3 · Separates two exact obstructions | 3/3 · Complete signed and payer certificates | Replay the payer at 75 and the R restriction from 79 to 80 → complete | Completed |

**STOP.** The eight conditional windows exhausted their registered bounds. The local physical use retains its exact supporting originals, with a separate earlier payment failure and an earlier closure in two ancestral cuts.

**Corrections:** None to the recorded further-use outcome.

**Goals:** G18 gains a finite direct further use and exact payer and ancestral closure results on a fixed parent.

**Assumptions:** The experiment conditions on the single archived birth-51 stage, the eight suffix seeds and the 0.9 existing-name weighting.

**Scaffolds:** The fixed R observation, exact over-suffix payer requirement and matched fresh pair specify the measured endpoint.
