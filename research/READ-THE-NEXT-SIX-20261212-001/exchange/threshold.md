# An exact threshold for which names can meet

**Theorem.** Start with the eight-name knot and use any legal births of the [same kind](../instrument.md#information). At every finite stage give equal weight to each missing word on **all** the available names. Let $d(i,j)$ be the share that leave the missing list on exchanging names $i,j$. For distinct names,

$$
 d(i,j)<\tfrac12\quad\Longleftrightarrow\quad i,j\text{ can meet},
 \qquad
 d(i,j)=\tfrac12\quad\Longleftrightarrow\quad i,j\text{ cannot meet}.
$$

No preference, supplied division or actual sampling of words is needed. Together with the [triangle inequality](proof.md#one-calculation-with-two-readings), the exchange count gives a geometry of roles with all current meetings read at one threshold. Its zero classes distinguish roles within the groups. An extra [two-letter count](sixes.md) identifies the sixes usable for the next short return. These statements concern the law on eight names. They do not assign locations to the names.

## The representation used only for the proof

By the [complete-menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus), the missing list factors across the components of the available meetings. A pair in different components has comparison one half by [the product calculation](proof.md#one-calculation-with-two-readings). For the converse we use the same proof's auxiliary tree representation. We recall the necessary properties so the hypotheses of the counting argument are clear.

* Each surviving component has a tree of local parity equations. Available letters occur at its ends. An internal bit occurs at each of two adjacent equations. For each missing word its internal values are unique. Offshoots with no available letters have therefore already been resolved by fixing their attachments. Each remaining place admits both values.
* The equations at the blocks have no exclusions. At a knot with incidence bits $y_{vB}$ the exclusions before fixing places are the two constant physical assignments. For constant $c$, every available letter there is $c$ and $y_{vB}=|I_{vB}|c$ modulo two, with $I_{vB}$ the group of shared names in that incidence. These are the original incidence coordinates.
* Complementing all available names flips each available letter and changes $y_{vB}$ by $|I_{vB}|$ modulo two. Indeed its defining sum of charges changes by the number of available places on the far side modulo two. Summing all the even physical arities on that side gives this same parity since its internal names count twice. This action preserves each local table. A place fixed in the reduction cannot change under complementation. Substituting it therefore retains both exclusions or removes both together. The surviving local actions can be applied on just one side of a severed incidence, changing that attachment according to its own parity.
* For any two names in one remaining component there is a pair of missing words differing exactly there, again by the complete-menu theorem. The table argument below needs this existence even if some local orientations are impossible.

## Counting the two kinds of completions

Work in one component. Counts elsewhere cancel. Let $P,Q$ count fillings of the other letters for the endpoint values $00,01$ respectively. Complementation gives counts $P,Q$ for $11,10$ respectively. Let $O$ count fillings working for **both** $01$ and $10$. The denominator is $2(P+Q)$ and the numerator is $2(Q-O)$. It suffices to show

$$
                         P-Q+2O>0.
$$

Use the unique sequence of local tables joining the two ends. A fixed assignment of all other available letters fixes the bits entering from all side branches by summing their parity equations. The choice of the first endpoint then fixes successive path bits uniquely. Flipping it and the last endpoint flips every intermediate bit if both words work.

If a bit along the way is unchanged by complementation, complement one side at that bit. This bijection gives $P=Q$. Apply it to both rows of an existing two-letter flip if its end letters are equal. The resulting flip has opposite end letters, so $O>0$.

Otherwise every place along the sequence changes under complementation. At each table let $N$ count fillings of all its side branches for the two specified path values. Let $T$ count those same fillings required also to work with both path values flipped. The product of the successive $N$ matrices counts the endpoint fillings. In the same way the product of the $T$ matrices counts joint fillings, since parity determines the whole second assignment from the first. There is no multiplicity for unobserved variables. In particular

$$
 N=\begin{pmatrix}a&b\\b&a\end{pmatrix},\qquad
 \prod N=\begin{pmatrix}P&Q\\Q&P\end{pmatrix},\qquad
 (\prod T)_{01}=O,\qquad P-Q=\prod(a-b).
$$

Here the first symmetry, and the same symmetry of $T$, follow by complementing all side fillings together.

At a block or any table without exclusions, $T=N$ since flipping the two bits preserves parity. At a knot with exclusions, both path bits change under complementation. The excluded orientations must therefore be $00$ and $11$. If no other place changes under complementation, the exclusions refer to the same remaining values, so both equal orientations are removed together and $T=N$ again. Otherwise one changing side place supplies a bijection of even and odd side fillings before the local exclusions. Complement its entire branch. Thus both pre-exclusion counts are $b$. The removed fillings for $00$ and $11$ are disjoint and of equal number $e$, giving diagonal $a=b-e$ for $N$, diagonal $b-2e$ for $T$, and off-diagonal $b$ for both.

If $P>Q$ we are done. If $P<Q$, take in each $T$ the orientation of the larger entry of $N$. That entry survives unchanged and is at least $|a-b|$. An odd number of the choices change the bit, so the contribution to $O$ is at least $Q-P>0$. Finally, if $P=Q$, some $a=b$. The preceding calculation shows that both orientations then survive at that table with positive weight. Elsewhere at least one orientation survives by existence of the two-letter flip. Use the tie to end opposite. Again $O>0$. This proves the threshold.

## Scope and independent checks

Fixing six seed letters to zero leaves only $11$ on the two remaining letters in the missing list. Their exchange count is zero but they have no two-completion witness in that slice. This is why the theorem uses the whole present table.

On all 36 stages from the four previously saved unrestricted histories, the threshold and the independent offer test agreed on all 11,856 named pairs, 11,312 admitted. The largest comparison on a legal pair there was $5/18$. These are repeated stages of four histories, not independent samples. The proof supplies the universal statement. One history took 0.25 seconds. The full comparison took 0.62 seconds at 51,656 KiB under a 512 MiB cap and repeated identically.

[Question and scope](threshold-question.md) · [Code](roles.py) · [Counts](threshold.json) · [Where even exact comparison fails](sixes.md)

    set -o pipefail
    here=research/READ-THE-NEXT-SIX-20261212-001/exchange
    timeout 40s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$here/roles.py" --saved | cmp - "$here/threshold.json"
