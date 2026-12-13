# An early double leaves ten names to carry the next loss

Start from the actual earlier-cross preparation, where the six `Q=39–44`
is already separate and its missing words are exactly the mixed even
words. Double `Q1,Q2` to make `A`. In each round, double `Q3,Q4` to make
`B` and `A1,A2` to make `C`. Before paying `e=(Q5,A3)`, double `B1,B2` to
make the next `A`. The next round uses `B` as `Q` and uses that prepaid
`A`. All its inputs come from the previous ten names or from births
within them. [Four-birth construction](../line/proof.md)

| Round | Actual `e` | Ten names it separates | `B3…B6` to `C` just before `e` | Just after `e` | After `e` with previous `e` omitted |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | `(43,47)` | 53–56 and 63–68 | 24 | 0 | — |
| 2 | `(55,65)` | 77–80 and 87–92 | 24 | 0 | 24 |
| 3 | `(79,89)` | 101–104 and 111–116 | 24 | 0 | 24 |

The two omissions each remove exactly one actual knot. All retained
inputs and fresh outputs keep their names, including the prepaid double
and the current `e`. The six names born at the omitted `e` are unused
through the next test. Both omissions offer all 24 watched pairs before
the current `e` as well as after it.

Each actual `e` also removes all 36 offers between the prepaid six and
`C`. They return in both omissions. The 24 offers between the four
surviving `B` names and the prepaid six persist throughout the matched
post-`e` cuts. For a fresh control, replace one member of a watched pair
with the first name just made by the current `e`. All six meetings of
that new name with `C` are legal in both histories. Its four meetings
with the surviving `B` names are refused on the actual cuts and restored
on both omitted cuts.

The full missing-word relation just after each actual `e` equals the
product of its projections onto the ten names and onto the other names.
The ten names offer all 45 internal pairs and have zero offers to other
names. Their exact table has 432 words. The prepaid six must be mixed,
the ten have odd total parity, and the remaining four must be mixed
when the prepaid six has odd parity. There are `30×8` words with an even
prepaid six and `32×6` with an odd one. The checker tests these full
tables against the projection of the raw physical knots. It also tests
all 770 named meeting trials by adjoining the candidate knot and
forgetting its inputs, with K1–K3 on the result. The evidence covers the
three releases and two adjacent omissions on this prescribed history.

## Reproduce

Run from the repository root. The first-round pilot took 0.86 seconds
at 66,204 KiB peak resident memory. All three rounds took 6.40 seconds
at 65,648 KiB under the same 512 MiB cap. [Checker](check.py) · [Exact results](results.json)

```sh
set -o pipefail
part=research/FREE-CAUSE-20261212-001/ten_check
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
