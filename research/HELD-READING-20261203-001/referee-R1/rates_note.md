# Exact birth rates beside the built height-2 P6 tower

**Confirmed with fixes.** The recorded rates reproduce for the named routes that hold a reading on a fresh distinction. The least number of births for a bottom reading on any distinction is three under either weighting.

On the bottom A block `(0, 1, 2)`, use the existing C distinction `18`. The knots `(0, 1, 18)`, `(0, 2, 18)`, and `(1, 2, 18)` hold `18` as the opposite of the block majority. Every order passes the registered gate. The pairs `(0, 18)` and `(2, 18)` already occur in tower laws, so every order also has proposal support. For the order written here under `W_pair(0.3)`, the three conditional birth chances are `1/6372`, `1/3254` and `2/6557`. Their product is `1/67978018908`.

| Weighting | Any bottom reading at its least number of births | Any bottom reading on a fresh distinction at its least number of births |
| --- | ---: | ---: |
| `W_one(0.3)` | 5.40868 × 10⁻¹¹ (3) | 3.31479 × 10⁻¹¹ (3) |
| `W_one(0.6)` | 2.89406 × 10⁻⁹ (3) | 8.85493 × 10⁻¹⁰ (3) |
| `W_pair(0.3)` | 3.19067 × 10⁻⁹ (3) | 4.26879 × 10⁻¹² (4) |
| `W_pair(0.6)` | 4.13188 × 10⁻⁸ (3) | 3.63201 × 10⁻¹¹ (4) |

The count checked all 225 choices of a bottom block and a distinction outside it, including the next fresh one. Each of the six A and B blocks contributes 126 orders with an existing output and 6 with a fresh output under `W_one`. Under `W_pair`, each contributes 36 orders using its six eligible existing C distinctions. Each bottom C block contributes zero legal orders under either weighting. Three births are necessary because the gate forces the three majority knots, each holding a pair of block members that no tower law holds together.

With a fresh output under `W_pair`, the first knot must make a pair for the gadget. All 252 proposed first knots of the form `(x, y, t)` on two block members fail to complete the gadget. They would forbid `001` on `(o, z, t)` in the completed gadget. In that word `o=z=0` forces `x=y=1`, which the preparatory knot forbids when `t=1`. Among 162 proposed first knots of the form `(x, t, o)`, the 18 with the matched member `t` of the other group A or B succeed, with four legal orders each. The recorded `W_pair(0.3)` rate for the four orders beginning with `(0, 9, 27)` is exactly `14149/59661460130828608`. The aggregate for a fresh output is 18 times this rate.

For `x=0`, replacing `9` with any of its four C partners gives first refusals at births 2, 2, 3 and 4 across the four orders with proposal support. All 16 orders pass the alternative gate that checks for an allowed state and pair freedom. The refusal at birth 3 holds for the written gadget order with C partner `18`.

**Narrowing.** Revise the answer paragraph and rate table in `decision.md` and the event descriptions in `rates.py` and `out/rates.json` to say when the distinction must be fresh. Use one named first knot for the recorded four-birth rate and the full 72-order event for a fresh-output total. State the C-partner refusal by order. The broad claim that the ten-knot and larger arrangements are “far rarer still” needs matched birth horizons and weightings. Later-birth rates and rates for those larger arrangements were not run.

The predecessor scan reproduces 6,597 rows with zero gadget knots, 2,831 with one, 32 with two and zero with three in the most complete bottom gadget. The 9,460 stored rows include 2,000 batch-cadence rows and mix tower heights, birth budgets and weightings. This is a count of bottom gadgets in those rows.

Each denominator is the total raw proposal mass admitted by the gate. Conditioning on acceptance accounts for both repeats and refusals. The gate checks every required pair and triple word up to simultaneous value exchange. Satisfying witnesses certify seen words and each remaining word is decided exactly. The not-all-equal projection also passes K1–K3 in the repository checker. Relabellings preserve the 36-law start and the proposal law. The audit crosschecked 1,080 one-fresh proposals against the exact gate and the raw proposal multiplicities against elementary draws at three prefixes. The final replay used one process for 90 seconds with a peak of 58,920 KiB, under the 2 GiB cap. See [the executable audit](rates_audit.py) and [exact counts and denominator traces](rate_counts.json).
