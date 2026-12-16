# Two payments that can be completed together

**Standard statement.** For the odd-or-constant eight-name relation, pay two disjoint old pairs \(q,p\), making sixes \(C,U\). Complete the prescribed four-payment test on \(C\) and then on \(U\). All eight payments are possible exactly when, at **one** setting of every other original name, all four combinations of equal fillings \(00,11\) on \(q\) and on \(p\) are missing. In the registered histories each test works alone. Together they work on BB. On AA the first seven payments work, but the eighth is refused with the identical two payers alive.

**Nearest known result.** The earlier joint-permission criterion asks for all orientations of disjoint pairs at one setting, allowing either input parity on each pair. The earlier four-payment receiver tests odd support on one intact issue. Here the two actual receivers impose the particular equal-input parity on *both* old pairs. We check the full relation, single controls, mutual refusal, reordering and what survives pooling the issue names. [Joint permission](../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md) · [One receiver](../FREE-PERMISSION-20261215-001/minimum.md) · [Frozen test](design.md)

## From the old four fillings to the two issues

Write \(M(X)\) when the letters on \(X\) contain both values, and \(p(X)\) for parity. Let \(H\) be the complement of the allowed relation on **all** old living names. A new mixed six of parity \(t\) requires both old input fillings in \(D_t\) to belong to \(H\), where \(D_0=\{01,10\}\) and \(D_1=\{00,11\}\). Indeed these are exactly the allowed inputs of the new copy at that output. A constant output admits at least three inputs, and the fixed total parity of the old missing words rules out at least one from \(H\). Thus a pair is offered if two missing words differ on just its two letters. Each successful step flips total missing parity. [Physical update](../EIGHT-MAKERS-20261211-001/proof/identities.md)

For an entire old exterior \(z\) outside \(q,p\) put

\[
 K_{ts}(z)=\bigwedge_{\alpha\in D_t,\ \beta\in D_s}H(z,\alpha,\beta).
\]

Since \(q,p\) are disjoint old pairs and neither consumes the other's issue, the exact missing predicate after both payments is

\[
                  M(C)M(U)\,K_{p(C),p(U)}(z).                    \tag{1}
\]

The two orientations of the second pair each require both orientations of the first. All four tests retain the same \(z\). In particular the earlier question \(J\) is exactly \(\exists z\ K_{11}(z)\). If (1) is nonempty it pulls back to missing words at both earlier cuts, so the two payments really are legal in sequence.

At the 40-name opening the acting condition is \(M(A)M(B)[p(A)+p(B)=1]\). The four A names are 41–44 and B is 51–56. The other 30 names form two common nonempty factors, a mixed even six and four mixed sixes of odd joint parity. These are the actual factors after the registered eight preparatory payments. [Single-start preparation](../GROWN-PERMISSION-20261215-001/recognition.md) · [Remainder predicates](../COUNT-DEPENDENCE-20261215-001/balance/proof.md)

- **AA.** Here \(q=(41,42)\) and \(p=(43,44)\) use all of A. For every orientation to mix A requires \(t=0\) or \(s=0\). Otherwise the two \(00\) fillings make A constant. The remaining condition is \(M(B)[p(B)=1+t+s]\). Each old pair separately admits both equal fillings by keeping the other pair opposite and B mixed even. The very same B setting witnesses both separate capabilities. It cannot witness all four combinations of equal pairs.
- **BB.** Here \(q=(52,53)\), with the same \(p\). Write \(D=(41,42)\) and \(V=(51,54,55,56)\). The conditions are \(M(D)\lor s=0\), \(M(V)\lor t=0\) and \(p(D)+p(V)=1+t+s\). A spent opposite pair already mixes its original group. A spent equal pair requires its remainder mixed in both orientations. For \(J\), take \(D=01\), \(V=0011\) and any missing assignment in the common factors. All four old fillings work here, which also verifies each single equal-filling test. More generally \(D=01\) and a mixed \(V\) of parity \(t+s\) realize every parity pair.

The table counts supporting settings on the **six** acting exterior names. Multiply each entry by the same number of missing settings on the other 30 to count the full exteriors. There are 30 mixed even words and 32 mixed odd words on an issue.

| Preparation | \(K_{00}\) | \(K_{01}\) | \(K_{10}\) | \(K_{11}\) | Missing words on the 18 acting names |
|---|---:|---:|---:|---:|---:|
| AA | 32 | 30 | 30 | 0 | 86,400 |
| BB | 32 | 16 | 28 | 12 | 83,328 |

