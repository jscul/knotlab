# Can both comparisons identify the actual last two groups?

**Yes.** In the main rule the final two crossed births can exchange order. The last pair of fresh groups is identified up to that exchange. A stricter control changes just the partner of the second cross in the return. Now the current holdings identify the actual final two groups individually, for every order compatible with this rule and the [specified interruption](../instrument.md). No names within a group are distinguished.

## One change to the return

Use the [main rule](../recovery/proof.md) through the first refusal. Write R for the output of its last cross and T for the output of the last double. Both groups are still fresh and the reader identifies them individually. Make a double on R giving D and one on T giving E. Meet R with D, making I. **Meet R with I**, making J. Spend the two remaining names of R, making K. Report J and K. This is the fixed function `unique(knots)` in the [reader](read.py). It always makes this choice. It receives no information about which step is due.

The shared-name test agrees with the main rule until I appears. Now I is the only eligible fresh knot sharing a single name with a single neighbor of the exhausted X. That neighbor is R. The only other eligible fresh knot E shares twice with T. With three names left on R, take R with I. Now J alone passes the same test and R has two names left. Take those two together. The newly exhausted R is distinguishable from the original exhausted S and from X, exactly as in the main recognition argument. Of the eligible fresh knots, just J shares once with R, and just K shares twice. The previous I shares a name with J and is no longer fresh. This establishes the literal chronology on these histories.

## Why the changed partner works

Use a setting witnessing odd R in the missing words at the refusal, whose existence is proved for every first recovery. Fix the other letters, including a compatible parity on T. On that setting R takes all mixed odd words. The T double acts separately and has a nonempty result. On the R side, write p for parity and M for having both letters. Suppress M on each new six in the calculation, requiring it throughout.

After the R double the remaining four letters of R need only satisfy p(R₄) = p(D). A constant remainder has even parity, in which case the two removed letters must be opposite and both completions work. The next cross requires the five left on D to be mixed, and leaves

$$
p(R₃)+p(D₅)+p(I)=1 \pmod 2.
$$

The changed cross requires the remaining five on I to be mixed and leaves

$$
p(R₂)+p(D₅)+p(I₅)+p(J)=0 \pmod 2.
$$

Both equations follow by requiring both old completions of the two consumed letters, whose sum is one plus the new parity. There is no mixing requirement on the surviving R letters. Their final double leaves

$$
M(D₅) M(I₅) M(J) M(K),\qquad
p(D₅)+p(I₅)+p(J)+p(K)=1 \pmod 2.
$$

With D₅ and I₅ fixed, both parity choices of J and the corresponding K are possible. Every one of the 36 pairs across J and K is legal, and an odd J occurs. This calculation followed a subset of the missing words. Requiring both completions preserves inclusion, so these witnesses remain valid in the full reading. Nonemptiness pulls back to every earlier prefix. Fixed total missing parity and the all-zero solution give the other binding tests. The changed birth still uses a descendant of R. Both groups of the first comparison have been used, although only one feeds the final pair.

## Checks and scope

The [control replay](control.py) chooses the greatest pair in the returned set only to give the checker a reproducible representative. It reverses the input list and checks that both comparisons are singletons equal to the two actually latest fresh groups, in order. One path from each of the 23 interruption classes had 0 then 36 meetings. The analytic argument covers every allowed choice. The checker then adds one ordinary five-birth round using the groups just identified. All 23 gave 0 meetings again and an odd first group in the missing words. This extra check uses a supplied continuation. It does not test another interruption.

For the two possible identities of the extra double on Y, exchanging both pairs of shared names and their sixes preserves all ten holdings. Each of the two groups separately can meet an opening group in 36 ways. With one allowed to go first, the other has no meeting with its result. Meeting the two together instead leaves no meeting between that result and the opening group. This was checked both immediately and after one separate internal double on each side. Giving either physical identity to the checker and making that one initial cross allows both recovery rules to finish in nine more births. The [general obstruction](../contribution/proof.md) is independent of these finite checks.

[Recorded results](results.json). A single-class pilot with the first identity test took 3.14 seconds. The full run took 23.85 seconds, with peak memory 133,156 KiB. Run from the repository root.

~~~bash
python=.venv/bin/python
r=research/RHYTHM-RECOVERY-20261212-001/selection
timeout 140s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 "$python" -B "$r/control.py" --pilot
timeout 140s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 "$python" -B "$r/control.py" | cmp - "$r/results.json"
~~~
