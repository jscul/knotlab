# Matching the present after the same paid answer

Both histories grew legally from the seed. Their first four choices were `0000` and `0101`, and their two later choices were `10`. Both paid `(1107,1095)` at birth 140. One bijection of all 568 available distinctions takes every missing word of the first history to a missing word of the second, in both directions. It therefore also takes the complete allowed relation to the complete allowed relation. The [saved map and results](results.json) reproduce the reported control on the history that computes and pays parity and later probes its inputs. [Original named construction](../../PRODUCTIVE-CHOICES-20261214-001/continuation/memory.md#checks-from-the-seed)

## Checking the whole relation

We matched parts of the missing relation by their total parities, and matched their blocks by the ordered sizes of the individual distinctions and mixed groups and the exact sets of reduced words. Each mixed group stands for all its mixed words of the prescribed parity. A bijection preserves mixing and parity inside each corresponding group. The reduced words and the total parity in every matched part therefore remain exactly the same. The map covers every available distinction once on each side. [Factored replay implementation](../../KEPT-CHANGES-20261214-001/code/law3.py)

A separate check reads each birth's original knot and the physical sharing of its names directly. For a word of the missing parity, a physical completion exists exactly when some knot can be constant and the parity condition in every part left by deleting that knot can be met. This gives a union of sets defined by binary linear equations for the exceptions on the parity under test. There are 282 distinct consistent sets of equations in each history after reduction. All 282 agree exactly under the saved map. The check compares complete predicates and does not enumerate words or use pair totals as a substitute. [Constant exception proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) · [Checker](verify.py)

## The two continuations

Before birth 266 the two proposals are `(2343,2331)` and `(2349,2337)`. The original `0000` history allows only the first. The original `0101` history allows only the second. The original suffixes have the same 14 births immediately after birth 140. At birth 155 each history refuses the other's original pair even though both inputs exist.

Transporting the complete suffix in either direction preserves the permission from its source. Each replay checks all 126 births, including payment of the final pair. All 126 full factored relations agree with the matched source states. The independent physical test also agrees on the two final proposals. In each transport four births use a different unordered pair of existing names. All 756 fresh names retain their spelling in each replay, so the final two proposals still have the original names.

The histories differ in how many distinctions survive from the same original issuer. Birth 22 has one survivor on `0000` and two on `0101`. The first position in a birth's issue has 63 survivors on `0000` and 64 on `0101`, counting the seed the same way in both. Hence no bijection can preserve all issuing birth numbers or all within-issue positions. The physical identity convention used by the named predictive-memory task carries extra information about how the common preparation is to be used.

## Why the permission probabilities agree after renaming

A pair can meet exactly when two missing words differ on those two distinctions alone. The successor requires a mixed new six and both old completions of the required input parity. Renaming any available distinction before the test, and extending the renaming to the fresh six after the birth, preserves that test word for word. The bijection therefore preserves the number of eligible first distinctions and the legal partner count of each one. It pairs equal-probability draws under uniform eligible first distinction followed by uniform legal partner. It does the same under uniform legal pair. Applying this pairing at every draw couples the entire subsequent histories from these two presents. Any event unchanged by that renaming and measured from the present onward has the same probability. [Two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

This leaves the named predictive-memory result intact. It also leaves open which histories free growth reaches, and whether a past cause can sustain a sequence of future effects under an omission test tied to that past. The prepared suffixes are legal comparisons and do not select the draws of an unrestricted history.

## Replay

Run from the repository root.

```bash
ulimit -v 524288
export LAW_LIMIT=22
timeout 30s .venv/bin/python -B research/CHANGING-ODDS-20261214-001/transport/verify.py --pilot
timeout 60s .venv/bin/python -B research/CHANGING-ODDS-20261214-001/transport/verify.py
```

The timed pilot used the shared opening at 4, 16 and 31 births. The last case took 0.005 seconds for the opening and checks, with 0.21 seconds and 49,468 KiB peak for the pilot process. The complete replay took about four seconds per run. Two successive executions reproduced the saved output byte for byte in 8.06 seconds with 119,428 KiB peak resident memory. The comparison covers the two specified original and two transported histories. Other input settings and repairs of the prepared suffix were outside this test.
