# Unbounded essential dependence with a separate doubling counter

## Standard statement

The supplied medium makes infinitely many A and B streams. Each of them makes infinitely many distinct streams. Every non-seed stream has a unique history of productive meetings. Erasing the specified knot of its birth meeting removes exactly that stream and the streams whose histories extend its history. The doubling counter survives each such erasure.

## Nearest known result

The [meeting study](../../MEET-STREAMS-20261210-001/proof.md) supplies signed completion and the doubling counter. The [three-level study](../../LADDER-20261210-001/finding.md) supplies the first-block reading of levels. Its third kind is never read by a meeting. Here the two product kinds each make new streams of the other kind, and the first-block ancestry determines the exact loss after a physical erasure.

## Medium and least closure

The [meeting study](../../MEET-STREAMS-20261210-001/proof.md) proves that in its signed medium, the blocks forbidden one-colour by the seeds are exactly the least forward closure of the seeds, the links and the meetings. The [three-level study](../../LADDER-20261210-001/finding.md) identifies a stream by its first block, the made block whose predecessor is absent. We use that definition, with finite derivations as the test of membership in the least closure.

Use the doubling counter from the meeting study on nonnegative counts with seeds H(0,0), D(0,0) and V(1,0). Its V blocks are exactly V(i,j) with \(i=2^n\), \(n\geq0\) and \(j\geq0\). Add A advancing by \((1,1)\), B advancing by \((1,3)\), the seed A(1,0) and the ordered meetings \((V,A\to B)\) and \((V,B\to A)\) at every pair of counts. The counter reads neither A nor B, so their addition or a product-meeting erasure leaves its least closure unchanged.

Take the sign \(\sigma(V)=j\pmod 2\) from the counter and \(\sigma(A)=\sigma(B)=j+1\pmod 2\). Both A/B links swap the sign, and both meetings take V as the input opposite to the other two main blocks. Their inner names are private. Alternating odd places 1 and 2 along each kind's links, including the counter's private middle blocks, meets the remaining hypotheses of the signed completion argument. Thus least closure gives the exact made blocks of the endless medium. The count \(i\) increases under A/B links and is preserved by meetings. It is an index of the proof.

## Unique first blocks and histories

Use the constant integer label \(m\) on the made blocks of each A or B stream.

\[
A_m:\quad j=i-1+2m,\qquad
B_m:\quad j=3i-3-2m.
\]

The labels begin at an integer on A(1,0), remain fixed along links and are integers after every switch between kinds. At a pulse \(P=2^n\) the two forms agree exactly when their labels sum to \(P-1\). Thus either switch replaces \(m\) by \(P-1-m\). There are no switches at other first counts. At \(i=1\) the seed makes B(1,0), so both kinds have label 0 after that pulse. The two directed meetings at a made A/B pair can return to the same block at that same index. At a pair with neither block already derived, switching cannot supply a finite derivation.

Inductively, before pulse \(2^n\) for \(n\geq1\), both kinds have precisely the labels \(0,\ldots,2^{n-1}-1\), each continuing to the pulse. The reflection sends them bijectively to \(2^{n-1},\ldots,2^n-1\) in the other kind. Both branches have nonnegative second count at every meeting by persistence from the earlier first block. The reflected label in each pair is fresh and a second switch returns to the starting label. Each new label has precisely one earlier stream supplying its first block. All newly made blocks with first counts between the pulse and the next pulse come by links. This proves the induction, including that the finite closure within one pulse creates exactly the indicated first blocks.

Every finite derivation of an A/B block selects a single preceding A/B block at each link or meeting, until it reaches the A/B seed. The other antecedent of a meeting is a counter block. A path so obtained can contain several switches at one pulse, all between the same two blocks. Cancelling adjacent reverse pairs leaves zero or one switch at that pulse. The remaining list is a strictly increasing finite list \(h\) of pulse indices. Conversely, choose any such list, advance the seed stream to its first pulse, switch there, and repeat at the later pulses. The empty list gives the seed stream. If the list is nonempty, the output at its last pulse is the first block of its new stream.

For uniqueness, the reflection at pulse \(2^n\) is XOR by \(2^n-1\) on the labels reached before that switch. If \(m_t\) is bit \(t\geq0\) of the final label \(m\), then \(m_{n-1}\mathbin{\mathrm{xor}}m_n\), for \(n\geq1\), equals 1 precisely when \(n\in h\). The final kind identifies the parity of \(|h|\), which recovers whether \(0\in h\). Kind and label therefore determine the entire history. Reading off a history from its label is a calculation on the proved closure. It supplies no choice to the medium.

