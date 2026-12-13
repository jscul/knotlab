# Independent audit of the two-deadline numerical bound

The independent calculation gives the reported upper rounding
**0.958115**. An exact maximization of the existing-supplier bill and
a separate estimate of surviving receipts in the tail give
**0.947504** with 4,096 terms, one quarter of the original cutoff. Both
checks use the physical stopping hypotheses of the bound.
[Proof under audit](../accounting/universal.md) · [Independent checker](universal_audit.py)

| Calculation | Cutoff | Intercept | Surviving records | Tail | Total upper rounding |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original coefficients, independent arithmetic | 16,384 | .485816 | .427976 | .044324 | .958115 |
| Exact supplier bill and sharper tail | 4,096 | .470130 | .411742 | .065634 | .947504 |

Both calculations use exact prefix rank bounds through service 512.
Each column is rounded upward separately. The total is rounded after
adding its unrounded terms.

## First three services and the finite sum

Start with the 30 explicit mixed-even words on six names. For any paid
pair take the two sets of remainders supporting both old orientations
at their respective sums. For the third draw a surviving old pair can
meet exactly when it flips in at least one of these two sets, because
the same fresh word can then be used for both witnesses. This direct
enumeration checks all 91 third pairs after each of the three second
draw representatives. Their multiplicities are 6, 15 and 24. The
respective loss counts are 60, 0 and 33, giving `128/455`. The root's
chance of having at most two original names left is `100/273`; the
expected number of *all* depleted suppliers is `106/273`. The first
number is the root-only input to the later-prefix calculation. The
third-service loss fraction is the sharper bound on a first link and
on the number of paid losses at that service.

For every later fixed horizon, compute the maximum transition payoff
in an integer accumulator with a common denominator. The double
rate ranges from `max(0,2r−m)` to `2 floor(r/2)` for `r` remaining
names in a family of size `m`. For the root, use the exact first two
draws and sample its third payment inside the complete fourteen.
For the other suppliers, sum the horizon estimates starting at each
supplier's issue. Intersect with the deterministic count of at most
`floor(j/2)` charged suppliers by service `j`.

The independent eight-rate stop has mass
`60/[(2j+3)(2j+5)(2j+7)]` at service `j`. A label issued at `i` survives
to `j` with probability at most `(4i²−1)/(4j²−1)`. Multiply each affine
slope by the stop mass and divide it by `4j²−1`. A suffix sum then gives
the upper price of a record born at `i` after multiplying by `4i²−1`.
Take the nonincreasing envelope and sum by parts against the
cumulative rank bounds. No step in this finite accounting charges
one physical loss once per restored meeting.

## Smaller cutoff

The existing-supplier maximum can be taken exactly at each `j<90`
and each number of records from zero through 15. In the small integer
recurrence, give each of the `j+1` suppliers an integer deficit from
zero to six, require their sum to be `2j`, and maximize the sum of
their charges. The linear bound in the original calculation relaxes
this finite integer constraint. At 15 live records every supplier
charge is already one. Thus testing the endpoints through 15 still
certifies the affine line for larger record counts. The checker
verifies the exact maximum is bounded by the original relaxation.

For the tail, a loss issues at most one record at each service and
there are at most `floor(j/2)` loss services through `j`. Each record
issued at `i` survives to `j` with chance at most `(i/j)²`. Summing the
largest `floor(j/2)` of these weights, with the contribution of at most
one rectangle beyond the integral, gives
`E[k | K=j] ≤ 7j/24+1`. For every `x≥1`, the concave continuation fee
obeys `G(k)≤(x−1)/4+k/(60x)`. To see this, for `k≤15` it is `k/60`.
For higher `k`, the consecutive ratios of `1/4+G(k)` are
`2k/(2k−1) ≤ sqrt(k/(k−1))`, which gives the square-root bound and
the displayed tangent. Set `x` using the upper bound on the mean.
Then the total expected bill at large `j` is bounded by

```
j+1 + (4j+2)[sqrt((7j/24+1)/60) − 1/4]
    ≤ 1/2 + (7/25) j^(3/2),  for j≥1024.
```

Using the stop mass bound `(15/2)j⁻³` and integrating from
`z=cutoff−1` proves the alternative tail bound
`(15/2)[1/(4z²)+14/(25 sqrt(z))]`. A rational lower rounding of
the square root preserves the upper bound. The numerical check
concerns the weighted destination bill for the specified intact
released six, including a change of cause. It leaves the general
first-name survival question open.

## Reproduce

The pilot took 0.28 seconds at 15,196 KiB peak resident memory. The
full calculation took 0.85 seconds at 14,848 KiB under a 512 MiB cap.

```sh
part=research/PAY-RETURNS-20261213-001/replay
timeout 30s prlimit --as=536870912 -- .venv/bin/python -B \
  "$part/universal_audit.py" --pilot
timeout 90s prlimit --as=536870912 -- .venv/bin/python -B \
  "$part/universal_audit.py"
```