For instance at BB with \(t=1,s=0\), \(V\) must mix and \(D\) must match its parity. There are two D words at either parity and \(6+8\) mixed V words. Summing each row weighted by the two issue-class sizes gives the last column. No renaming identifies the whole openings. At 40 both \(q,p\) are offered on either choice, and \(p\) survives \(q\) literally. Exchanging the two names of any of these pairs also preserves the 40-name relation. Permutations within the original groups carry the calculation to every placement of these disjoint AA or BB roles. At 48 even the **entire menu** agrees up to renaming. Its complete parts have sizes 18, 6 and 24 in each history.

To verify the 18-name assertion, at AA a reversal across \(C,U\) can exchange \((t,s)=(1,0),(0,1)\) with B fixed even. For one B letter and one issue letter keep the other issue even. For two from one group use opposite letters. Choose unmarked letters mixed and fit the total. At BB, for two old names keep \(t=s=0\), releasing both old mixing conditions. To reverse one C letter and an old name keep \(s=0\) and keep V mixed in both orientations. For one U letter and an old name keep \(t=0\). If the old payer is in D, fix the other D letter opposite it in the orientation \(s=1\). If the payer is in V, keep D mixed. In either case unmarked V letters can fit total parity. For two issue letters from different groups choose D and V mixed and reverse both issue parities at fixed sum. A within-issue pair may use opposite letters. Each case allows both orientations at the same surviving setting. The common factors have their previously proved complete menus and their fixed parities forbid crossing offers.

## The last pair and the effect of withholding

For an issue \(X\) of entrance parity \(w\), start at \(M(X)[p(X)=w]\). Pay two pairs of X names for \(E,F\), then one remaining X and one E for \(G\). Denote the last X name by \(r\), the five E survivors by \(P\), and the parities of \(F,G\) by \(f,g\). The exact three-payment missing predicate is

\[
          M(P)M(F)M(G),\qquad w=1\ \lor\ f=0,\qquad
          r+p(P)+f+g=w+1.                                       \tag{2}
\]

This follows by requiring both orientations of each spent pair. After the two doubles the two residual X letters must be opposite unless E or F has even parity. At the third payment one orientation makes those two X letters equal. Their old total then requires the E and F parities to sum to \(w\). At \(w=0\) both must be even in that orientation. At \(w=1\) at least one already is even. Varying the E payer in both orientations requires \(P\) mixed. Substitution gives the equation. At either entrance, mixed even \(P,F,G\) and \(r=w+1\) witness (2).

