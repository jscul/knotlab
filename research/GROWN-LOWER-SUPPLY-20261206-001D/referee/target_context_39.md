# Loss of the nominated original word at 39 names

The earlier A closings exclude the nominated original word `F` and its complement in **1,840,979 of 3,127,874 physical signed spellings (58.86%)** in the complete catalogue for the 39-name lower. The other **1,286,895** admit a complete original in both signs after imposing those earlier exclusions.

The third registered original trajectory, stream 2 with seed `8199010456300486550`, supplies the fixed 39-name lower. A physical spelling specifies two four-cause parents, their eight designated lower cuts and a signed word `F` on the retained original names `E`. The complement counts with the same spelling. Every row in this catalogue has a complete original satisfying `F` and another satisfying its complement. Every row also has *some* impossible word on `E` in the unaltered lower. [Frozen comparison](../preregistration.md) · [Complete catalogue](../group_distance.md)

Each entry gives the number losing `F` over the number of signed physical spellings in that cell. The minimum counts lower knot steps between any actual hidden feeder of one parent and any actual hidden feeder of the other. Zero means a shared feeder. “No rows” means the denominator is zero.

| Minimum lower knot steps | Two A parents | One A, one C | Two C parents | All families |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1,100 / 1,620 | No rows | No rows | 1,100 / 1,620 |
| 1 | 1,507,201 / 2,219,072 | 276,628 / 708,321 | 0 / 55,959 | 1,783,829 / 2,983,352 |
| 2 | 40,682 / 98,916 | 15,368 / 40,960 | 0 / 3,026 | 56,050 / 142,902 |
| **All** | **1,548,983 / 2,319,608** | **291,996 / 749,281** | **0 / 58,985** | **1,840,979 / 3,127,874** |

Each parent of form A must retain an earlier closing that excludes a complementary pair on its old measured originals. At `F`, all retained names of this earlier word already have their nominated signs. The earlier exclusion therefore requires the single replaced original to have its opposite sign. In the canonical spelling each replaced original was measured as one. With two A parents, each replaced name must take zero on the **same** complete original extending `F`. The opposite parent may already assign one to that name. Even when either name can be zero separately, the pair of zeros can remain impossible. The negative sign complements every pin, including the required replacements. A C parent introduces no older all-original exclusion of this kind. [A-parent gate](../../../experiments/GROWN-LOWER-SUPPLY-20261206-001C/GROWN-LOWER-SUPPLY-20261206-001C-E001_paid_top/readout.py) · [Cofactor referee](proof_a_viability.md)

In **1,790,933** spellings a single A parent's exclusion suffices. In the other **50,046** failing spellings both parents are A, each reversal is possible separately, and the two reversals cannot hold on one complete original. These comprise **49,998** at one step and **48** at two steps. All **58,985** C/C spellings pass this test vacuously.

Failure of this simultaneous original cofactor proves that retaining the required earlier A closings already excludes the nominated word before a final enclosing birth. A surviving cofactor is a complete original compatible with the required earlier exclusions. A concrete upper spelling can exclude additional originals or fail its legal offers. Before its birth the prospective grown letter `h` has no physical value on the lower. Adding a formally free variable to an original table would merely duplicate every admitted entry. Whether both signs of the *actual* grown letter are available before the final closing must be checked after its actual preparation write. [Physical comparison](paid.md)

## The 34-name catalogue and five sampled rosters

On the 34-name lower from stream 1, all 12 signed spellings had A parents on both sides and minimum one. In every spelling either parent's own earlier closing sufficed to exclude `F`. All 12 also lacked some other word on the original panel before any earlier closing was imposed. The 15 attained smaller first-of-size cells and the other two 34-name cells each have zero signed spellings and an undefined conditional fraction. [Complete 34-name catalogue](complete_34.json.gz) · [Smaller denominators](reading.md)

The five comparison rosters each had eight million nominal draws in the original study. The table counts signed draws, including repeats. Each of those draws admitted `F` and its complement on the unaltered original lower. The last column counts the cases in which *every* word on the original panel was initially present and then the nominated word was excluded by the earlier A closings.

| Registered original roster | Signed draws | Some original word already absent | Earlier A excludes `F` | `F` survives earlier A | Initially full panel, then `F` lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stream 0, 39 names | 827 | 827 | 711 | 116 | 0 |
| Stream 0, 51 names | 3,936 | 3,921 | 1,797 | 2,139 | 8 |
| Stream 2, 51 names | 1,079 | 1,079 | 623 | 456 | 0 |
| Stream 2, thinned to 80 | 4,995 | 4,199 | 1,701 | 3,294 | 184 |
| Stream 0, thinned to 81 | 4,325 | 4,255 | 1,006 | 3,319 | 17 |

The recheck agreed with the archived `A_old_context_both_signs_live` field for all 15,162 signed draws. The sampled 39-name original is on stream 0. The complete 39-name enumeration above uses stream 2. The samples at later sizes on one stream share original history. [Registered samples](../../../experiments/GROWN-LOWER-SUPPLY-20261206-001D/GROWN-LOWER-SUPPLY-20261206-001D-E001_older_words/sample_distance_runs.json)

## Reproduction

The verifier reconstructs the frozen list of physical parents and its order, authenticates the 32-byte spelling records, and reads every record once. It groups records with the same retained signs, both actual replaced names and the same minimum number of lower knot steps. A solver queries the original knots at the nominated word and at the required simultaneous reversal, in both global signs. The table restores each group's full physical count. A separate command adds the two explicit forbidden-word clauses for each A parent directly and checks both signs on the released complete-catalogue examples. [Frozen ordering and validator](../../../experiments/GROWN-LOWER-SUPPLY-20261206-001D/GROWN-LOWER-SUPPLY-20261206-001D-E001_older_words/group_distance_validate.py) · [Independent comparison](target_context_39.py) · [Machine counts, source checksums and price](target_context_39.json)

Preparation took 71.75 CPU seconds. Pricing 32,768 rows took 0.0499 CPU seconds and projected 4.77 seconds for the full tally after preparation. The complete 39-name run took 78.14 CPU seconds using 196,364 different combinations of signs, replaced names and step counts. Rechecking 34 and all five archived samples brought total CPU time to 623.63 seconds on one CPU.

```sh
.venv/bin/python -B research/GROWN-LOWER-SUPPLY-20261206-001D/referee/target_context_39.py
.venv/bin/python -B research/GROWN-LOWER-SUPPLY-20261206-001D/referee/target_context_39.py --verify-examples
```
