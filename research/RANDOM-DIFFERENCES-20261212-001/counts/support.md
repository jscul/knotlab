# What four old names have to do

Use [the two preparations and the draw](../instrument.md). A report at births $n+1,n+2$ uses two disjoint pairs of old names. Call their union $S$. For a new report all six possible input pairs on $S$ were offered in the first history at stage $n$. We need an upper bound on how many such supports can work. There is no assumption that $S$ was drawn uniformly.

## Keep the same grouping in the two calculations

At a fixed admissible older setting the internal missing set starts on the six $Q$ with the words containing both letters and of parity $q$. The first preparation has only $q=0$. The second also permits $q=1$. At stage $n$ the total parity is $q+n$ modulo two. The [two-completion calculation](../../EIGHT-MAKERS-20261211-001/proof/identities.md) acts separately at each setting. Any difference at a tested pair thus needs the odd entrance.

Apply [simultaneous tracking](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words) to both entrances. Initially use one group of size six in one collection and set its parity to $q$. At every stage the missing words have the form

$$
\prod_{P\in\mathcal P} M(P)\ \prod_G M(G)\quad B_q(z,p(C_1),\ldots,p(C_k)).
$$

This is a conjunction. $M$ requires both letters. Each collection $C_i$ is the union of its disjoint groups $G$ of size 3 through 6, $p$ denotes parity, $z$ lists the remaining single letters, and $\mathcal P$ holds the explicitly released mixed pairs. The partition is updated from the chosen names alone. Only the last predicate can depend on the entrance. In particular a cross shortening a mixed triple to two requires those two to be mixed for **both** entrances. They separate as an identical factor, with all their subsequent descendants also identical and separate. A double on a triple is a different operation.

By [the menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) the first history has disjoint complete menus. Its internal missing set is a factor of the full missing set since its entrance is fixed and all later writes are internal. Every internal name is eligible. A collection always lies in one menu, by the [offer calculation](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-offers-and-the-changes-in-weight). Menus may split and never rejoin. The product here is a description of missing words, not of the allowed relation.

## Two ways to pay for a new difference

For counting only, partition each first-history menu into its collections and one singleton per $z$ letter. An explicit mixed pair forms its own menu, which cannot have four inputs. Call an old offered pair *between* if its members lie in different sets of this partition. Thus a pair from different groups of the **same** collection does not count. This definition uses the tracking calculation, not any tag provided to a draw.

**Claim.** At a new report, either all four old inputs belonged to a single tracked group, or $S$ met at least three sets of this partition. In the latter case there were two disjoint between pairs covering $S$ in the earlier menu. They need not be the two pairs actually drawn.

**Proof.** A cross between the two outputs exists at a fixed entrance precisely if, at one fixed assignment off $S$, all eight words of a parity on $S$ are missing. Indeed flipping one name in each output toggles both required input sums. Each of the two choices of sums requires both orientations on each input pair, giving $2\cdot2\cdot2$ old words. Conversely a mixed six with prescribed parity can be chosen so that a specified letter can flip while the six stays mixed, by keeping the other five mixed. Thus either orientation of the two sums can be realized. See the [structural calculation](../criterion/proof.md).

Suppose $S$ is not contained in one group. Every group it hits is hit at most three times. The eight odd-entrance witnesses therefore realize every assignment on its hit letters. At least two unselected letters of that group must remain, and those letters must already contain both values. Otherwise one choice of the selected letters would make that group constant. The exception for four hits really matters here. Four bits of a prescribed odd parity can never all agree.

Assume $S$ meets only one or two sets of the partition. For one collection choose any feasible tuple of the even-entrance predicate. For two sets choose an offered pair across them in the first history. Its two witnesses give feasible even-entrance tuples differing exactly in those two arguments, which are collection parities or single letters. In either case fix all unaffected letters at a witness and in each hit group fix its unselected letters to contain both values. This can change which parity is needed on the selected letters but imposes no other condition. For one set the prescribed parity gives all eight assignments. For two sets each tuple gives four assignments and toggling both arguments gives the other four of the same total parity. Off $S$ the letters stay fixed. Hence there would be a cross in the first history too, a contradiction. With at least three sets the multiplicities are $2,1,1$ or $1,1,1,1$. In both cases pair the four across sets twice, using the complete menu. This proves the claim.

This bound deliberately leaves all four hits within one group as a separate cost. No assumption is made that a separation concerns a small part, or that the two draws are independent after conditioning on the four input names.

## A reachable exception

The referee found a history in which a single group really does supply all four inputs. The [finite replay](play.py) uses the last four names 47 through 50 of the first output. First use two other names of that output in separate crosses with the original six. On **each** resulting six separately use the four ordinary births and spend one of the 36 cross pairs between the last two groups. Both spends are legal in both histories. These two tests force odd parity on both earlier sixes in any surviving witness. Now double the four reserved names twice. All six earlier pairs were offered. The two groups at births 14 and 15 have 0 versus 36 offers. If just one of the two parity tests is made, the answer is 36 in both histories. [Trace](traces.json) · [Calculation](../review/main.md)
