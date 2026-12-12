# Exact controls for counting full completions

The deletion formula agrees with direct physical counts on 1,112 sign moments from 33 induced sets. The checks include isolated knots, two loose incoming names, links to earlier and later knots, and histories with writes using names from two different makers. The weighted numerator and denominator contraction bound is less than one at every even arity from six onward.

## Deleting a knot

The independent counter multiplies the local zero-one tables and sums over names outside the reading. It uses exact integers. An explicit assignment loop checks all 5,120 exposed words on the complete first two knots of two histories. One has four six-name knots. The other uses arities six, eight, ten, and six. Each has two writes using names from two makers. Boolean projections check the legality of every written prefix. For each selected moment, the direct counter compares the original signed count to the proposed expression after deleting the earliest knot holding a selected name. The script checks both the expression using the two constant events and the equivalent Fourier expansion, including the normalizer.

If the deleted knot is isolated, its empty set of joined names meets both constant events. The normalization factor is then \(1+2^{2-r}\) at arity \(r\). For a pair at an isolated six-name knot the exact moment is \(1/17\), while leaving out this factor gives \(1/16\). The chronological choice is also needed for the stated bookkeeping. From seed `0–5` and child `(0,1,6,7,8,9)`, choose `2,3,6,7`. Deleting the later knot can expose both `0,1` in the full-subset Fourier term. This selects four outgoing names at the seed, outside the two-outgoing bound.

Set \(A=2/5\) for a selected incoming name and \(B=5/4\) for a selected outgoing name. Let \(p\) count loose names, \(x\) count joined incoming names, and \(i,o\) count selected loose incoming and outgoing names at the deleted knot. The enumeration has \(p\ge1,\ x+i\le2,\ o\le2,\ 1\le i+o\le p\). Joined names carry weight \(B\) at an earlier knot and \(A\) at a later knot. Write \(q=2^{2-r}\) and let \(E_j\) be the sum of weights of joined subsets of parity \(j\). The constant term in the denominator is kept separate. The absolute weighted coefficient sums are

\[
\alpha=\frac{qE_{(i+o)\bmod 2}
  +\mathbf 1_{i+o=p}(1-2q)B^x A^{r-p-x}}{A^i B^o},
\qquad \beta=q(E_0-1).
\]

| Arity | Local cases | Largest \(\alpha+\beta\) | \((p,x,i,o)\) attaining it |
| ---: | ---: | ---: | --- |
| 6 | 66 | \(39089/40000\) | \((2,0,2,0)\) |
| 8 | 96 | \(3681237/8000000\) | \((1,1,1,0)\) |
| 10 | 126 | \(180101673/800000000\) | \((1,1,1,0)\) |

For \(r\ge12\) the elementary bound

\[
(1+A^{-2})2^{2-r}(1+B)^2(1+A)^{r-3}+B^2 A^{r-6}
\]

is enough. The subset sums are bounded by the full product and \(A^i B^o\ge A^2\). In the full-subset term \(p=i+o\), so the exponent of \(A\) in the weight ratio is \(r-2i-o-x\ge r-6\), and the exponent of \(B\) is at most two. The bound is \(95609822843/128000000000<3/4\) at twelve and both terms decrease thereafter. The exact enumeration also checks through arity 24, with 2,010 local cases overall.

## What the cutoff comparisons show

When each knot spends a pair from only the previous knot and leaves its other new names permanently unspent, write \(z\) for the ratio of continuing counts for a specified equal input pair to a specified mixed input pair. If \(s=r-4\) names are outside the two pairs at each intermediate knot, each fixed input and output word has \(2^{s-1}\) odd completions. An equal input gains one further completion when the output is the same constant pair. This gives

\[
z' = 1+\frac{z}{2^s(z+1)},\qquad z_0=1.
\]

The direct count agrees through twelve births at both six and eight. The derivative is at most \(2^{-s-2}\) for \(z\ge1\). At six, the seed pair has equality probability \(9/17\) under successive uniform choices. Under complete counts it is already \(81/145\) after the first birth and stays at least that large at every later cutoff in the chain.

