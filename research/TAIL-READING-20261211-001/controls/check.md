# Whole distant observations under two completion laws

The local successive coupling has the required marginals at four, six, eight, and ten fresh names. Exact finite readings agree with the paired free-count formulas and show why the full observation matters. On a legal cross-use history, complete counting can reveal a pending disagreement at a birth whose own inputs are identical.

## Successive coupling

An integer flow routes the odd words to even words at Hamming distance one after matching the common constant to itself. The two possible orientations of that constant are checked separately. All remaining integer supply is routed and the two marginals are checked word by word. Conditioning on the mixed intermediate output composes the two one-disagreement couplings for inputs `00` and `11`. This gives the specified marginals and at most two new disagreements. Inputs `01` and `10` have identical output laws.

| Fresh names | Routed units per constant orientation | Exact probability of coalescing at one disagreement |
| ---: | ---: | ---: |
| 4 | 64 | \(1/9\) |
| 6 | 1,024 | \(1/33\) |
| 8 | 16,384 | \(1/129\) |
| 10 | 262,144 | \(1/513\) |

For the general argument, a proper nonempty set of odd words has strictly more even neighbors than its own size. Equality would saturate the incident links at all its neighbors and disconnect the Hamming graph of the two parity classes. This proves the capacity inequality after the common constant is matched. Along a coupled physical order the number of new disagreements is at most the number consumed at each step. Each new disagreement can therefore inherit a distinct consumed disagreement. Infinitely many touches would continue at least one of the finitely many initial lineages forever. The expected sum of the coalescence probabilities along the touched lineages is bounded by the initial disagreement count. Divergence along every infinite chain of uses excludes such an infinite lineage. A permanently unused name contributes only one finite disagreement. [Successive coupling proof](../sequential.md)

## Cross-use observations

The two legal histories have five six-name knots and four eight-name knots. Both include two births taking names from different makers. The observer sees every letter introduced from the second birth onward, twelve names in each case, including names that are later reused. The direct counter visits each completion of a specified seed assignment. It tallies each completion once for complete counts. For successive choices it gives each path its product of inverse local choice counts. Independent elimination of the physical constraints agrees with the direct complete counts.

The comparisons below condition on the entire seed being all zero or all one. Complementing all twelve observed bits preserves the parity statistic, so its variation is exactly zero under both laws. The full observation also distinguishes these early assignments more than any individual observed letter does in either history.

| Arity | Weighting | Whole observation TV | Best individual letter TV | Whole observation parity TV |
| ---: | --- | ---: | ---: | ---: |
| 6 | Complete counts | \(691/5623\) | \(387/5623\) | 0 |
| 6 | Successive uniform | \(55/486\) | \(5/81\) | 0 |
| 8 | Complete counts | \(1081/34889\) | \(553/34889\) | 0 |
| 8 | Successive uniform | \(731/23958\) | \(17/1089\) | 0 |

The script also compares the two protocols on the same all-zero seed. The variation on the same twelve distant names is \(1883939/43724448\) at six and \(3413456/417935331\) at eight. It records the separate seed law and the comparisons when just one seed letter changes.

For a smaller cross-use control start with seed `0–5`, write `(0,1,6,7,8,9)`, then write `(2,6,10,11,12,13)`. Fix the seed at all zero, or with only name `2` equal to one. The inputs of the first birth are `00` in both cases. Under successive choices the law on its four fresh names agrees exactly and the probability of `6=0` is \(5/9\). Complete counts give \(45/77\) and \(10/19\) respectively, with whole-row variation \(85/1463\). The cross-use birth gives nine completions when `2` and `6` agree and eight otherwise. Extending an independent paired chain from seed pair `(3,4)` multiplies the counts by the same factor once the seed is specified. The replay checks two more such births, and the factorization gives the same discrepancy in the free limit on the infinite chain continuation. [Six-place menu](../../SIX-CHOICES-20261211-001/proof/proof.md)

An abstract weighting also shows the limitation of using the conditional contrast bound to infer one-letter matching. Give each of four fresh bits independent probability \(7/10\) of being one. Every conditional contrast of a set of size \(k\) has absolute value \((2/5)^k\). The allowed mass for equal input `00` is \(4953/10000\), less than \(5128/10000\) for mixed input. Thus the `0000` mass \(81/4953\) in the first law exceeds its mass \(81/5128\) in the second. The only eligible even word within one flip of `0000` is itself. These weights are an abstract counter-control to the contrast premise. The legal cross-use control above separately identifies where the sequential coupling can fail under actual complete counts.

## Paired observations and prescribed ends

An independent physical counter checks all 67,968 observation rows in the paired message formulas. The cases include a six-name knot with six- and eight-name children, an eight-name knot with two such children and a terminal pair, the unequal-depth terminal case, and a regular seven-knot six-name part through three observed levels. The recurrence agrees with counts obtained by eliminating the individual physical names. At a fixed entering pair, the complete count samples equally from its whole finite continuation. The successive law instead divides at each knot by its own permitted number of tuples.

The orientation comparison for the regular part below conditions on entering word `00` versus `11`. Actual future counts tilt the first and second observations because their continuation is included in the same three-level cutoff.

| Observed depth | Letters | Whole observation TV, complete counts | Best letter TV, complete counts | Whole observation TV, successive uniform |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | \(657/5297\) | \(657/5297\) | \(1/9\) |
| 2 | 8 | \(11097/386681\) | \(81/5297\) | \(17/729\) |
| 3 | 16 | \(2193/386681\) | \(9/5297\) | \(21896/4782969\) |

In the asymmetric part, retain the first observed four letters and add every descendant letter, giving fourteen observed names. The variation for each pair of entering assignments is the same in both readings, under either law. The common conditional law of the descendants given the four letters explains the equality. The largest differences are \(736/835\) and \(8/9\) for complete and successive counts respectively. In the separate terminal control the unspent pair appears at depth one and has been integrated out at depth two.

Prescribing a particular distant event can still remove an early option. In the regular part, requiring all eight depth-three pairs mixed has probability zero for an equal entering pair and \(4096/768049\) for a mixed entering pair under complete counts. The paired proof controls variation averaged over the actual observation and treats the two orientations and the parity separately. The cross-use tests identify an obstruction to extending the successive coupling to complete counts. Tail triviality on arbitrary orders requires control of the whole outside. [Paired proof](../paired/proof.md)

## Replay

```bash
prlimit --as=402653184 python3 -B research/TAIL-READING-20261211-001/controls/check.py --pilot
prlimit --as=402653184 python3 -B research/TAIL-READING-20261211-001/controls/check.py --output research/TAIL-READING-20261211-001/controls/results.json
```

The capped pilot took 0.03 seconds and 15,144 KiB peak resident memory. The full replay took 1.18 seconds and 72,116 KiB. The selected histories and observation depths are finite checks. [Exact results](results.json) · [Matching code](coupling.py) · [Earlier counting implementation](../../LIMIT-WEIGHT-20261211-001/controls/counts.py)
