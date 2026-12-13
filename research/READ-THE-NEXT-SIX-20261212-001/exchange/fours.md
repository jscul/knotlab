# What the three categories forget

**Scope.** The [three categories of comparison](geometry.md#reading-the-groups) suffice on every history using the preference. On an actual history taking a different legal pair they need not even determine the answer for three proposals. This test uses no chosen values on the other live names. [Question](fours-question.md) · [Code](fours.py) · [Receipts](fours.json)

Take the first six births of the least tie order from the seed. On the resulting independent six spend 39 and 40 to make the six starting at 45. Now spend 45 and 46 **instead of** a pair of the remaining four. Write $R$ for 41–44, $A$ for 47–50 and $B$ for 51–56. There are forty available names in all. The unchanged other parts multiply every local count by the same factor. On these fourteen, the missing words satisfy

$$
 p(R)+p(A)+p(B)=0,\qquad M(R),\quad M(B),\quad M(A)\text{ or }p(B)=0 ,
$$

where $p$ is parity, $M$ requires both letters and sums are modulo two. Before the second birth the two groups were mixed with odd total parity. The spent pair must have both orientations of parity $1+p(B)$. If $A$ is constant this works only for opposite letters. This proves the formula in both directions.

There are 6,432 such words. In the order $RA,RB,AB$ the numerators of the normalized changed-exchange counts are 624, 696 and 336. Within each group they vanish. These numbers follow by the [binomial sums](geometry.md#reading-the-groups) or by counting the actual two-row disagreements. Exchanging the two fours preserves the entire matrix if one keeps only zero, strictly between zero and one half, and one half. It changes the exact matrix. Setting $R$ to all zero leaves no words, while setting $A$ to all zero leaves $6\cdot30=180$.

## Three proposals are necessary here

All 91 individual proposals and all 3,003 disjoint pairs of proposals on these fourteen work. For at most two proposals, make the ends of each within-group pair opposite. A group without such a pair has at least two untouched letters, which can be made opposite. There are at least four untouched letters in $B$, so total parity can be fitted as well. Every combination of the proposed flips preserves mixing.

Take the first three members of $R$ separately with the first three members of $B$. One combination of the flips makes $R$ constant. No starting word works. Exchange $R$ and $A$ in the proposals. Now $A$ will be constant at one orientation, so $R$ must have weight two, and the three untouched letters in $B$ must be mixed. These two conditions and the total parity suffice. There are $6\cdot16\cdot6\cdot4=2304$ starting words supporting all eight orientations. Thus **no rule on the three categories alone** can answer every such question, even given the proposed pairs. The same reasoning applies to the menu and the classes taken together.

The physical replay conjoins the original allowed knot and forgets the two spent names at each step. All six orders on the first triple were refused on the third birth with both names still available. All six orders on the second triple succeeded. Direct enumeration also checks every one- and two-proposal comparison. The calculation with one order per triple took 0.17 seconds. The full check took 0.21 seconds at 48,168 KiB and repeated identically. The pre-existing decoder declines the unfamiliar sizes. The exact comparison tells these two fours apart, which leaves open its sufficiency for higher permissions on arbitrary histories.

    set -o pipefail
    timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/READ-THE-NEXT-SIX-20261212-001/exchange/fours.py | cmp - research/READ-THE-NEXT-SIX-20261212-001/exchange/fours.json
