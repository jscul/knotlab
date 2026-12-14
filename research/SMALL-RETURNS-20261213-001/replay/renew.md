# Repeated losses through prepared tens

The replay completes three exchanges of a prepared ten for another ten
and reaches the fourth loss out of a ten. The intermediate six `A` is
still joined to a larger complete part when it pays its preparatory
double. The next loss separates its ten descendants. No independent
fresh six is visited along the selected sequence. [Checker](renew.py) ·
[Named rows and results](renew.json)

## Physical order

Take the first 15 births of the [matched replay](check.md). Its last
payment `H0=(63,60)` separates `R=(51,54,55,56)` and `U=87…92` together
as a prepared ten. Withholding `H0` permits both effective entrance
parities. From any current ten with slots indexed from one, repeat this
order. Continue in the ten issued by the final row.

| Payment | Inputs | Acting part before payment | Effect |
| --- | --- | ---: | --- |
| First cross | `R1,U1` | 10 | Makes `Z` |
| `g` | `R2,Z1` | 14 | Separates opposite `R3,R4` |
| Cross | `Z2,U2` | 16 | Makes `X` |
| Double | `Z4,Z5` | 20 | Makes `A` in a 24-name part |
| Preparatory double | `A1,A2` | 24 | Makes `U′` in a 28-name part |
| `H′` | `Z3,U3` | 28 | Separates the ten `A3…A6,U′` |

Watch `R3,U2` at `g`, and `A3,X1` at `H′`. In each of the three exchanges
the effective parity of `A` can be even or odd when it is issued and
after it pays the preparatory double. Its names share the complete menu
with `X1` at both cuts. After `H′` the effective parity is even, and the
ten is a separate factor with exactly 432 missing words. The four
preparatory payments in each exchange lose zero surviving meetings.

## Which earlier losses restore the meetings

Every watch in the table is offered immediately before the actual loss
and refused afterwards. The positive omissions preserve it at both
matching cuts. All the designated receipts stay available on this
uninterrupted tape. In the last column each entry counts all the
surviving meetings restored by that single omission, including the
named watch. Every other earlier listed single omission is defined and
restores zero meetings at the target.

| Later loss | Birth | Watch | Survivor meetings lost | Earlier single omissions that restore meetings |
| --- | ---: | --- | ---: | --- |
| `g1` | 17 | `(55,88)` | 20 | `H0` restores 20 |
| `H1` | 21 | `(111,119)` | 160 | `g1` restores 100 |
| `g2` | 23 | `(121,124)` | 20 | `g1` and `H1` each restore 20 |
| `H2` | 27 | `(147,155)` | 160 | `g2` restores 100 |
| `g3` | 29 | `(157,160)` | 20 | `g2` and `H2` each restore 20 |
| `H3` | 33 | `(183,191)` | 160 | `g3` restores 100 |
| `g4` | 35 | `(193,196)` | 20 | `g3` and `H3` each restore 20 |

Thus `g` both reaches `H′` and directly affects the following `g` when
`H′` is retained. The actual `H′` also affects that following `g` with the
earlier `g` retained. The source losses before birth 15 are outside the
omission comparison.

## Spending the remaining name of `Z`

After `H1`, pay `(Z6,X1)=(104,111)` in the separate 22-name exterior.
The payment loses zero actual meetings and leaves the receipts of both
`g1` and `H1` intact. Each single omission was permitting odd effective
`A` just before this payment, and allows even only afterwards. Each
omitted tape is still legal through the now 24th birth `g2`, and each
restores zero lost meetings. With both `g1,H1` omitted the same payment
still admits odd effective `A`, and all 20 lost meetings are restored.

The parity test uses the old `Z` names. With `H1` absent and `g1` paid,
odd `A` needs `Z3,Z6` opposite. With `g1` absent and `H1` paid, the
orientation of `Z3` varies at `H1`, so odd `A` needs the restored `Z1`
opposite `Z6`. The two orientations of `Z6` at the exterior payment defeat
either single requirement. With both omitted, the restored `Z1` and
`Z3` can be opposite while `Z6` varies.

An alternate exterior payment uses `(Z6,H1_1)=(104,129)`. It also loses
zero actual meetings and erases the `g1` restoration. The comparison
with `H1` omitted now stops at this payment on missing name `129`.
The actual `g2` loses the same watched meeting in both controls.

## Reproduce

The physical checker conjoins and forgets at each retained birth, tests
K1–K3, and checks all survivor meetings at each targeted loss. The
independent raw-roster SAT check verifies every legal retained payment
and each named two-cut verdict. The pilot took 1.05 seconds and the full
check took 6.66 seconds at 81,556 KiB peak resident memory, under a
512 MiB address-space cap. These are three finite exchanges under a
prescribed order.

```sh
set -o pipefail
part=research/SMALL-RETURNS-20261213-001/replay
timeout 25s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/renew.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/renew.py" | cmp - "$part/renew.json"
```
