# One paid meeting combines two choices and changes a later offer

The same named construction works for all four input pairs. There are four disjoint proposed meetings `J`. Exactly one is legal, and it is paid. That payment suppresses one competing later vote. The other vote is paid and gives the corresponding sole public report. The report shortens one of its two output rail groups. Two such paid child reports supply the same construction above them. [Named two-input histories](results.json)

## The paid meeting and its use

From the seed, one double and two sets of three crosses issue four mixed sixes and leave four mixed triples. For each of two inputs, using its own triple, choose which of two sixes `P0,P1` loses its first name. The requests have disjoint names and can be paid in any combination of one per input. In each rail pair, cross slots 2 and 3 in order to issue `F,T`. Double slots 5 and 6 of `P1` for `D0` and the same slots of `P0` for `D1`. The six `D` matching the input can meet the continuing part.

Double the first and second pairs in each of the two `D` sixes on the left. This issues four sixes `A[l,r]`, with `l,r` taking values 0 and 1. The proposal `J[l,r]` crosses slot 1 of `A[l,r]` with slot `1+l` of the right `D[r]`. For each cell, double its original slots 3 and 4, double slots 5 and 6, then cross slot 1 of those two receipts. The final cross issues `K[l,r]`. These twelve decoder payments and all their named inputs are fixed regardless of `J`. The vote takes the first name of `K[l,r]` against slot 1 of the receiver `O[l xor (1−r)]`. The two untouched groups `F,T` of the left conversion are the receivers `O0,O1`. Convert the receivers by the same four operations and pay the sole report.

| Inputs | Sole `J` at birth 22 | Voting cell | Actual vote at birth 35 | Sole report at birth 40 |
| --- | --- | --- | --- | --- |
| `00` | `(2048,2036)` | `01` | `(2126,2000)` | `0`, `(2204,2192)` |
| `01` | `(2054,2042)` | `00` | `(2108,2006)` | `1`, `(2210,2198)` |
| `10` | `(2060,2037)` | `11` | `(2162,2006)` | `1`, `(2210,2198)` |
| `11` | `(2066,2043)` | `10` | `(2144,2000)` | `0`, `(2204,2192)` |

Withholding just `J` leaves both votes on the active left row legal jointly in either order. Either single vote still yields its corresponding paid report. With neither vote, both public reports pass. With both votes, both reports are refused. The actual vote stays legal on withholding `J`, and its actual rival returns. Withholding either initial report opens its second `J` using the same candidate names. The two available `J` payments can then be paid together. In separate continuations the alternate `J` permits its corresponding changed vote and public report. The raw receipts specify each cut and each named substitution.

The fresh six issued by `J` carries all 62 mixed words in its own missing projection. It can meet either receiver, and using separate slots it can meet both in either order. The distinguished choice at the vote comes from the remaining names of the cell and their descendants. The six born at `J` is idle in both the decoder and the paid report history.

## The allowed products are physical projections

Take the two knots forming the selected left cell and the two forming the selected right sender. On each side, hide the two names shared by those two knots. Each remaining twelve-name relation has 2,176 allowed words. Its forbidden words are the mixed pairs of sixes at odd total parity. The projection of the full actual roster onto the two lists is exactly their 4,734,976-word product. Both nominated payers are among the displayed names. Paying `J` joins those payers and adds six names. The measured twenty-eight-name projection has 152,313,856 allowed words and passes K1–K3. With any one of its five defining knots deleted from the actual roster, the measured list is free.

The checker eliminates an outside knot whenever an unobserved name appears only in that knot. Every assignment on the other seven names extends by K2 of the eight-name law, making this step exact. The remaining physical conjunction is projected by decision diagrams. The same method checks the full allowed product of the two paid lower report knots and of their larger readings before making the parent meeting. The product of projected live missing words fails separately, with an explicit counterword in the balanced receipt.

## Two real children use the same parent construction

The four-input seed preparation takes 19 births. Both lower constructions are ready at birth 83, and their independently legal reports are paid at 84 and 85. The same comparison uses them to pay the parent `J` at birth 98 and the final report at 116. At `1111` both child reports choose zero and the parent reports zero. Each one-input flip changes the relevant child payment and reverses the permission on the unchanged named parent proposals. The other child report stays fixed. The same conclusion holds for every one-input flip among the sixteen checked histories. [Four-input histories and named matches](balanced.json)

On the tested `1111` cut, the two child report knots have the whole allowed product of 130 by 130 words. Taking each report together with its one shared predecessor and hiding their shared name gives the whole allowed product of 8,446 by 8,446 words. With both child votes withheld, all four combinations of one report from each child are legal in both orders before the parent. In the actual history only the product of the two selected child replies is offered.

Withholding either actual child report leaves the same parent preparation legal. Paying the same `J` retains the same final vote and report. Paying the newly enabled alternate `J` instead reverses the sole final report. The children’s own newly issued report sixes remain unused throughout the parent history. As a separate control, either actual fresh report six can meet both of the parent’s receivers, jointly in either order.

## What was checked

Every recorded payment was checked by conjoining the physical knot, forgetting its two inputs, and comparing the whole result with the two old orientations. Raw SAT over the physical record independently checked every payment on all four two-input actual schedules and on either one-vote schedule under each `J` omission. It checked the named offers at the marked cuts and in the input and child-report omission controls. The canonical `knotlab check` on the primitive eight-name relation confirms 130 allowed words and K1–K3. The larger projected K1–K3 checks use the exact diagrams.

These checks follow finite prescribed choices. They establish joint permission, actual payment and the named causal comparisons. They give no frequency estimate under a draw weighting.

At each of the four direct `J` cuts, all 92 names have eligible partners. Each of the two winning payers has exactly 67 legal partners, counted from the raw record and the missing relation. Under uniform eligible first name then uniform legal partner, the probability of that one draw at the specified cut is `2/(92·67)=1/3082`. [Exact menu counts](menus.json)

## Reproduce

```bash
set -eo pipefail
part=research/PRODUCTIVE-CHOICES-20261214-001/replay
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 75s \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 110s \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 270s \
  .venv/bin/python -B "$part/check.py" --balanced --all-four-bit-words | cmp - "$part/balanced.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 40s \
  .venv/bin/python -B "$part/check.py" --menus | cmp - "$part/menus.json"
```

The first named pilot took 1.13 seconds at 55,788 KiB peak RSS. The single full direct control took 10.97 seconds at 119,900 KiB. The four direct histories reproduced byte for byte in 39.44 seconds at 136,456 KiB. The balanced pilot took 28.23 seconds at 101,728 KiB and the sixteen histories with the registered controls took 132.84 seconds at 193,640 KiB. The full menu audit took 4.81 seconds at 84,908 KiB. All used the one GiB address-space cap.
