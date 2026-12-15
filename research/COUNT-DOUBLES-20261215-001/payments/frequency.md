# Returns occupy a positive fraction of every long line

Consider a gap \(R\) and a target threshold \(K\) passing the [price test](proof.md). Call a reached payment small when its acting part has size **strictly less** than \(K\). There exists \(\epsilon>0\), depending only on these two limits and the prices, such that almost surely every sufficiently long causal line segment starting from one given finite loss contains more than \(\epsilon\) times its length in small payments. Include all switches between causes, even ones chosen after seeing every payment. The length here counts the links. This also bounds the share of small services among the at most \(R\) times as many family payments on these links.

At a source \(h\), run the exploration that accepts only large subsequent losses. Also record all small payments that are reached from these live sources or from \(h\) itself, but do not give them any new services in this exploration. A small payment may be in a part put aside for the supplier inequality. **Use the full family draws for this record**, as in the underlying proof. Record a physical small target once at the instant of the successful comparison even when other incoming links exist. Its number \(j\) among the union's hits is fixed by then. Every path through large intermediates to it has at most \(j\) links. There are at most \(T\) such targets where \(T\) is the total number of hits. This exploration is an observation alongside the unchanged history.

The [exponential bound](proof.md#all-routes-at-once) yields a \(\lambda>0\) and a finite \(C\ge1\) such that, uniformly over histories just after any small source,
\[
 E\!\left(1+\sum_{j=1}^{T} e^{\lambda j}\mid\text{past}\right)\le C .
\]
Indeed sum (2) times \(e^{\lambda j}\), with \(s_0<K\). Use the same \(\lambda\) and a possibly larger finite \(C_0\) at the original fixed loss. This bound pays both for continuing along large losses and for continuing at the first small one. It needs no subsequent small target to be fresh at the end of the exploration.

Now count finite paths by their sequence of small payments. At an intervening small payment use the new exploration **as of that payment**, before observing anything further. Charge \(e^{\lambda j}\) for reaching it, then use its own future price \(C\). The entire future of its predecessor may not yet have played out, so take the conditional expectation separately for each recorded payment at its rank and sum. This works because that payment's record and its weight depend only on the prefix through it. Within a segment between small payments, many routes to the same endpoint may be represented by the same bound \(j\). The future test restarts from the actual endpoint and does not use the incoming rival in later comparisons.

For any \(l\) small payments after the initial source, the expected sum of weights over these sequences, including the last segment through only large payments, is at most \(C_0 C^l\). In the last segment the initial 1 allows an immediate stop. A segment ending at a large payment is covered by the term for its hit in the final exploration. If any represented path has \(k\) links, its weight is at least \(e^{\lambda k}\). Thus the probability of some length \(k\) path containing at most \(\epsilon k\) small payments is at most
\[
        C_0(1+\epsilon k)C^{\epsilon k} e^{-\lambda k}.
\]
Choose \(\epsilon\log(2C)<\lambda/2\). The sum over \(k\) is finite, proving the assertion. Overlap between explorations does not enter the bound. The countable union over finite starting prefixes also covers eventual restrictions and retrospectively selected starting losses.

This is a requirement on survival. It supplies neither the frequency of any particular kind nor a claim of survival at the indicated sizes.