Through pulse \(2^N\) there are \(2^{N+1}\) streams including the seed, with \(\binom{N+1}{d}\) histories of length \(d\). The first pulse makes one stream and each later pulse \(2^n\) makes \(2^n\) streams. A stream first made at pulse \(2^r\) has \(N-r\) immediate offspring through pulse \(2^N\) and \(2^{N-r}\) histories extending its own, including itself. Use \(r=-1\) for the seed. Subsequent pulses give every stream infinitely many immediate offspring. By induction every A/B stream belongs to every finite level of the three-level study's definition. At each pulse the new labels are disjoint from the continuing ones, and the descendants of distinct immediate offspring of a stream are disjoint because their histories extend different prefixes. One infinite descent is the family of histories \((0),(0,1),(0,1,2),\ldots\).

## Deletion and the allowed states

First omit the implication producing a non-seed stream's first block, the last switch of its history \(h\). The deletion retains the counter, all seeds and the reverse meeting. Every normalized derivation in the reduced closure is also a normalized derivation in the full closure. Cancelling a reverse pair only removes steps and cannot introduce an omitted implication. A reduced derivation of a block on a history extending \(h\) would have to use the missing switch, by uniqueness of its history. Any normalized derivation that uses that switch has to reach its specific earlier A/B block at the indicated pulse, so its preceding list of switches is the unique history of that input. Thus every history without that prefix keeps its original normalized derivation. The deletion removes every block of each lost stream, including all later blocks. The normalized derivations use no reverse meetings at births, so omitting one changes no made blocks of any A/B stream.

For example, omit the switch B(2,3) with V(2,3) to A(2,3). This removes the first block of A with label 1 and history \((0,1)\). It also removes every continuation of that history, including the later selected streams on the infinite descent. A with history \(\varnothing\), B with history \((0)\) and B with history \((1)\) all survive. Omitting the unrelated forward switch to B(2,1) removes histories beginning with \((1)\) while preserving the selected descent. Every single productive A/B switch erasure leaves the seed stream and infinitely many of its direct offspring born after that switch.

The omission of the implication is a diagnostic. To realize it with one erased knot, use the meeting study's inner blocks \(x=(p,q,r)\), \(y=(p,q',r')\) and \(z=(p',q',r')\). Erase \((p',q,r')\) at the selected occurrence and keep \((p',q',r)\), the three incident links and all other knots. Every rule of the reduced closure still gives a valid implication, so its made blocks remain forbidden one-colour. For the opposite inclusion, the signed completion argument assigns each block outside that reduced closure the one-colour status M and each block in it the status N. The intact meetings and links complete as in the meeting study. A new case arises at the weakened meeting, with both main inputs N and its main output M. Choose the phase of the alternating odd places of the V stream so the V block here has odd place 2. This choice is compatible with all its links and all intact meetings. With \(v=\sigma(z)\), assign the inner names as follows.

\[
x=(1-v,v,1-v),\qquad y=(1-v,v,v),\qquad z=(v,v,v).
\]

The inner blocks have the required signs with odd places 1 and 0 for x and y. The first input link therefore joins different odd places, and the second input link does so for either odd place of its main input. The output link joins one-colour blocks of opposite signs. The retained knot holds and the erased knot would have all three names equal to \(v\). All other cases at the weakened meeting already complete with both knots. The single-erasure medium thus forbids one-colour on exactly the reduced closure, on the original stream blocks and their stream middle blocks. The same argument applies if the weakened occurrence is a reverse meeting or an unrelated product meeting.

For a productive-switch erasure the input parent and V remain made, and the first block of the output is lost. The new case above then gives a state with the word \(vvv\) on the erased knot's names. Complementing the whole state gives the other one-colour word. The six mixed words are allowed even before the erasure, by taking two parts constant and opposite and the third part free. The reading on those three names therefore goes from six to eight words.

The input pair is also a prime support in the otherwise unseeded signed medium when tested by seeding just those two input blocks. Both imply the output. The V input alone never supplies an A/B seed, and the A/B input alone never supplies V, so neither alone suffices. This assertion about seeding an input pair uses a different premise from the extinction assertion in the full medium. The latter requires the unique histories and the check against same-index self-support.

