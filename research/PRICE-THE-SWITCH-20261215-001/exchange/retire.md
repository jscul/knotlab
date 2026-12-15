# Divisions at retirement and the matched loss test

I checked the [retirement succession](../update/repeat.md) using the first-name weighting and the chronological quota tree. From the payment which issues a rank-two node, observe the payment where that node leaves and then follow that payment's new node. This is determined by the past at every step. The per-node unit count and the fixed global total account for all simultaneous retirements. [Unit counts](sites.md)

At a live node in a part of size \(c\), splitting its leaves among its branches produces at least \(c-1\) pairs on different branches. Such a pair has whole-draw probability \(2/[N(c-1)]\). The hazard of a traversal or retirement is at least \(2/N\) while the node remains. The sum over \(N=N_0+4n\) diverges, so a further unit is spent almost surely. A nonseed node spends at most four units. Its retirement increases the part count even if other nodes retire at the same payment, and the newly issued node remains available to follow. Consequently there are infinitely many divisions from every observed issue almost surely, simultaneously by countability. Some divisions isolate only the new six.

### A quantitative barrier in two retirements

Before a newly issued six \(S\) pays at all, its rank-two node has six leaf ports and at most one exterior port. An exterior-only payment cannot traverse it. Incidental pruning can only drop the exterior port at fixed zero. Thus if it becomes a separate bare six in this interval, its local minimum is two and it is the independent mixed **even** six. This uses the physical identity of those six names. The assembled odd six in the [matched size control](../controls/six.json) consists of names from multiple issuers.

Take the first touch while the issue remains attached, or its earlier intact detachment. Conditional on a touch there, its single share at each possible preceding history is at least \(12/(12+15)=4/9\). After an intact detachment, three local payments can open the standard fourteen and retire this node with probability \((6/45)(36/91)=24/455\). Its replacement then shares one sum with a designated ordinary five. Until the first touch of this five or of the issued six, they stay together. In a part of size \(11+x\), a successful first single on that six has share

\[
          \frac{6(5+x)}{55+11x}=\frac6{11}.
\]

Following any successful single with \(r=5,4,3\) originals left, observe the next touch of the originals or their latest mixed six. Relative to all such touches, singles on the originals have share at least \(r/(r+6)\). This follows directly by counting \(r(6+x)\) successful pairs among \(\binom{r+6}2+(r+6)x\) when there are \(x\) other names with them. Exterior payments before a touch preserve their joint predicate. The three bounds multiply to \(2/33\). If \(p\) is the conditional probability of intact detachment before the first touch, the probability of a fourth-single barrier within two retirements is at least

\[
  \frac2{33}\left[(1-p)\frac49
                 +p\frac{24}{455}\frac6{11}\right]
  \ \ge\ \frac{96}{55055}.
\]

This conditioning can equivalently be obtained by summing over actual pre-touch histories. While waiting, a fixed surviving name eventually pays almost surely. The bound is uniform and can be multiplied across disjoint unsuccessful two-retirement trials by the conditional probability rule. The derivation gives a lower bound on the barrier frequency test, without asserting the exact overall probability at an arbitrary cut.

At the fourth single, the last two originals become a separate opposite pair. On any legal changed issuance keeping the later four singles, a terminal word making those two equal would allow reverse-filling each of the prior singles with that same letter, making the entire physical issue constant. The four orientations remain available even when the other payer came from earlier work on the issue. Interchanging the two residual opposite originals leaves every other terminal name fixed, so no lost old meeting involving one of them and an outsider can survive on an issuer rival. The opposing pair has genuine old outside meetings immediately before this last single. [Reverse-filling proof](../../CROSSED-RETURN-20261214-001/free/barrier.md)

### Other effects on the same payment

For any endless succession of literal matched losses under this weighting, the [bounded-visit theorem](../../ESCAPING-CAUSES-20261214-001/gap/proof.md) supplies infinitely many visits of size \(<K\) for a fixed finite \(K\), including intervening local services. A succession consisting of the retirement payments being observed has only one possible actual descent. Follow the current node's own part while it is alive and its replacement's part after the retirement. Taking a different daughter before that would prevent ever paying in the required part, since separate parts never rejoin.

At a bounded visit, at most four deliberately specified local pairs through the existing node retire it. Specify the next part's three opening payments if it is an independent even six. On the connected issue take one single, then specify for each of three steps a pair using a new original and a member of the *immediately preceding* issue. Each required pair is legal. The parts these payments use have sizes at most \(K+44\). The test costs at least \(\binom{K+44}{2}^{-11}\) under the unrestricted law. It prescribes the next local service, retaining all work in the other parts.

On the last payment the three-leaf node and its intact companion are joined directly or through the quota-one node made by the preceding service. The two remaining original leaves and no others are detached. The intact companion survives, and the new common node keeps at least the companion and newest issue as neighbours after pruning. The path therefore has only one old retirement. Every surviving old pair losing a meeting uses a member of the detached opposite pair, so **none** of these losses is saved by changing the issuing payment of its three-leaf node. Stopping each unsuccessful test and restarting at the next observed bounded visit gives a uniform conditional chance of ending any such causal tail. Infinitely many unsuccessful disjoint tests have probability zero. This excludes even a hindsight choice among several simultaneous watches along that particular succession; pathways that change which payments are followed remain open.
