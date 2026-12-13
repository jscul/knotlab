# Three departures tested by omitting one physical birth

The common opening from the eight-name seed is `(1,2)`, `(3,9)`, `(4,10)`,
`(5,11)`, `(15,21)`. It leaves ordinary mixed triples `6–8`, `12–14` and
mixed fives `16–20`, `22–26`. Paying `(16,22)` gives mixed fours `17–20`
and `23–26` for the first two tests. These descriptions were checked on
the full missing relation. The untouched mixed six `27–32` suffices as
the followed collection in each replay. When a part is put aside, every
input of the later loss comes from that part or from births within it.
[Test specification](../instrument.md)

For the final loss in each test, take the six in the departing part.
Double its first two pairs and cross one name from each of the two
outputs. The ten watched meetings are between the two unused names of
the entrance six and the five unused names of the first output. In
each row below, all ten meetings are offered immediately before the
final cross in every listed history. [Inner loss construction](../../FREE-CAUSE-20261212-001/returns/pair.md#when-the-separating-birth-itself-matters)

| How the part leaves | Earlier birth omitted | Offers after final cross, actual | Offers after final cross, omission |
| --- | --- | ---: | ---: |
| Cross a triple with a four, then double the shortened four | `(6,17)` | 0 | 10 |
| Double a four, then cross its residual pair with a spare | `(19,23)` | 0 | 10 |
| Double a four, then cross its six with another spare and redeem the residual pair | `(45,33)` | 0 | 10 |
| Double a five, cross its six, then shorten and redeem the residual list | `(39,6)` | 0 | 10 |
| Same doubled five, holding the earlier cross fixed | `(18,22)` | 0 | 0 |
| Shorten an ordinary triple and redeem its pair | `(6,17)` or `(18,23)` | 0 | 0 |

**Triple and four.** The early cross `(6,17)` releases the opposite
pair `(7,8)` and loses its meetings with `27`. The double `(18,19)` on
the remaining triple releases the mixed-even six `51–56` without
removing any offer on surviving old names. Omitting the earlier cross
leaves this six able to take any mixed word, including odd ones, at
admitting exterior settings. Inserting redemption of `(7,8)` before
the double makes a separate mixed-even six in both histories and keeps
the later result `0` with the early cross and `10` without it. Omitting
the separating double instead makes the very next pair `(51,52)`
unavailable.

**Doubled four.** The double `(17,18)` makes `U=45–50` and leaves
`S=(19,20)`. Its exact table has the guard “`S` is mixed or `U` is
even,” along with mixed `U`, the ordinary groups, and total parity.
Crossing `S` to a spare at `(19,23)` releases `U` as mixed-even.
Crossing `U` to a different spare at `(45,33)` releases `S` as an
opposite pair, which is paid at `(19,20)` to make a mixed-even six.
Both crosses are offered after the double. Paying either first makes
the other fail K1 while its two inputs still exist. Omitting the
double first blocks the inner pair `(45,46)` on the `S`-cross route
and the release cross `(45,33)` on the `U`-cross route. The latter is
missing name `45`. Omitting redemption on that route first blocks
`(63,64)`.

**Doubled five.** The double `(16,17)` makes `U=39–44` and the residual
list `S=(18,19,20)`. The earlier cross `(39,6)` loses a meeting on
the other triple's surviving pair. It also forces `S` to be mixed, so
the later cross `(18,22)` separates the opposite pair `(19,20)`.
Redeeming that pair at the same names supports all 62 mixed words on
the new six if the earlier cross is omitted. Omitting `(18,22)` alone
still leaves a mixed triple. Holding its third bit fixed, the two
completions for the pair cannot both be equal-bit words, so redemption
still makes a separate mixed-even six. Omitting the double leaves
`39` unavailable at `(39,6)`. Omitting redemption leaves `(57,58)`
unavailable at the first inner double. In the ordinary control the
remaining names are already mixed before the shortening, and the
redeemed six stays mixed-even under either omission.

For the fresh controls, substituting one name born at the final cross
for an old entrance name permits its meeting with the old double
output in all the tested histories. Substituting instead for a name
from the double output gives the same verdict as the corresponding
watched pair. The checker tests 310 monitored pairs and 28 such fresh
substitutions, plus the two orders of the rival crosses. On each
available trial it conjoins the eight-name rule and forgets the spent
names, tests K1–K3, and compares against the backward completion.
It also projects the literal unordered roster at every retained cut,
tests the full product at each claimed release, and runs `knotlab` on
the complement of each separate six's table. The checks concern the
listed finite histories and prescribed omissions. [Exact results](results.json)

## Reproduce

Run from the repository root. The first test took 0.53 seconds at
55,412 KiB peak resident memory. The complete replay took 2.66 seconds
at 60,716 KiB under the same 512 MiB cap. [Checker](check.py)

```sh
set -o pipefail
part=research/FIRST-DEPARTURE-20261213-001/replay
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```
