# Four chances after the answer is fully spent

The [four matched histories](../four/check.md) are indistinguishable at the common answer under transporting all names, even keeping its six W fixed as a set. We choose how to spend it. **After** those preparations we no longer distinguish W, any other earlier issue, or any old name. The observable is about what the next draw makes.

**Same observation in every case.** Draw a completely unrestricted pair. Require it to lose no meeting among old survivors. On the very next draw require one of its six new names to pay with any older partner. Call satisfying both requirements service. Score success if the second draw also removes a meeting between names surviving that draw. The unconditional chance includes both draws. Dividing by service gives the chance within equal opportunities of that kind. For comparison score any loss among old survivors on the first draw alone.

**Two preparations.** After birth 228 pay W's first three slots with 646, 647 and 988 in order. This brings the total to 932 names. The [follow-up](../plan/further.md) spends slot four with 267 from an older intact six and the last pair together. This brings the total to 940, leaving no W available. The five named draws together cost $1/1443290094874376125977600$ from each answer. The earlier paths to that answer have [their own prices](../four/results.json). None of the prices below multiply by that preparation or assume that four equally weighted histories are drawn.

| Earlier parities | After three uses | After all six spent | Given service after all six spent |
| --- | ---: | ---: | ---: |
| 000 | 1592542973/1228172704005 | 5702953401/4532352799348 | 17.929742% |
| 011 | 530522514/409390901335 | 7124251113/5665440999185 | 17.918574% |
| 101 | 1257237851/982538163204 | 1405801557/1133088199837 | 17.509162% |
| 110 | 1256452045/982538163204 | 2809814571/2266176399674 | 17.498024% |

[Every part at 932](results.json) · [Every part at 940](spent.json) · [Independent counts](../review/four_states.json)

All four histories have two ones among the six raw choices. Each of the first two parities matters for these odds holding the other fixed, with the third chosen to retain the same even answer. The four values persist even among service cases. Thus two binary settings are distinguishable by their **predictive distributions**. A single draw does not reveal them. No one issue has been shown to carry two independent bits. The first three prescribed uses write a difference into the older groups. An interchangeable older group could do this too. With the alternative fourth payment against 989 instead of 267, followed by the same last pair, [two cases match again](../four/check.md). If one follows the original renamings from birth 228, including transporting the preparations themselves, all unmarked predictions agree.

## Why the chances differ

All parts except the largest have identical counts and relations across the four cases at each comparison. The largest contains 23 unrestricted single names and ordinary mixed groups under one total parity. After full spending it has $s=518$ names. Its counts of groups of size three through six are respectively $(27,4,28,43),(27,3,30,42),(26,5,29,42),(26,4,31,41)$. This is enough to reproduce the difference without any chronology.

Let $t$ be the number of names in triples, $g$ the number of fours and $l=s-t$. A first payment touching a triple loses an old meeting unless it doubles within that triple. A within-triple double leaves its last name free at the required total and releases an even six, so there is no service with an older partner. Thus $\binom s2-\binom l2-t$ first pairs lose a meeting. This distinguishes only two cases. Among the $\binom l2$ other first pairs, here are the second older partners that give a loss for **one fixed slot** of the new six.

* Start with $t$ partners per pair. A cross shortening a four creates a triple, adding three per four shortened, or $12g(l-4)$ overall.
* A double in a four leaves two names with the condition that they are opposite or the fresh parity is even. Paying one fresh name with an exterior name forces the pair opposite. Paying it instead with one of the two makes both completions possible only when the old pair and the fresh six have equal parity. This fixes the exterior parity, separating the other old name of the pair from that exterior. Either way every one of the $s-2$ old partners wins, adding $6g(l-2)$ above the baseline.
* All other doubles have at least three old names remaining. Their mixing condition when a fresh name is used creates no new separated pair except when the older partner shortens an existing triple.

This gives $t\binom l2+(18l-60)g$ combinations for one slot. Multiply by $24/[N(s-1)(N+4)(s+3)]$ for this part’s contribution. The exact cases are counted in [the independent calculation](../review/four_states.py). Pricing each pair from a part of size $s$ at $2/[N(s-1)]$, using all six fresh slots and including all unchanged parts gives the two global observations above.

## Reproduction

Run from the repository root. The first single-case pilots took 0.46 and 0.55 seconds. Both full panels took less than 1.5 seconds each and peaked below 50 MiB. The script groups pairs by the exact ordered words of a block, the positions paid, and whether both names belong to the same block. It sums all multiplicities. Exchanging equal blocks, or members of an ordinary mixed group, is a permutation of the relation.

~~~sh
f=research/AFTER-USE-20261214-001/unmarked
prlimit --as=536870912 -- timeout 60s .venv/bin/python -B "$f/free.py" 4 | cmp - "$f/results.json"
prlimit --as=536870912 -- timeout 60s .venv/bin/python -B "$f/free.py" 4 --finish | cmp - "$f/spent.json"
~~~
