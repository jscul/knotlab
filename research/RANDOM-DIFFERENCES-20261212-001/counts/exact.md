# Every finite count has positive probability

Consider **new** differences on two consecutive births, counting a report each time it occurs, even if reports overlap. Under either draw every exact finite total $k=0,1,2,\ldots$ occurs with positive probability. This says more than a positive probability of reaching $k$.

**The finite beginning.** On $Q$ make [the four prescribed births](../../DIFFERENCE-AFTER-20261212-001/transmission/proof.md#four-births-per-fresh-report). From the current group $P$, use two of its names to make $L$, one with one of $L$ to make $I$, one with one of $I$ to make $W$, and its last two together to make $V$. Use $V$ for the next round. Immediately before making $W$, all 91 meetings in the local set of 14 names are available in both histories. The inputs for $W,V$ therefore test a new division, and this gives 0 versus 36. Every consecutive pair in the round except the last has the older output already used. The first birth in the following round uses the preceding $V$. Thus $k$ rounds give exactly $k$ reports, on disjoint pairs of outputs, each after the first using the preceding product. For $k=0$ keep $Q$.

Now on the last $V$ or $Q$ use [six births](../../UNANNOUNCED-BIRTH-20261212-001/return/proof.md#a-calculation-on-an-arbitrary-intact-six). The opening double makes $D$. Cross $D$ with the original remainder, then three more times with the latest output. Spend the remaining pair of $D$ together. Until this last birth the immediately preceding output was always used. The last two fresh groups cannot meet in either preparation. The final six $T$ has identical mixed-even missing words and is a separate factor in both. It and all its descendants are unmarked in the [counting proof](../names/proof.md), because $D$ shortened from six to two by single uses. Every prescribed finite beginning has strictly positive probability under either weighting.

**Uniform pairs.** The [positive product](../pairs/proof.md#why-the-earlier-estimates-apply) applied to $T$ gives positive probability that every subsequent birth occurs there or among its descendants. There are no further reports there, and none across the boundary of the prescribed beginning.

**Uniform first names.** At a deterministic stage $s$ condition on any legal finite prefix. The [release calculation](../names/proof.md#summing-the-shares-on-the-physical-clock) still gives a uniform constant $C$ such that
$$
 \mathbb E_s\sum_{n\ge s} M_n/N_n^2\le C M_s/N_s .
$$
Indeed start the credits only at births $j>s$, keep the same absolute deadlines $Kj$, and telescope the conditional expected marked shares from $s$. The sum of expected releases weighted by $1/N_j$ is at most $M_s/(2N_s)$. The two-credits bound and $N_j/j\le10$ give the displayed inequality. The [potential estimate](proof.md#counting-pairs-from-distinct-sets) then bounds the conditional expected number of new reports with **both** births after $s$ by
$$
 C'\left(M_s/N_s+\Phi_s\right).
$$
The constants do not depend on $s$ or the prefix.

Prescribe a sufficiently long but finite continuation entirely inside $T$ and its descendants. This leaves both $M_s$ and the numerator of $\Phi_s$ unchanged, while $N_s$ grows by four each time. Choose the length so that the conditional expected number just bounded is less than one. There is positive conditional probability of no such later report. A report straddling $s$ is impossible too: the earlier output is from an independent, identical part. This proves positive probability of exactly $k$, without a claim that any waiting name is abandoned forever.

Together with [the arbitrary-prefix continuation](../../DIFFERENCE-AFTER-20261212-001/limits/proof.md#the-separating-pair-is-a-fresh-report), this also explains why a last report need not have a recognizable last moment. After **every** finite common prefix there is still positive probability of a later new report. The four births at the end of that continuation start from an intact six and have all the required input meetings before the comparison. Yet under either weighting the total number is almost surely finite.

**In fact this holds conditionally at every finite prefix.** Count future reports by the birth making their second output, including a comparison across the boundary. For zero further reports start the safe six births on the most recent, and therefore untouched, six. Its first use rules out a boundary comparison and the same two tail arguments apply. For exactly $k>0$ further reports, follow the arbitrary-prefix construction and its repeats only until the $k$-th new one, counting any incidental new reports along the way. It reaches that count since at most one can occur per birth. Use the zero-further argument there. These are positive-probability continuations from each given prefix. This last argument counts overlapping reports, unlike the explicit disjoint witness from the original start.

## Finite checks

[Replay](play.py) uses the [physical menus](../draw/check.md) on both preparations. For $k=0,1,2,5,16,33$ it tested the four-birth rounds, six further births to the identical part and 36 consecutive doubles inside that part. Exactly the requested reports occurred in each case, including the 174-birth path for 33. A separate control used 36 pairs of births after the four-birth report and a double on its second output. Each pair used opposite separated parts, once each, crossing the two newest groups within the chosen part. All 36 designated comparisons were inherited, each after the first descended from its corresponding two outputs. Repeating both actions on a single side instead gave zero of these 36 designated comparisons. The [traces](traces.json) also include reports crossing the boundaries between the designated pairs. The counts concern chosen finite paths. Only the proofs above bound the random tail.

From the repository root, use the command below. The pilot with the extra argument `--pilot` took 0.02 seconds. The full replay took 0.12 seconds, 13,960 KiB peak RSS, and reproduced the saved output exactly.

```sh
dir=research/RANDOM-DIFFERENCES-20261212-001/counts
timeout 60s prlimit --as=268435456 -- python3 -B "$dir/play.py" | cmp - "$dir/traces.json"
```
