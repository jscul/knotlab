# The same prepared ten with different earlier causes

Two histories from the eight-name seed reach the same complete allowed
relation on exactly the same 96 names, including an independent prepared
ten. The same common suffix loses the same 20 meetings in both histories.
Withholding the same earlier loss restores all 20 in one history and
zero in the other. The earlier receipt is still untouched in both.
[Checker](check.py) · [All named rows and results](results.json)

## Matched histories from the seed

Use five opening payments to obtain the independent mixed-even
`Q=33…38`, then the nine-payment construction with the two surviving
six-name outputs `D=45…50` and `C=51…56`. Advance the first double on
`C` to immediately before the high. This makes the high itself a loss
that separates the prepared ten directly. The following paid inputs and
watched names agree on both tapes.
[Nine-payment construction and private choices](../../REMEMBER-CAUSES-20261213-001/merge/proof.md)

| Birth | Inputs | Role |
| ---: | --- | --- |
| 14 | `(52,53)` | Double on `C`, issues `87…92` |
| 15 | `(63,60)` | Earlier loss `e`, removes `(45,51)` and issues `93…98` |
| 16–22 | Seven private payments | Make the two allowed relations agree |
| 23 | `(54,55)` | Second double in the prepared ten, issues `141…146` |
| 24 | `(87,141)` | Later loss `f`, removes `(51,88)` |

The two tapes differ in three private input pairs at births 16–18. The
double which issues `105…110` at birth 17 takes both inputs from a supplier
of `e` in the positive history. In the negative history its supplier gave
neither input to `e`. A renaming that preserves the actual birth order and
the common `e` preserves that comparison. The last four private payments
are identical. After the first three private payments the allowed relations
differ on the same available names. After the next four they agree as
complete Boolean relations by identity of the physical names. The full
actual relations also agree at births 14, 15, 23 and 24. The physical
knot rosters differ at birth 22.

The independent ten at birth 22 consists of `51,54,55,56` and `87…92`.
Its exact missing relation requires each group mixed and the combined
parity odd. There are 432 missing words. The two earlier omissions are
literally the same physical `e` row. They preserve every other payment,
with its original inputs, output names and order.

| History | Original `C` parity supported in the ten after omitting `e` | `(51,88)` before and after retained `f` | Of the actual 20 losses, restored |
| --- | --- | --- | ---: |
| Negative | Even only | Offered → refused | 0 |
| Positive | Even or odd | Offered → offered | 20 |

With `e` retained the watched meeting is offered then refused at `f` on
both histories. One saved word on 80 common exterior names works after
`f` in the actual relation and supports both missing words of the watched
flip in the positive omission, with pair values `00` and `11`. On both
actual tapes the earlier receipt can still pay its first pair `(93,94)`,
whereas that pair is unavailable with `e` omitted. A matched control
actually pays `(93,94)` immediately before `f`. It preserves the watched
loss and makes the omission stop at that payment with the two named inputs
absent. Moving the preparatory double from birth 14 to birth 22 gives a
second order with the same full actual relation at the prepared cut and
until the end, and the same two omission answers.

## The first service of this ten and the singles control

All 45 legal first services of the prepared ten were paid separately from
the same whole cut. Six double the old four, fifteen double the intact six,
and 24 cross the two groups. Every payment passes K1–K3 and removes zero
meetings between surviving old names anywhere in the whole relation. The
independent raw-roster SAT check also confirms all 28 old internal pairs
after one representative payment of each type. The surviving-pair result
has a direct explanation. For a double, put the new receipt even so its
two backward inputs are opposite and guarantee mixing in both orientations.
Use the unchanged mixed group and the remaining names to fit the total
while flipping the watched old pair. After a cross, both remainders must
be mixed. They have three and five names, so their unwatched tails can
preserve mixing while the new mixed six fits the total. The independent
exterior still factors. The two histories give different answers about a
return **through** the ten. Their tested loss `f` acts after the second
double, on 14 names.

The shorter, three-single tape from the review gives an independent even
`39…44` after a double on `(12,13)`. In the four-single control, pay
`(12,21)` on the remaining triple, then double `(13,14)` to issue the
same `39…44`. Double `(39,40)` in both for the same actual prepared ten,
then double `(41,42)` and cross `(51,57)`. The same watched `(43,52)` is
lost in both orders. Omitting the common birth 5 restores all 20 losses in
the three-single case, whereas the fourth single keeps the entrance even
and restores zero. The earlier loss is witnessed on `(7,14)` in both. Its
receipt `33…38` is untouched in both. This is equality of the complete
local ten reading only. The extra birth changes the whole living roster.
[Three-single preparation](../../COMPETING-RETURNS-20261213-001/review/first.md#a-three-single-counterexample)

## Reproduce

The physical checker conjoins an eight-slot knot and forgets its two paid
inputs, checks K1–K3, and verifies the backward two-completion update. The
independent SAT checker reads the raw rosters of the matched histories,
the delayed-double controls and the singles controls. It checks every
actual and retained payment and each named two-cut comparison on those
tapes. These finite histories give no rate or survival claim under random
growth.

The pilot took 1.52 seconds at 55,404 KiB peak resident memory. The full
check took 3.42 seconds at 59,800 KiB under a 512 MiB address-space cap.

```sh
set -o pipefail
part=research/SMALL-RETURNS-20261213-001/replay
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
