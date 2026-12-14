# A paid sixteen-way report at birth 184

All sixteen histories passed the complete physical menu check below. The baseline `0000` pays two four-way reports, combines them and pays the sole offer among sixteen named final proposals. The full stagewise ledger reaches 200 births. [Stagewise replay and named matches](many.json)

| Input word | Sole legal index | Paid pair at birth 184 | Candidate still able to meet the receiver after birth 200 |
| --- | ---: | --- | ---: |
| `0000` | 0 | `(836,171)` | 0 |
| `0001` | 1 | `(854,171)` | 1 |
| `0010` | 2 | `(872,171)` | 2 |
| `0011` | 3 | `(890,171)` | 3 |
| `0100` | 4 | `(908,171)` | 4 |
| `0101` | 5 | `(926,171)` | 5 |
| `0110` | 6 | `(944,171)` | 6 |
| `0111` | 7 | `(962,171)` | 7 |
| `1000` | 8 | `(980,171)` | 8 |
| `1001` | 9 | `(998,171)` | 9 |
| `1010` | 10 | `(1016,171)` | 10 |
| `1011` | 11 | `(1034,171)` | 11 |
| `1100` | 12 | `(1052,171)` | 12 |
| `1101` | 13 | `(1070,171)` | 13 |
| `1110` | 14 | `(1088,171)` | 14 |
| `1111` | 15 | `(1106,171)` | 15 |

The seed opening takes 28 births. The four binary choices and their conversions take 20 more. Each lower construction pays its selected two-input report and renews all four candidates in 22 births. That gives the common 92-birth starting cut for the parent. Split each left candidate into four virgin sixes and each right candidate into three. The three parent payments use the `J` routing below. Then use the same two doubles and cross in all sixteen cells. Every final pair at birth 183 has both inputs available. Only the selected pair is legal. After paying it, the same double on each of the sixteen sending sixes renews the full array on virgin names. The nominated external meeting of the active renewed candidate is legal after all 200 payments.

## Same names before every competing payment

For stage `s` from 1 through 3 and proposed right value `j`, take slot 1 of left column `s−1` if `j≥s`, or slot 2 of column `s` otherwise. The right name is slot 1 in the right terminal indexed by `j,s`. Exactly one nominated payee from each stage is legal. All sixteen proposed pairs at every stage have available names, including the refused pairs. The baseline cyclic comparison gives the same eventual report and renewed candidate, with 16, 15 and 14 available proposals at the three earlier stages. [Cyclic baseline](many-cyclic.json)

For the stagewise baseline, omit each of the three `J` payments in turn and retain every other named payment through the comparison. In each omitted history the original proposal `(836,171)` and the proposal on the restored column with receiver slot 2 can be paid in either order. The three restored pairs are `(854,172)`, `(872,172)` and `(890,172)` respectively. The unmodified raw evaluator checks both whole sequences of two payments. [Literal omission controls](many-omissions.json)

## Exact physical queries

The first 92 payments use the decision diagram of the full missing relation and the exact two-orientation birth update. The last part uses the raw physical constant-exception formula. For queries sharing a payer, designate the other name with exactly one active selector and require the same word to be missing both with and without flipping those two names. An available next meeting after all renewals certifies a nonempty missing relation at that cut. The two-orientation rule then gives a nonempty missing relation before every retained payment. The same backward reasoning certifies the retained prefix on each separate two-payment omission trial.

The explicit-word calculation reached its limit at 23 variables. The whole decision diagram exceeded the one GiB cap during the top branching. The staged physical baseline took 11.51 seconds at 143,324 KiB, and the cyclic baseline took 11.91 seconds at 142,516 KiB. The three raw two-payment omission trials took 2.93 seconds at 100,924 KiB. The capped five-history run did not return a receipt. The two subsequent checks below resolved those cases. [Construction and induction](../binding/many.md)

At the nominal report cut there are 740 names. By the complete-menu law the specified legal pair has draw probability at least `1/273430` under uniform eligible first name then uniform legal partner. The first exact degree count timed out. The reconstruction below gives the exact chance 1/92,870. The separately checked four-way `J` cut has exact probability `1/3082`. [Exact four-way menus](menus.json)

## Reproduce the two baselines

```bash
set -eo pipefail
part=research/PRODUCTIVE-CHOICES-20261214-001/replay
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 80s \
  .venv/bin/python -B "$part/many.py" --pilot | cmp - "$part/many.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 55s \
  .venv/bin/python -B "$part/many.py" --pilot --cyclic | cmp - "$part/many-cyclic.json"
```

For the omission trials, use the first 183 rows in `many.json` and drop the one pair marked `literal_omission` for that trial. Query each first choice with `RAW.MissingQuery`. Append its actual row or the alternative row with fresh names `1503–1508`, then query the other choice on the appended roster. Use both orders and compare with `many-omissions.json`.

## Checking the sixteen inputs and every combination of omissions

The [four separate physical checks](../continuation/inputs.py) changed one input at a time from 0000. They confirmed all sixteen final names matched, the sole report was respectively 1, 2, 4 and 8, and that report alone remained available on the fresh candidates. Times were 11.03, 12.72, 12.53 and 9.43 seconds at no more than 142,244 KiB. The first was the timing sample. [Results](../continuation/inputs.json)

Next, [reconstruct the whole menu](../continuation/census.py) from the accumulated physical knots before and after every birth. This uses the [complete-menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) via the [independent implementation](../../KEPT-CHANGES-20261214-001/referee-R1/short_tapes.py) used for switched comparisons. The proposed pairs come from the named construction, and the test of their availability uses only physical incidences. Every choice is checked before payment, including both choices at each independent input. In each of the sixteen histories test all eight subsets of the three top meetings withheld, 128 histories including controls. Match the surviving sequence of physical payments and outputs to the actual list with just those rows removed. Reconstruct again after paying the actual report and making each of the sixteen replacement doubles. On each single omission, also pay the restored and original reports together in both orders using two distinct receiver names.

[All 128 checks](../continuation/census.json) agree with the proof. Bit 0 in the omission mask removes the first meeting, bit 1 the second, bit 2 the third. With no payment withheld the sole report at the 183 cut remains the sole candidate under the renewal test. Each payment withheld adds its specific alternative at both cuts. In particular all three omissions together restore the four candidates in the active row. Every unmodified case has 740 names with 252 in the part paying the report. Either payer may be first, so the chance of that particular pair at this draw is $2/(740\cdot251)=1/92870$. The full cost of arriving there is separate.

The one-word pilot including its seven controls took 0.82 seconds. The full census took 10.31 seconds at 44,576 KiB. These controls and the earlier physical checks make independent permission calculations on the same proposed names. The finite counts do not establish the general induction.

```bash
export PYTHONPATH=tools
dir=research/PRODUCTIVE-CHOICES-20261214-001/continuation
for word in 0001 0010 0100 1000
do
  prlimit --as=1073741824 -- timeout 45s .venv/bin/python -B "$dir/inputs.py" "$word"
done
prlimit --as=536870912 -- timeout 45s .venv/bin/python -B "$dir/census.py" | cmp - "$dir/census.json"
```
