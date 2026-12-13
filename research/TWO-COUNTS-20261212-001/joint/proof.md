# What would suffice for the survivors?

**Standard statement.** There is one additional kind of measurement which, taken on at most four old names, suffices for a complete single update in every reachable history. A prediction from the two original fractions alone must recover the particular combinations below. Exactly how much of this information the original fractions contain is the unresolved question.

**Nearest known result.** The [common missing word criterion](../../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md) decides joint permission from a full missing list. The [pair calculation](../transfer/proof.md) recovers the normalized intersections for two names from the original measurements alone. Here we retain unequal and equal spent settings separately. Counting only how many proposals succeed together would lose this distinction.

## Sharing an exterior

For an ordered list of old names $S$ and a nonempty set of settings $U$ on them, define

$$c_S(U)=\frac{|\{z:\ (s,z)\in H\ \text{for every }s\in U\}|}{|H|}.$$

The **same** setting $z$ must work in all rows. In formulas for one birth the first two names in $S$ are always the inputs $i,j$. Write $O=\{01,10\}$, $E=\{00,11\}$, $a=c_{ij}(O)$, $b=c_{ij}(E)$ and $m=30a+32b$. For $X=O,E$, write $w_X=30,32$ respectively. If $R$ is a set of words for additional positions, $X R$ denotes every concatenation of a row from $X$ and a row from $R$.

A surviving setting admitting both rows in $O$ gives 30 nonconstant even words on the six new names. One admitting both rows in $E$ gives 32 odd words. No setting admits both types because the missing words have fixed parity. This is the [eight-name birth identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything). The multiplier of the missing count is $m$. For two fresh names $d'=0,\ u'=16(a+b)/m$.

For a survivor $k$ and a fresh name $f$ put

$$j_k=\sum_{s=0,1} c_{ijk}(O\{s\}\cup E\{1-s\}).$$

All four rows of one parity must work on $i,j,k$. For a common setting the two opposite settings of $k,f$ need the other five fresh letters to be mixed and of a prescribed parity. There are 15 such settings. Complement balance on the new six gives

$$u'_{kf}=1/2,\qquad d'_{kf}=1/2-30 j_k/m.$$

In particular this pair can meet exactly when $j_k>0$. For two survivors $k,l$ put

$$U_X=c_{ijkl}(X\{01\})+c_{ijkl}(X\{10\}),\qquad V_X=c_{ijkl}(X\{01,10\}).$$

The unequal count adds both orientations. Exchange preserves exactly the common part of them and never changes their type. Hence

$$u'_{kl}=\sum_X w_X U_X/m,\qquad d'_{kl}=\sum_X w_X (U_X-2V_X)/m.$$

A name in a separate component is included in these formulas with all its original restrictions. No fixed values on the other names, recorded roles or probabilities of histories enter.

Since the pair theorem already gives $m$, the original question is **equivalent** to determining $j_k$ and the two weighted sums $\sum_X w_X U_X,\sum_X w_X V_X$ for each marked choice. This is necessity as well as sufficiency. For instance $\sum_X w_X V_X=m(u'_{kl}-d'_{kl})/2$. The individual terms of each sum need not be recoverable.

## Why this comparison is bounded

The same construction can propagate more than pair measurements. For a nonempty set of requested output rows, keep the individual surviving names in them. Sum over settings on the unrequested fresh names, at most 64 settings. Discard settings making a required fresh word constant. For each remaining setting, every requested row requires its own two old input rows by the parity of its six fresh letters. Collect these required old rows, keeping the requested old positions, and query their common exterior once. Divide the sum by $m$. Thus a measurement on $s$ output names requires at most $s+2$ input names. This bound gives a fixed finite horizon, without proving that measurements on four names update themselves.

There is a sharp warning even about three names. On the [four mixed triples](../hidden/proof.md#why-the-reachability-condition-changes-the-answer), **all** the quantities $c_S(U)$ through three names coincide for the two abstract signs. Complement a whole triple missed by $S$. This switches total parity, preserves mixing and bijects the common exteriors for every row set. Spending between the first two triples gives different unequal shares between the remaining two, $139/279$ and $140/279$. Thus even this larger input needs four names on that enlarged family. The even sign is excluded by the actual growth law. This example proves no lower bound of four for reachable histories.

## Check against actual births

[Code](check.py) gives the predictor access to the normalized numerical queries alone. It spends one chosen pair on each of eight occasions and compares every output pair with the old conjoin-and-forget checker, also checking the allowed menu. This includes the seed, a cross, the released six, the three kinds of second birth and both pairs on the [18-birth replay](../tree/two.json). There were 8,610 survivor pairs, 1,896 old–fresh pairs and 120 fresh pairs across the eight runs. All 10,626 agree, including 5,500 unavailable survivor pairs and 1,488 unavailable old–fresh pairs. [Counts by trial](results.json).

An initial run retained discarded decision diagram nodes and exceeded its memory cap. Keeping only the two original functions after each 64 tests fixed that without changing the population. The revised pilot including one wide batch took 0.30 s. The full run took 21.35 s and 116,612 KiB peak resident memory.

~~~bash
check=research/TWO-COUNTS-20261212-001/joint/check.py
timeout 100s prlimit --as=536870912 -- .venv/bin/python -B "$check" --pilot
timeout 100s prlimit --as=536870912 -- .venv/bin/python -B "$check" | cmp - "$(dirname "$check")/results.json"
~~~
