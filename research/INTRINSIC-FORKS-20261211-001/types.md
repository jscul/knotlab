# What remains fixed when another knot is written?

Write $t$ for the number of knots so far, including the seed. A maker supplies an input of a birth when one of the names it made is used in that birth. Build the ordinary graph of physical knots with a separate link for each shared name. We need only that graph with its actual names, with no preferred spelling or drawing. The [distance test](../BOND-WIDTH-20261211-001/bonds.md) can also recover the supports if supplied with the bond distances.

## An earlier part that can be read without a seed

Use the [erased-order theorem](../FORKING-READINGS-20261211-001/erasure.md) to identify the component $C$ of possible seeds linked by double uses. Leave the directions **within** it unspecified. Every other link has a determined earlier and later end, with none directed into $C$. On extension, $C$ can acquire new vertices by doubled uses from its members. It cannot acquire an old vertex from outside, because a new vertex takes only two inputs, and no link between older vertices is added. The same theorem applied to the longer history preserves the earlier directions outside $C$.

At a holder $v$ stop on reaching $C$ when tracing the two actual predecessors backwards. Remember the full rooted directed multigraph of those predecessors, with the stops marked and repeated vertices kept identical. Discard everything outside these predecessor links, including unused names and all further structure of the stopping points. A point in $C$ has the singleton type. The resulting **type** is the isomorphism class of this finite rooted object. It cannot change. Its height is zero at a stop and one plus the larger predecessor height elsewhere.

One possible fixed total order is by number of vertices, then by the least string giving the flags and directed multiplicity matrix among all numberings with the root first. Only comparisons matter in the proof. Numbering equal types differently at different births would break the test. Any one unchanging total order of types suffices.

**Four uses settle a choice.** At a maker outside $C$, count births taking exactly one of its six fresh names. If there has already been a birth taking two, there are at most four single uses by counting slots. Otherwise the original six is still tracked until its fourth shortening. Each single use shortens it by one, regardless of the other supplier. After four it is a separated mixed pair and can only be used together. These are exactly the [tracking rules](../RANDOM-WIDTH-20261211-001/tracking/proof.md). A fifth single use is therefore impossible. Once four are recorded, their other makers and the four type comparisons are fixed for all extensions. This permits delay without ever revising a completed choice.

## A bound on the multiplicity of every type

**Claim.** Under uniform legal unordered pairs, almost surely a single finite random integer bounds the number of holders of any one type at every size, including the union of the whole history. No universal numerical bound is claimed.

Fix a positive rational $b$ and a starting index $m$. Test only through the first failure of $M_t\ge b t^2$ at $t\ge m$, stopping before the draw there. Here $M_t$ is the physical number of offers. By the [quadratic menu theorem](../RANDOM-WIDTH-20261211-001/rate/proof.md), almost surely some such localization never stops. All estimates below use tests before the next draw.

For an integer $N\ge m$, temporarily give **every** holder of height at most $N$ an individual distinct mark when it appears, also marking those already present. These marks are only for counting. Include them at their vertices in the ancestor types. At size $N$ all types with marks are distinct. Subsequently a birth of height at most $N$ cannot repeat a marked type. At greater height a repeat of a particular type requires the two specified marked predecessor types, since restriction to either predecessor recovers that predecessor's full type. It may additionally require their ancestors to coincide in particular ways. Dropping those extra requirements gives an upper bound.

Stop this count too upon seeing a third copy of any one marked type. Before stopping, any prescribed type can be repeated with conditional chance at most $K/t^2$, where $K=256/b$ suffices. There are at most two holders of each required predecessor type with at most eight names each. This bound also includes taking both inputs from one maker. The chance of any repetition is at most $K/t$ by union over existing types. Hence the expected number of types already doubled before the draw at $t$ and before either stop is at most $K(1+\log(t/N))$. The probability of ever triggering the third-copy stop before a menu failure is at most
$$
  K^2\sum_{t\ge N}\frac{1+\log(t/N)}{t^2}=O_b(N^{-1}).
$$
Along dyadic $N$ this is summable. Take the common probability-one event for all $b,m$ and choose a localization without failure. For some finite $N$ all marked types have at most two holders forever.

By the [finite initial ambiguity result](../FORKING-READINGS-20261211-001/erasure.md), $C$ in the infinite union is almost surely finite. Each vertex has at most eight children. Thus at most finitely many holders, say $L$, have height at most this $N$, even if some came very late. The low-height vertices in any type are determined by that type itself. There are at most $L!$ injections of these vertices into the $L$ temporary marks. Erasing the marks gives an upper bound of $2L!$ on the multiplicity. No such marks are used in the actual reading.

## How many generations could have appeared?

The maximum length of a directed ancestry path through size $t$ is almost surely $O_\omega(\log(et))$. In the same localization, any one older holder has conditional chance at most $K'/u$ of supplying a birth at size $u+1$, since it has at most eight available names and the whole list has $4u+4$. For a path of $d$ successive links written after size $m$, sum over its increasing birth times. Allow at most $t$ choices of starting holder. The chance of any such path before the stop is bounded by
$$
 t\,\frac{(K'\sum_{u=m}^{t-1}1/u)^d}{d!}.
$$
For $d$ a sufficiently large constant times $\log(et)$, the inequality $d!\ge(d/e)^d$ makes this summable at dyadic $t$. Add the at most $m$ earlier links, use monotonicity and take the same countable localizations. The observation needs no time stamps to benefit from these bounds.
