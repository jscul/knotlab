# When the loss becomes possible and when it occurs

Read `00111` in the order (0,5,10,15,19). It assigns 0 to 0 and 5 and assigns 1 to 10, 15 and 19. Only those five values are fixed. A word in the table gives the values of (27,30) in that order once both distinctions exist. The full prefix tables give a complete state for each available word. [Literal prefix replay](timing.json)

| Stage | Intact | Omit birth 25 | Omit starting knot 29 |
| --- | --- | --- | --- |
| 0 through 3 | 27 and 30 absent | Same | 27 and 30 absent |
| 4 through 18 | 27 can be 0 or 1. 30 is absent. | Same | Same |
| 19 through 24 | 00, 10 | Same | 00, 01, 10, 11 |
| 25 and 26 | 10 | 00, 10 | 01, 10, 11 |
| 27 | Outer word excluded | 00 | 01 |

Birth 25 first excludes the value 27=0 needed by the eventual birth 27. The outer word still has a completion through birth 26. Birth 26 has values 0 and 1 on distinctions 0 and 10, so it accepts either value of 30 on this word. Birth 27, (15,19,27), sees 15=19=1 and requires 27=0. The intact outer word first disappears at 27. Omitting 27 leaves the hidden word 10. Replacing every bit by its complement gives the same timing for `11000`, for which birth 27 requires 27=1. [Both signed timelines](timing.json)

## How the starting knot reaches 30

Starting knot 29, (6,15,19), fixes 6 to 0 at stage 0. Original distinction 25 can take either value through birth 14. At birth 15 it first becomes fixed to 1. The starting-knot omission keeps both values of 25 available there. [Exact original-value tests](timing.json)

To see why, suppose 25 were 0. With 6=0, birth 2 forces 14=1. Birth 3 forces 8=0. Birth 6 then forces 4=1 and birth 9 forces 13=0. Birth 15 sees 14=15=1 and forces 21=0. The starting knot (5,13,21) would have all three values equal to 0. Birth 19, (15,25,30), therefore introduces 30 already fixed to 0. The starting-knot omission allows both values of 30 at its introduction. This is the first change in the measured hidden values due to the omission. The omission first changes whether the later law can accept a completion at birth 25. [Checked deductions and full witnesses](timing.json)

## Donor growth and payment

The original donor grew (6,15,19) as its 57th retained knot before thinning. It was the 14th retained knot of the second attempt at unit index 2. Thinning kept it at zero-based starting index 29. The intervention removes it from stage 0, when the thinned donor is supplied to the upper history. On the fixed outer word this already admits additional complete original assignments. [Independently regenerated donor order](../REPEAT-FREE-USE-20261204-001/independent/origin_replay.json)

The pair (15,19) pays for birth 27 intact and under either credited omission. When starting knot 29 is removed, birth 3 still supplies that pair to birth 27. Birth 3 itself loses its recorded payment on (15,19) and can use (8,15), held by starting knots 26 and 27. The retained chronology passes the unconditioned growth gates with that alternate payment. The birth-25 omission preserves every recorded payment. [Signed timelines and sealed payment replay](timing.json)