There is no rate in the number of births uniformly over orders. Keep the seed target pair `(0,1)` untouched while extending a chain from `(2,3)`, then write once using the target pair. A direct six-name seed count gives target equality probability \(p=(10z+8)/(18z+16)\) just before the touch, where \(1\le z\le5/4\) is the continuing count ratio of the other pair. The target write changes the probability to \(9p/(8+p)\), a jump of at least \(6/215\) since \(1/2\le p\le3/5\). The exact controls delay the touch by 4, 12, and 24 births. The formula applies to any length of delay.

Fully paired continuations spend all names eventually. At six and eight the controls check three complete layers, reaching 22 and 53 knots. A ragged cutoff includes every knot through the preceding layer and only alternate knots from the final layer. At six the total variation distance on the full seed distribution between these two cutoff choices is about \(0.000116\) at layer two and \(0.0000000203\) at layer three. An induced set containing the seed and all knots in layer two while leaving out layer one gives exactly the isolated seed distribution, as its distant knots share no names with the seed. These are finite illustrations of why chronological size and the extent of the included neighborhood measure different things.

On the six-name fully paired continuation, free counting gives positive probability to all 34 seed words at all three layers. Forcing every terminal pair mixed retains only eight seed words and gives equality probability zero for the measured pair at every layer. Zero pins retain all 34 by the second layer. These controls recover the earlier frozen-pair result with counts as well as feasibility. [Source controls](../../SOURCE-CHOICE-20261211-001/controls/check.md)

## Varying arity and finite changes

Bounded varying arity keeps the uniform absorption probability used by the finite repair proof. Unbounded arity permits a different outcome. In a fully paired order choose \(q_i=4+2i\) fresh names at birth \(i\), and spend every pair at a later knot. The paired order is legal by the same parity forcing that works at fixed arity. One or two mixed outgoing pairs, with all others equal, force either prescribed parity on the incoming pair while excluding a constant word. This propagates at each finite cutoff and forces a nonconstant even word at the seed. For each word on the available names whose parity matches the number of written knots, the shared names can be filled to make every knot odd. This supplies the erasure check.

The published contrast bound for arbitrary outside pins uses only \(q_i\ge4\) and remains valid for varying arities. Conditioned on past letters, use the continuation weights on all fresh words before restricting to the allowed current ones. Each bit has conditional probability at most \(3/4\) for a specified value after revealing any other bits. The probability that all \(q_i/2\) pairs are equal is at most \((3/4)^{q_i/2}\), and restriction to the locally allowed fresh words costs at most a factor \(2/(1-2^{-q_i})<3\) because they include the compatible parity. The resulting bounds hold uniformly over complete cutoffs and pass to the free limit. They also bound the corresponding successive uniform probabilities. The counter tests both protocols on 24 finite cases, using 4 to 14 fresh names, both input parities, and free continuations of alternating six- and eight-name children. [Pinned contrast bound and finite repair](../../SOURCE-CHOICE-20261211-001/weightings.md)

The failure probabilities are summable. Almost surely every sufficiently late knot has at least one mixed outgoing pair. If a finite alteration changed any late pair's parity, choose a latest such change in its continuation. Its child still has its original outgoing parities, including a mixed pair. That mixed pair excludes constants, and the changed incoming parity makes the total even. This is impossible. At least one late pair is mixed, yet an all-zero solution makes it equal. Thus unrestricted arity can prevent almost sure recovery of all finite possibilities under finite alterations, even for the free limit.

## Replay

```bash
prlimit --as=402653184 python3 -B research/LIMIT-WEIGHT-20261211-001/controls/check.py --pilot
prlimit --as=402653184 python3 -B research/LIMIT-WEIGHT-20261211-001/controls/check.py --output research/LIMIT-WEIGHT-20261211-001/controls/results.json
```

The capped pilot took 0.18 seconds and 17,056 KiB of peak resident memory. The full run took 2.26 seconds and 62,264 KiB. The measured histories and sign sets are finite controls. The tail inequalities and the finite-change obstruction above are deductions from the stated estimates. [Exact counts](results.json) · [Counting code](counts.py)
