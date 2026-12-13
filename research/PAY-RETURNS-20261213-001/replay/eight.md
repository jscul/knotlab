# The outside pair can close the comparison before the receipt is used

Paying `(38,44)` eliminates the odd section of `B` in the literal
omission of `h`, while all six names of `H` are still available on the
actual tape. `B` is then the same independent mixed-even six on both
tapes. Any subsequent matched payments in its descendants act on the
same missing relation by the separation rule. [Exact evidence](eight.json)

## Named pays and exact menus

From the five-payment opening, `Q=33–38`. Double `(33,34)` and
`(35,36)` to make `A=39–44` and `B=45–50`. Pay `(40,41)` and
`(42,43)` to make `T=51–56` and `U=57–62`. Pay `(51,57)` to make
`V=63–68`. The loss `h=(37,39)` issues `H=69–74` and removes
`(38,45)` along with 139 other survivor meetings. Its new eight-name
part is `(38,44,H)`. The whole missing relation there consists of
mixed `H` and even total, giving 124 missing words and 28 legal pairs.
`B` is independently even. [Checker](eight.py)

| Cut | Global part sizes | Global legal pairs |
| --- | --- | ---: |
| Immediately before `h` | 22, 26 | 556 |
| Immediately after `h` | 6, 8, 16, 22 | 394 |
| After `(38,44)`, with `h` paid | 6, 12, 16, 22 | 432 |
| After `(38,44)`, with `h` omitted | 6, 8, 16, 22 | 394 |

With `h` omitted and before that pair is paid, fix the 42 names
outside `B` as recorded in the evidence. In particular `37,39` are
zero and `38,44` are one. At this one exterior the missing words on
`B` are exactly its 32 odd words. After `(38,44)` the omitted tape
instead has the same full relation as immediately after the original
`h`, up to exchanging `37` with `38`, `39` with `44`, and matching
`H` to the new receipt `75–80`. That renamed equality includes every
outside name and the physical roster. On the actual tape `(38,44)`
leaves a 12-name part containing the whole old `H` and new receipt.

## When the parity condition takes effect

Both parities of each intact `T,U` occur in all four combinations
before their cross. After `(51,57)`, their original parity sum can
still take both values. Jointly with the parity of `B` the options
are `00`, `10`, and `11`. Its physical reading is
`1 + p(52–56,58–62,63–68)` modulo two, since the two spent names have
sum `1+p(V)` in both backward orientations. Paying `h` fixes that
reading to one. With `h` omitted, paying `(38,44)` fixes it to one
as well. In the omitted comparison the latter payment varies `Q6`
with `Q5` held fixed. One orientation makes the two old `Q` letters
equal, which forces both original doubled outputs even. Thus odd
`B` support disappears without a use of `H`.

## An actual later use with and without that payment

Inside `B`, double `(45,46)` and `(47,48)`, then cross `(81,87)` on
their two receipts. In both orders this actual payment loses `(49,82)`
and 19 other survivor meetings. With `(38,44)` left unpaid, omitting
`h` restores all 20 meetings. The witnessed flip of `(49,82)` works
before and after the cross at the same fixed exterior used for odd
`B`. With `(38,44)` paid, omitting `h` restores zero of the losses.
The exact missing factors of the named `B` descendants agree. The
fresh control `(82,93)` is offered on the actual tapes and `(49,93)`
is refused. Every prescribed payment passes K1–K3.

The pilot through `h` took 0.41 seconds at 45,336 KiB resident memory.
The full comparison took 0.57 seconds at 47,532 KiB under a 512 MiB
cap. These checks concern extinction of the tested difference in
`B` and its separate descendants.

```sh
set -o pipefail
part=research/PAY-RETURNS-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/eight.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/eight.py" | cmp - "$part/eight.json"
```
