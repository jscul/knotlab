# Testing the reconstruction itself

The [reader](read.py) takes just the complete fractions on pairs in one part. It computes simultaneous flip shares, identifies the sites with changing places, orders them by the sets of their direct names and their outward parts, then groups two or three terminals at a time. Every test before accepting a group is on numbers already read. The uncalibrated terminal contributes a probe and no parameter. An arbitrary choice of root, probe or test order is for calculation only. The two roots below use opposite name orderings. The reader never receives the true groupings or missing words. The general answer is the [proof](proof.md). These checks follow the [control specification](control.md).

## All reduced descriptions through 18

[verify.py](verify.py) starts from the independent reference, computes the two input numbers on each pair and supplies just those inputs. It compares the recovered labeled tree at **every site**, using the site's kind and the partition of all the names at that site, independent of the root. This is stronger than comparing just the sets of names permitted to meet. On 34,930 descriptions and 5,046,741 input pairs, **both root choices always agreed with the reference**. All three cases with zero, one or two balanced children occur in both the one-zero and four-place calculations. The abstract superset also has cases with three balanced children at a four-place site. These are handled by requiring all three two-balanced tests. Their co-location forces the same four-place site and supplies each marginal. This additional case is not needed for the physical theorem. [Cumulative results](reader.jsonl)

A current relation can have **seven** projected rows without a four-place invariant restriction there. At an even three-place parity equation with three adjacent one-zero sites, mark one of two outer indicators at each. Each permitted row selects at most one of each marked and unmarked pair, and the total number selected is even. Every marked triple except 111 extends. Set the unmarked indicators to 100. Only 001 and 010 remain, pinning the first mark to zero. The four-place test would require both values on every marked input at this same exterior. This is why the proof uses more than the number of projected rows.

## Four legal histories

[physical.py](physical.py) repeats the comparison with no supplied labels on the groups in physical histories. It re-evaluates all input entries from the recovered tree and checks every answer about a surviving name against the physical update on the chosen pair. The six fresh names are interchangeable. The counts of permitted and refused names include the other independent parts.

| Births before choice | Names in all | Names in acting part | Input entries checked | Chosen pair | Permitted | Refused |
|---:|---:|---:|---:|---|---:|---:|
| 10 | 48 | 48 | 1,128 | 6, 42 | 40 | 6 |
| 28 | 120 | 94 | 4,371 | 88, 160 | 70 | 48 |
| 49 | 204 | 178 | 15,753 | 4, 79 | 108 | 94 |
| 132 | 536 | 510 | 129,795 | 88, 736 | 278 | 256 |

The [ten-birth control](../fair/replay.md) and the [49-birth control](../replay/check.md) also have independent literal checks by conjunction and forgetting. The 28-birth version tests a smaller preparation before the [physical tie with four direct names](../changing/proof.md#a-physical-tie-at-a-changing-site). After 132 births the reader finds exactly one such tie and resolves it. These last two references use the physical incidence calculation. [Measurements](physical.jsonl)

A separate [physical check](../decompose/check.md) on successive four-place restrictions recovers the full named missing list at 24, 36 and 48 available names. The [earlier alternating proof](../alternating/proof.md) has its own [reader](../alternating/check.py) and [results](../alternating/check.json). Through 20 it checks all 11,397,088 triples on 11,299 applicable descriptions, including one restored tie. A separate balanced example with 30 names and arms of sizes 3, 5 and 7 checks all 4,060 triples. For the numerical cancellation control on consecutive parity, one-zero, parity and one-zero sites the local ratios $1/6,44/5,15/22$ multiply to one. The individual ratios are all nonunit. No claim about physical realization of that last arithmetic example.

## Reproduction

From this directory:

~~~bash
set -eo pipefail
timeout 450s prlimit --as=536870912 -- python3 -B verify.py 18 | cmp - reader.jsonl
timeout 210s prlimit --as=805306368 -- python3 -B physical.py | cmp - physical.jsonl
timeout 210s prlimit --as=536870912 -- python3 -B ../alternating/check.py 20 | cmp - ../alternating/check.json
~~~

The first pilot through ten took 0.13 s. The full check took 121.43 s at 59,636 KiB peak resident memory. The physical pilot to 28 births took 0.22 s, the full test 7.32 s at 173,468 KiB. The alternating reader took 0.06 s through ten and 1.58 s through sixteen before the 26.80 s check through twenty at 47,440 KiB. These are same-task checks and reuse earlier physical arithmetic. There is no formal verification or external replication.
