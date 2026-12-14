# A fourth paid cut at the widest marked pair orbit

The 16 types all have exact fresh-copy mean zero at ranks one through three. For 15 of them the unrestricted fixed-rank mean is below one through at least 187. The broadest pair orbit, type 141 with 144 of 325 possible pairs, first exhausted the common two-service estimate at rank 84. Its entire 26-name acting table and source pair occur at birth 42 on the fixed opening. It can supply [two direct unused copies](two.md) at family rank 13. Here its **unrestricted** mean is below $0.149186$ at that rank and below one at every positive rank through **142**. Rank 143 is the first inconclusive estimate for this calculation. [Original two-service ceilings](../reaches/ranks.json)

For this source alone, enumerate the first three services in its **whole family** of 30 names. At each cut retain the actual independent parts, the actual named omissions reached so far, and stock of wholly unused copies. The part allocation and each local pair have their full probabilities. In each part compare the projected missing table of each still-legal omission to the actual projection on the shared names, also forgetting the six if absent. An omitted table contained in the actual one permits no later restored local meeting in that part. All current part sizes for which some omission escapes containment give an upper bound on the size of the family still capable of reaching new losses. Conditional on the cut, the expected future share of its entire descendant family is the current share. Apply the [previous reservation calculation](../../OFFERED-RETURNS-20261214-001/horizons/proof.md) starting at this later cut. It allows all later physical choices and other causal intermediaries. [Projection test](../../OFFERED-RETURNS-20261214-001/horizons/live.py)

The exact mean of this certified upper share after three services is $20285851588099/59358191213475$. Stock is exactly zero. This alone gives all horizons through 112. The same computation at two services reproduces the previous exact fraction $15759509/35102025$ and its first failure at 84.

One more physical service can be bounded without calculating all its postpayment relations. At each three-service cut let $D_i$ be the set of parts where the projection test for reached omission $i$ is positive. For each offered named pair delete all $i$ whose omitted table lacks a paid name. Write $D$ for the union of $D_i$ among those remaining and let $P$ be the part actually paying. Any newly reached omission must come from a remaining $i$ with $P\in D_i$. That new cause has its whole family within the descendants of $P$. Other parts can only retain earlier viable omissions. Consequently the new live share is at most
$$
 \frac{\sum_{Q\in D}|Q|+4\,1_{\{P\in D\}}}{30+4\cdot4}.
$$
Multiply by the actual probability of each next choice. Counting a fresh issuer whenever $P\in D$ and the full pair-marked table matches is an upper bound on new stock. The result is zero, so the stock after four is exactly zero. The mean upper share is at most $1235890568103951159566/4517618911551072852525$. Multiplying it by the reservation estimate starting at four gives a largest bound of $0.998138$ rounded upward through 142, and a bound exceeding $1.00468$ at 143. The comparison uses no hypotheses about how later causes rekindle or how many explanations a payment has. Together with the other 15 ceilings it gives a common unrestricted exclusion through 142 for these sixteen marked types. [Three-service result](later.json) · [Fourth-step bound](next.json)

## Reproduction

The symbolic arm check took 0.03 seconds. One physical return took 2.45 seconds in the pilot, and all sixteen took 34.72 seconds with 56,256 KiB resident. One two-copy tape took 2.26 seconds, and both orders plus the misplaced-cross and alternate-issuer controls took 10.07 seconds. The two-service price pilot took 1.46 seconds. The three-service enumeration visited 3,112 retained prefixes and took 23.68 seconds. Including the fourth-step test took 24.72 seconds with 135,700 KiB resident. The following commands use the repository root as their working directory.

~~~sh
p=research/PAYING-TWENTY-TWO-20261214-001/positive
export PYTHONPATH=tools
prlimit --as=268435456 -- timeout 5s python3 -B "$p/arms.py" | cmp - "$p/arms.json"
prlimit --as=805306368 -- timeout 90s .venv/bin/python -B "$p/returns.py" | cmp - "$p/named.json"
prlimit --as=805306368 -- timeout 10s .venv/bin/python -B "$p/returns.py" --rates
prlimit --as=805306368 -- timeout 30s .venv/bin/python -B "$p/two.py" | cmp - "$p/two.json"
prlimit --as=805306368 -- timeout 75s .venv/bin/python -B "$p/later.py" --depth 3 | cmp - "$p/later.json"
prlimit --as=805306368 -- timeout 75s .venv/bin/python -B "$p/later.py" --depth 3 --lookahead | cmp - "$p/next.json"
~~~
