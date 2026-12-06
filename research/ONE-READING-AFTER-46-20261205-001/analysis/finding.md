# What the birth-46 source permits

**No future reading that retains 29 and replaces one original in R=(3,4,29,25) can combine the two registered restorations.** The sole slot left by the source calculation replaces 29 itself. A different grown reading, actually formed at birth 58 on the archived seventh stream, does admit compatible restoring values while keeping its grown distinction. [Exact fork, controls and full assignments](fork.json)

## Two knots decide three slots

The original reading Q=(3,4,18,25) and the grown reading R both excluded `0110` and `1001`. In the deletion of 46, a later target restored exclusively through the first forbidden R word must have **29=1**. In either ancestral deletion the same orientation of Q forces **29=0**. This follows from two retained knots. Starting knot 21, (3,13,25), sees 3=25=0 and forces 13=1. Birth 46, (4,13,29), then sees 4=13=1 and forces 29=0. The other sign reverses each value. These two knots alone exclude precisely the two forbidden R words after 13 is forgotten. Each knot alone allows all 16. [Five-name truth table](fork.json)

If the new holder replaces 3, 4 or 25, the two remaining originals identify the compatible orientation of both earlier words. The required 29 values already disagree in the three deletions, even when their returning original inputs differ. Later writes can remove possibilities on old distinctions and cannot introduce one missing here.

Birth 46 was the first stage to set this polarity in the ancestral deletions. Immediately before it the D-deleted original `0xbfe032` had the two full states `0xc60bfe032` and `0xc40bfe032`, differing only at 29. The J-deleted original `0x97ee30` had `0xc3897ee30` and `0xc1897ee30`. The first state of each pair violates 46, the second satisfies it. Complementing all 39 bits checks the opposite sign. D is the deletion of starting knot (4,13,21), and J is the deletion of birth 20, (14,23,28).

| Replaced position of R | Retained coordinates | Future target words meeting the source conditions |
|---|---|---|
| 3 | 4, 29, 25 | None |
| 4 | 3, 29, 25 | None |
| 29 | 3, 4, 25 | `0100/1011` and `0110/1001` |
| 25 | 3, 4, 29 | None |

For each orientation, 24 original inputs return on R when 46 is removed. Exactly 17 survive intact and must change 29. For example, input `0x7bf3` admits `0x13a0007bf3` with 29=1 in the omission and `0x780007bf3` with 29=0 intact. D returns one different original and J returns two on the forbidden Q word. On each such input 29=0. If the future target replaces 29, it forgets this difference. Its three retained names then belong to the original input, so any future missing target word would also force the new holder **h** to reverse on every immediate returning input that survives intact. The receipt treats h as an unbound bit. No future offer or growth state is supplied by that convention. [Complete signed input sets per slot](fork.json)

## A formed alternative with compatible signed inputs

At 46 we tested every replacement of one slot of Q by each of the 12 existing grown distinctions, 48 choices. Exactly two passed from 16 to 14 words. The reading on 31 was the only alternative at that birth. It permitted the required values in both ancestor cuts, but all seven of its returning original inputs per sign had disappeared. Retaining additional laws cannot recover those intact inputs. Its reading changed when 46 was written even though 31 was absent from the written knot.

| Source | Missing words | Immediate returns per sign | Returning originals still intact | D / J originals also permitting the forbidden source word on forbidden Q |
|---|---|---:|---:|---:|
| 46 on (3,4,29,25) | `0110/1001` | 24 | 17 | 0 / 0 |
| 46 on (3,4,31,25) | `0100/1011` | 7 | 0 | 1 / 2 |
| 58 on (3,4,44,25) | `0110/1001` | 12 | 12 | 1 / 2 |

The old seventh stream introduced 44 at 56 on (6,20,44) and used it at 58 on (6,15,44). That second birth newly formed the reading on 44. Original `0xfad3` admits full assignment `0x11079000fad3` with 44=1 when 58 is removed and `0x1079000fad3` with 44=0 intact. These two assignments differ only at 44. The ancestral originals `0xbfe032` after deleting D and `0x97ee30`, `0x9fee30` after deleting J admit 44=1 on Q=`0110`, and also admit 44=0. Complementation gives the second sign.

Consequently each original-slot replacement of the birth-58 reading passes this particular signed compatibility test while retaining 44. In slot order 0, 1, 3, the complementary candidate pairs are respectively `0001/1110` or `0110/1001`, `0010/1101` or `0110/1001`, and `0110/1001` or `0111/1000`. This is eligibility for a different source. Under the prior experiment's stricter intermediate definition, birth 58 had seven returns per sign when 46 was deleted, all on original inputs absent intact. Its joint 24/46 omission also retained ten returns after Q was reimposed. [Earlier strict comparison](../../FREE-FROM-BIRTH-24-20261205-001/decision.md)

## Actual positive and adverse comparisons

On the same layer, old birth 77 produced both effects on separate readings. On (3,4,29,44) the immediate deletion returned 16 originals per sign and 13 could keep 44 in an intact state by reversing 29. Neither ancestral deletion restored that target. On (44,4,29,25), D and J restored one and two originals per sign, exclusively through Q, but deleting 46 restored zero. On the independent earlier layer, birth 114 achieved both effects on (60,1,45,10). All 32 immediately restored originals per sign could keep 60 and reverse 45 in the intact history. D and J separately restored six and two originals and reinstating their Q restriction removed every return. These are the three historical controls replayed from their literal rosters. [Signed controls and witness states](fork.json)

The source calculation uses the frozen 34-knot starting layer and the archived physical prefix through 46 with digest `559a2caaec74abb867b9374a4ae2b321952e80febce3a52e37a8deb88ee9d1c1`. The historical comparisons read the named births 58, 77 and 114. Runtime was 0.10 seconds at approximately 27 MiB on one process.

```sh
.venv/bin/python -B research/ONE-READING-AFTER-46-20261205-001/analysis/fork.py --write
```
