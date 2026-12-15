# Independent check of the five prepared retirement roles

The [census](../sample/check.md) compares five actual last issues in one complete unmarked present. The test varies the observed mark and retains the eligible-name then legal-partner drawing. Everything after the prepared cut is drawn freely. I used the saved physical schedules and the original eight-name relations for the literal checks below. The seven-service calculation reproduced the archived [result](../sample/results.json) byte for byte.

## Physical comparisons

The five final orders from the seed all produced the identical full Boolean predicate on the same available names, with parts of sizes `2,6,10,14,14,14,48`. Each ordered suffix had the archived exact draw price and left the indicated six as its actual latest issue. In the old–old part, exchanging the younger issue with the older issue preserves the complete marked relation. I checked this by evaluating the whole local predicate in the exchanged naming.

I simulated every one of the 333 unordered first pairs in the five paying parts, before grouping by issuing knot. For each payment I compared the full Boolean relation in the part containing the remaining marks. If the last mark had paid I would instead keep the part containing the fresh issue. The Boolean relation agreed with the independently assembled parity-table predicate on every pair. The first-service counts are `15,45,91,91,91`. This check contrasts the two law implementations at the first service. The seven-service replay uses the parity-table implementation and its exact class weights.

For the guarded control the body has three issuing groups and the exterior has four. I checked all 12 body-to-exterior issuer pairings in each of five preparations, including the pairings with an exterior triple. Each literal result has the required independent even-entrance relation, with the original marked issue still available, under one matching of every name in the released part. At each guarded cut the whole system is one eligible part. There are 288 body-to-exterior pairs, so the next-draw release probabilities are exactly `24/65,144/473,12/47,12/47,12/47`. The full guarded starts vary the prepared state. The conditioning comparison draws one of these five starts with uniform prior and then conditions on the release, so its weights are proportional to the five release probabilities.

The separate older odd six projects literally to all 32 odd words after the 41-birth source. The four later fresh-mark preparations are legal and their complete local predicates match the four parity-table factors. The underlying holder-table claim also passes the 13 small Boolean-table checks. The fixed-bit induction covers the larger tables. An untouched holder never sends a forced bit while it retains six exterior names. A link that remains in the reduced tree carries another exterior distinction. Deleted links into this holder carry zero, so a genuinely independent untouched issue retains even parity and its mixing requirement. The older odd projections and the fresh guards concern different cuts.

## Merging and conditioning

The tree key includes each local parity, the number of excluded rows, the membership pattern of each slot in those rows, and the residual-mark flag on every available name. Matching a child includes the pattern of its entrance and the pattern at its parent end. A link is one shared variable in the underlying table code. Equal keys therefore give one bijection of physical names and private shared bits that preserves each table and the entire marked predicate. Two tables may list their excluded rows in different orders without changing their set. Distinct keys can keep equivalent predicates separate, which gives the upper-bound observer extra information.

Issuer grouping in a representative state has the same exact law as every named pair it replaces. The transpositions of unused names of an issuer that keep the mark fixed preserve the full predicate. This is enough even when histories contributing to a merged key use different issuer names or even different issuer partitions. The next draw is uniform on all physical pairs of the represented part. Issuer history is neither an input to the law nor a variable used to tilt this draw. Outside parts cannot rejoin that part. If the two remaining marked names themselves form an isolated pair, the census legitimately records their certain independent even result ahead of the unobserved wait for redemption.

For a terminal key the output is its marked relation. For an unresolved key the whole present marked relation, with exactly the remaining original names flagged, determines the eventual local retirement law. A prefix with a different number of elapsed services can still yield the same unresolved key. The transition from that key to the true output is identical because the local draws discard elapsed time. Terminal and unresolved keys have separate tags. Thus the stopped channel is an upper-information experiment. The lower calculation uses the true even-event indicator and takes the pessimistic contribution of all unresolved mass. In the residual-mark panel the first two returned-law rows are the same mixture of the three second-service outcomes with weights `2/15,8/15,1/3`, which is valid for every prior through data processing.

## Information certificates and limits

I recomputed the 11,768 six-role auxiliary cells at the seven-service cutoff and matched the saved exact masses, common overlaps, and pointwise maxima. For the fresh and guarded bounds below I independently applied rational intervals for the alternating series of `ln(1+x)`, with `x≤1/2`, using dyadic mantissa bins of width `1/4096`. This differs from the archived positive-series check. The same rational reference priors suffice. Uniform guarded starts count every first draw and reveal the input label on the unresolved nonrelease branch to obtain an upper bound.

| Compared inputs | Upper bound for the stated prior | Upper bound for all priors |
| --- | ---: | ---: |
| Five actual latest marks in the common present | 0.538224 bits | 0.660664 bits |
| Five latest marks plus one older ordinary issue | 1.093823 bits | 1.358425 bits |
| Guarded starts given release | 0.562804 bits | 0.660664 bits |
| Guarded starts with all first draws included | 1.820466 bits | One-bit test unresolved |

The archived residual bounds of `0.454011` bits over arbitrary even priors and `0.460269` bits over arbitrary older-odd priors also reproduced. The upper bound of `1.539159` bits for the five older-or-fresh odd controls leaves their one-bit test open. An upper bound above one carries no positive throughput claim. For the six-role fresh comparison I also cancelled each pair's exact common unresolved mass before bounding the difference of their true even probabilities. Every resulting interval still spans zero. This finite horizon yields no positive lower bound by that test. The five latest roles remain strictly below one for every prior, for the full eventual output and all unresolved tails.

## Reproduction

```bash
set -o pipefail
ulimit -v 1048576
/usr/bin/time -f '%e s, %M KiB' timeout 120s .venv/bin/python -B research/ESCAPING-CAUSES-20261214-001/cost/audit_census.py --pilot
/usr/bin/time -f '%e s, %M KiB' timeout 120s .venv/bin/python -B research/ESCAPING-CAUSES-20261214-001/cost/audit_census.py
/usr/bin/time -f '%e s, %M KiB' timeout 120s .venv/bin/python -B research/ESCAPING-CAUSES-20261214-001/sample/transmission.py --horizon 7 | cmp - research/ESCAPING-CAUSES-20261214-001/sample/results.json
```

The literal pilot covering the common host and 15 bare first payments took 1.04 seconds and 57,856 KiB. The self-contained audit with freshly generated cells took 18.17 seconds and 401,092 KiB. The complete archived comparison took 30.32 seconds and 246,548 KiB.
