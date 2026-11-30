# Why the two-holder rule forces the parity zero

**Every finite system of unsigned not-all-equal laws, each on at least three distinct places and with at most two holders per distinction, admits all eight words on the parities of any three disjoint blocks of three.** Thus **zero** ordinary-growth stages could contradict prediction O3, even before its single-knot and birth tests. The proof reduces the unbounded number of laws and distinctions to an exhaustive check on nine distinctions. A third holder suffices to produce the excluded pair of words in a supplied arrangement. [Finite counts](parity_two_holders.json) · [Positive controls](parity_controls.json)

## Forgetting everything outside the nine

Call the nine block distinctions *read*. Split each occurrence of a read distinction into a separate loose copy. When projecting, prescribe the same value to all copies of the same distinction. The remaining shared distinctions outside the nine now separate the knots into connected parts. These parts can be completed independently once the read values are fixed.

In a part with a tree of meetings, forgetting the distinctions that join its knots gives one signed not-all-equal law on its loose places. For two knots meeting at one distinction, a constant value on the other places of either knot forces the shared value to its opposite. The two requirements conflict precisely when the two groups are constant with opposite values. This gives one not-all-equal law after reversing the signs of one group. Repeating the calculation on a tree gives a common sign to the places of each knot, opposite signs at successive knots. If the part has a loose distinction outside the nine, choosing it can always satisfy the resulting law. [Earlier gluing calculation](../../NAE-LAYER-20261127-001/referee-R1/lemma_arguments.md)

A part containing a ring, including two meetings of the same pair of knots, imposes no condition. Keep enough meetings to form a tree and split each of the other shared distinctions into two loose copies. The tree excludes just two opposite words. For any fixed values on a nonempty set of original loose places at most one of these two words can match. Each split pair can now take 00 or 11, so at least one choice avoids the forbidden word. If there were no original loose places, a part with \(t\) knots and \(e\) meetings has \(2e\ge 3t\), so at least two meetings were split and their four or more choices include an allowed word. Read copies that came from the same distinction can therefore be prescribed equal. [Earlier ring calculation](../../NAE-LAYER-20261127-001/referee-R1/lemma_arguments.md)

Keep only the nontrivial laws on read copies. Each comes from a tree with \(t\) knots, hence at least \(3t-2(t-1)=t+2\) loose occurrences, all read. A distinction appearing with both signs makes the law automatic and that law can be dropped. Duplicate occurrences with the same sign can be replaced by one. Each remaining law uses at least **three distinct** read identities. For one knot this holds by assumption. For two knots each has at least two distinct loose places, and their groups have opposite signs. If both groups used only the same two identities their law would be automatic. For three or more knots, at least five occurrences, at most two per identity, require three identities.

There are at most 18 read occurrences in total. With at most five remaining laws, select any three distinct literals of each. Satisfying the resulting signed three-place law satisfies its original law, and no distinction has acquired a third holder. If six laws remain, each tree uses exactly three read occurrences. The bound \(t+2\) forces each tree to be a single original three-place knot, so all six laws are **unsigned**. More than six is impossible. This argument covers parts with additional unread knots, repeated meetings and arities above three.

## The finite check

For \(m\) three-place laws, specify how many distinctions each pair of laws shares. No law can share more than its three places in total. Fill any remaining places with distinct loose distinctions. With \(e\) shared distinctions this uses \(3m-e\) identities. Retain all patterns using at most nine and supply the unused identities as free. The enumeration allows coincident supports and disconnected parts. It discards only permutations of the law names. Every unsigned pattern with at most two holders is represented by exactly this data up to renaming distinctions. Reversing every sign of one law preserves it, so choosing its last two signs freely gives all four distinct signed laws on its support.

On all 512 raw words, the check tested every applicable sign choice for every pattern. It examined all \(9!/(3!^3\,3!)=280\) unordered partitions into three blocks. Complementing all nine distinctions reverses all three parities even for signed laws, so four counts give the other four. The minimum in the last column counts distinct **nine-distinction assignments per prescribed parity word**. Each positive minimum proves that word extends in the original system.

| Laws | Signs | Meeting patterns | Partition checks | Least assignments per word |
| ---: | --- | ---: | ---: | ---: |
| 0 | All | 1 | 280 | 64 |
| 1 | All | 1 | 1,120 | 48 |
| 2 | All | 4 | 17,920 | 32 |
| 3 | All | 8 | 143,360 | 24 |
| 4 | All | 21 | 1,505,280 | 12 |
| 5 | All | 20 | 5,734,400 | 8 |
| 6 | Unsigned | 9 | 2,520 | 6 |

All eight words occurred in all **7,404,880** checks. This is an exact finite calculation after the structural reduction. [Code](parity_two_holders.py) · [Counts](parity_two_holders.json)

## Two positive controls with a third holder

- **Strict control.** Take blocks \((a_0,a_1,a_2),(b_0,b_1,b_2),(c_0,c_1,c_2)\). Put a law on \((a_i,b_j,c_{i+j\bmod3})\) for each \(i,j\). The 42 allowed states give **seven of each of the six not-all-equal words**. Each of nine separate law deletions adds three 000 and three 111 states. Zero of 27 single-law comparisons determines a block parity. Each law uses exactly one distinction from each block. [Literal and canonical checks](parity_controls.json)
- **A fresh distinction in the final supplied law.** Use blocks (0,1,2), (3,4,5) and (6,7,8). The seven original knots are (1,2,4), (1,2,5), (1,7,8), (2,7,8), (3,4,8), (3,5,7) and (4,5,6). Add (0,3,6), introducing distinction 0. The resulting 38 states give **0, 8, 6, 5, 5, 6, 8, 0** in word order from 000 to 111. Removing the last law adds five 000 and five 111 states. All eight laws are individually needed and zero of 24 single-law comparisons determines a parity. Some original knots hold two places of one block. The order of addition is supplied. Both controls use at most three holders and lie outside ordinary two-holder growth. The canonical checker, given each control's unsigned source laws and parity definitions with the nine raw distinctions as witnesses, passes K1–K3. [Literal and canonical checks](parity_controls.json)

From the repository root, run the pilot before each full check. All commands below run sequentially. The four-law pilot took 0.60 seconds and the full finite census took 2.96 seconds. The fixed controls took 0.12 seconds together.

```sh
r=research/ONE-RULE-20261130-001/referee-R1
ulimit -v 2097152
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
/usr/bin/time -p .venv/bin/python -B "$r/parity_two_holders.py" --laws 4 >/dev/null
/usr/bin/time -p .venv/bin/python -B "$r/parity_two_holders.py" --output "$r/parity_two_holders.json"
/usr/bin/time -p .venv/bin/python -B "$r/parity_control.py" --first >/dev/null
/usr/bin/time -p .venv/bin/python -B "$r/parity_control.py" --output "$r/parity_controls.json"
```