Paying \(r\) and a specified F letter for a fourth issue \(L\) cannot work at \(w=0\), as the two fillings would reverse \(f\). At \(w=1\) the **whole** resulting predicate is \(M(P)M(F')M(G)M(L)\) with odd total parity, where \(F'\) is the five-name F remainder. Indeed \(r\) plus the spent F letter equals \(1+p(L)\) in both fillings. Requiring F mixed in both is precisely \(M(F')\). This predicate is nonempty, for example with the five \(P\) letters mixed odd and the other three groups mixed even. This recovers the established four-payment test at every fixed exterior that supplies the respective entrance. [Earlier derivation](../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md)

For any two prescribed internal sequences on \(C,U\) restricted to their respective descendants, the full terminal table is the union over \(t,s\) of the two updated local tables at \(t,s\) times \(K_{ts}(z)\). To see this, fix a terminal word with all old exterior letters \(z\). The present total of the C-descendant letters plus the number of C-side payments gives the old parity \(t\), in every required backward filling. The same holds for \(s\) on the U side. Undoing disjoint payments therefore checks all combinations of their fillings at exactly this \(z,t,s\). The old product at that setting in (1) makes the two checks independent. This works for every interleaving respecting the within-issue dependencies. A nonempty terminal table supplies a missing witness backwards at every prefix.

Thus completing a single test on C requires a supported \(t=1\), and completing a single test on U requires a supported \(s=1\). Each is possible at 48 in **both** preparations. The full first test on C and the first three payments on U require just a supported \(t=1\), since (2) is nonempty at either \(s\). The seven-payment prefix works even on AA at \((1,0)\). The eighth payment additionally requires \(s=1\) on that same surviving sector. It succeeds exactly at \(J\). BB has a witness at the displayed \(D,V\). AA has none, at any exterior.

For literal payers one eight-payment list uses (57,58), (59,60), (61,69), (62,75), then (63,64), (65,66), (67,93), **(68,99)**. In both histories 68 and 99 have been available since the second U-side payment and both are still living among the 76 names at the trial.

- Omitting the C test leaves the full U test possible on both. Taking only its first three C payments also leaves the U test possible, using \((0,1)\) on AA. A further control of equal length replaces the fourth C payment by (81,82), two names of the newest G. In (2) that pair can reverse with opposite letters at both entrance parities, keeping all other groups fixed. All four U payments again work on both, now with the very same U-side issue numbers as in the original order.
- To see a change with the trial candidates **already born**, take the three C preparations, then the three U preparations. At this single cut the two last pairs are (62,75) on C and (68,93) on U. They are disjoint and individually offered on both histories. Withhold (62,75) and (68,93) can pay on AA. Take (62,75) as the seventh payment instead, then try the literal same (68,93). It is refused on AA and offered on BB. The U-side F issue is numbered differently in this delayed order. Matching each entire issue by its producer transports this check to the original order without silently reusing a payer. Exchanging C and U gives the reciprocal refusal on AA.
- A simpler, outside comparison becomes possible once the C test is completed. On AA, U is then a separate even mixed six, so \(U_1\) cannot meet old name 54. On BB at \(t=1\), take \(D=01\) and \(V=1110\) in the listed order. Reversing 54 changes \(V\) to 1010, both words mixed. This accompanies \(s=0\) changing to \(s=1\), achieved by reversing \(U_1\) with its other five letters mixed. Every chosen C-descendant word stays fixed. Thus an immediate menu can already display an outside difference at that cut. The eight-payment trial obtains its difference wholly through the two issues.

## What the origin records certify

With C and U separately marked, each displayed four-payment record uses all six distinct original slots of its source. It uses one slot each from the first and second new issues. There are \(\binom62\binom42(2\cdot6)6=6480\) slot choices. Each is carried to any other choice by permutations within the source and the matched issues, with each spent slot matched consistently. The two blocks give \(6480^2\) full named realizations on BB. The seven-payment prefix has \(6480\cdot1080\) on each. Every offered finite history has positive probability under the stated draw. The exact record never uses an older payer, and (1)–(2) exclude every rival slot assignment on AA. Counting realizations alone does not compute their mass.

**Pooling just C and U.** Give their twelve names a single origin T, keeping older names distinct from T and each subsequent issue identified by birth. The pooled eight-payment event still requires \(J\), even though the apparent blocks may now use a mixture of C and U slots. All twelve slots of T must be spent. The eight payments separate into four sequences of two. Each spends two T names \(i,j\) for an issue \(E\), then a third T name \(k\) and one E name \(e\) for a further issue \(G\). Distinct sequences use disjoint inputs and outputs. Fix any putative terminal missing word, including its entire old exterior. In this sequence the five E survivors \(P\) and all of \(G\) must be mixed. Requiring both old fillings twice gives

\[
               k+e=1+p(G),\qquad i+j=1+p(P)+e,\qquad
               i+j+k=p(P)+p(G).
\]

Both choices of \(k\) occur, and for each both choices of \(i\) occur. Thus the old letters on this triple range over the **entire** class of its prescribed parity in the required fillings. All combinations across the four triples are required, at the same exterior.

On a proper subset of a triple, every assignment extends to either prescribed triple parity. A whole triple of parity zero permits the all-zero word and excludes the all-one word. Parity one reverses those answers. To guarantee the original C is mixed in **every** filling, C must therefore contain a whole odd triple to exclude all zero and a whole even triple to exclude all one. Otherwise each triple can give every one of its C letters the same offending value, independently of the others. Those two whole triples exhaust the six C slots and give them odd total parity. The identical argument applies to U. The terminal word therefore needs \(K_{11}(z)\). Conversely \(J\) supplies a faithful two-issue realization of the pooled record. This is support equivalence. The pooled event admits extra slot allocations on the positive side, for example exchanging which issue supplies the first block. Its price requires separate accounting.

**Pooling an issue with older names.** If U is instead pooled with O, after a successful C test on AA the second block can use a six from the untouched 24-name factor. That factor consists of four mixed sixes at odd joint parity. Give the chosen six odd parity and the other three even. All mixed odd words on the chosen six occur at this fixed setting, independently of the successful C test. Its entire four-payment test therefore works and has the same coarser origins. This alias also works if all 48 starting names are pooled. Excluding older names from the pool of twelve is consequential.

The criterion in (1) and the disjoint internal test argument apply to any physical opening of this law with two disjoint old payers' pairs. For the present operational comparison one must also check both individual odd marginals, positive common preparations and live candidates. Separate legal pairs or separate odd-support witnesses alone cannot establish their joint use. The Boolean predicate concerns missing words, while an actual observed payment shows a permission of the unchanged law. No assigned letters are sampled, and the argument supplies neither independent settings chosen by growth nor a probability for other schedules or partially marked observations.