## Pulse spacing controls

For tripling, take D advancing by \((1,2)\) through a private middle block and keep H through its middle block. A V stream at \(i=a\) meets D at \(j=2a\), so R reaches H at \(i=3a,j=0\), forcing the next V stream. The same counter signs work, including the two flips on the D link. The counter's least closure has exactly the pulses \(P=3^n\). In fact the ancestry and deletion proof works for any prescribed increasing pulse counts \(P_n\) with \(P_0=1\) and \(P_n\geq2P_{n-1}\). After a pulse all labels lie in \([0,P_n-1]\). At the next pulse the earlier labels are at most \(P_{n-1}-1\), and their images are at least \(P_n-P_{n-1}\geq P_{n-1}\). The two ranges are disjoint. As the reflection is a bijection, the first block at each new label again has just one older mate. Histories can be decoded by identifying the pulse at which a label lies in the new range, then reflecting to its older mate until the seed is reached. This preserves the history counts and erasure conclusions even though the tripling labels leave gaps.

For regular gaps, keep H at \(j=0\), replace D by a stream at \(j=1\) advancing by \((1,0)\) through a private middle block, and seed that stream at \((0,1)\). Now each V at \(i=a\) sends R from \((a,1)\) and receives the next V at \((a+1,0)\). All positive first counts are pulses. At \(i=P\geq2\), if both kinds already have labels \(0,\ldots,P-2\), reflecting creates exactly label \(P-1\) in each kind. The counter starts both kinds at label 0 as before. Only the two label-0 streams produce new first blocks indefinitely, and neither new family member produces any further first blocks. The first-block deletion can now leave a later part of the same stream. Erasing the knot in the switch to A(2,3) removes that block. B(2,1) still comes from A(2,1), so it continues to B(3,4) and starts A(3,4) via the pulse at 3. A(3,4) has label 1, the same as the missing A(2,3). This is a rival to lasting loss and to infinite essential descent under equal spacing.

## Height transport to the product-fed test

The map \((i,j)\mapsto(i,3j+5)\) sends the A/B seed to A(1,5), the advances to \((1,3)\) and \((1,9)\), and preserves co-occurrence for the two product meetings. For those two kinds all derived second counts have this form because A/B links increase the second count by multiples of three and both switches preserve it. If V is available exactly at the powers of two with all these second counts, the transported formulas are

\[
A_m:\quad j'=3i+2+6m,\qquad
B_m:\quad j'=9i-4-6m.
\]

At pulse \(P=2^n\), the paired second counts are \(3P+2+6u\), \(0\leq u<P\). For even \(n\), \(j'=5P\) corresponds to \(u=(P-1)/3\) and the new block is B with label \(2(P-1)/3\). This includes the initial B at \(P=1\). For odd \(n\), \(j'=7P\) corresponds to \(u=(2P-1)/3\) and the new block is A with label \((2P-1)/3\). In either case its label is \(\lfloor2P/3\rfloor\). For \(n\geq1\) its older mate has label \(\lfloor P/3\rfloor\), the selected label from the previous pulse. These identities pick the history using every pulse. The product-fed test must establish availability of V and exclude rival returns in its own medium. The transport concerns the A/B rules conditional on their V inputs.

## Scope of the result

This is an exact uniform consequence for a supplied signed medium, with a separate counter, specified seeds and a specified deletion. The choice-count identity is ordinary binary arithmetic. It explains how two repeating kinds can keep making streams with distinct histories.

The [finite check](check.py) computes least closure directly on blocks and compares it with the formulas above. Through pulse 64 it checked all 128 first blocks and 3,242 A/B blocks, 127 productive omissions and 127 reverse omissions. It also checked every A/B block of the transported restriction, all 31 productive and 31 reverse omissions through tripling pulse 81, and the rival return under regular gaps through first count 16. Removing the entire B-to-A family made the first-block check fail for doubling and tripling at depth 2. The affine reading with offset 4 gave a different roster, and doubling lacked the regular-gap rival. The depth-4 rehearsal took 0.13 seconds, and the full check took 0.81 seconds with Python 3.13.3. These are same-task comparisons of different calculations, class V1. The output records the finite bounds and selected first blocks. [Results](checks.json)
