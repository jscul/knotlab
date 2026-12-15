# Independent review of the three comparisons

All probabilities here draw an eligible name uniformly and then a uniform partner. A named pair in a complete part of size $s$, with $N$ available globally, costs $2/[N(s-1)]$. I recomputed the menus from the eight-name physical incidences, retaining the identities of the six entries attached to each payment. The enumeration of symmetric choices in the four-history test uses the full factor tables to certify the permutations and scores each representative with the physical incidence calculation. The two methods do share the proved two-completion law.

## One older substitute

The three actual watches, in time order, are $(7,32),(13,44),(31,92)$. Each is offered, then refused. Replacing birth five by $(21,10)$ preserves the first and last watches. Birth seven still loses its own watch. Replacing birth seven by $(39,21)$ preserves the last watch **while still losing the seventh-birth watch**. All six earlier retirement doubles really occur on every tape. Their placement before or after the third supplier double, as well as leaving the receipts intact, gives the same three comparisons. The full costs from the seed are respectively

| Actual history | Changed birth five | Changed birth seven |
|---|---|---|
| $1/3550720540293246000819938210611200000000$ | $1/4099245644448892279567294182457344000000$ | $1/3550720540293246000819938210611200000000$ |

I tested every legal pair, including the original, at the fifth birth (276) and at the seventh (436). At birth five 28 pairs gave a legal suffix and the final new loss. Every one of the 28 separated earlier survivors. At birth seven 32 pairs gave the final new loss, of which 22 separated **no** earlier survivors at that birth. One such pair is $(16,28)$, with full tape probability $1/5103400258235777570492117648670720000000$. Using the other endpoint with 21 at the seventh birth, $(21,28)$, does this as well. On literal withholding there is a different obstruction. Without birth five the attempted $(33,34)$ at birth eight has no such names. Without birth seven the analogous first failure is birth eleven, $(45,46)$. [All named outcomes and prices](suppliers.json) · [Independent enumeration](suppliers.py)

The general reasoning in the [supplier proof](../supplier/proof.md) also passes. The two scheduled singles leave only a mandatory mixed four at the next double. Its two remaining names become an opposite pair on the subsequent cross. Replacing either single by a same-part payment to the spectator leaves a third original survivor, permitting the designated flip. Three doubles spending any issue with the condition $M(W)F(p(W),e)$ replace its effective parity by $1+p(W_1)+p(W_2)+p(W_3)$ on mixed children whose parities cannot all be odd. Both original parities remain available. A witness changing only two outside names can use identical new child words. This covers the retirement moves, including the comparison where the earlier return still separates names. It does not require the new replacement sixes to supply either tested payer.

I checked the exclusion of a far loss following a separation-free substitute on the unadvanced order. With three untouched old supplier slots, hold two opposite and adjust the third, then keep two unwatched new slots opposite. The two watched flips preserve the earlier combined parity and all required mixing. With just one single on a supplier slot, an outside payer forces the former tail pair opposite. A payer in that pair instead leaves the single surviving tail letter, the supplier's mixed five, and the new mixed six at one separate fixed parity. The next scheduled cross then cannot occur. The only remaining double, on slots 1 and 6, has an even-issue witness covering both values of slot 5. The watch-survival proviso matters when a purported substitute has already paid a watched name. The two successive parent comparisons using the same spare are separate interventions. A second older name permits one fixed two-payer substitute to restore both later watches.

## Four surrounding histories

I extracted the 228 physical rows on each raw input, verified its 228 pair offers, and priced every draw. All four pay $(1875,1863)$ at a cut with 920 available names afterwards. For each comparison I paired whole parts by parity and multisets of local tables. Within each table I matched its actual mixed groups, their sizes, the permitted joint parity words and membership in the last issue $W$. The resulting bijections carry the entire missing relation and $W$. Complementation gives equality of the allowed relation too. The exact data also exhibit older complete sixes interchangeable with $W$. Equivariance of both the birth law and the declared drawing gives agreement at every finite horizon when the observations and payments are transported by that one matching.

The three registered uses of $W$ cost $1/12850340406583680$ from the cut in every case. The following are full global probabilities after the indicated preparations. The column for the named watch follows its four registered receiver payments. The next two columns follow the three uses of $W$. In the last column the first free payment may be anything, must separate no old survivors, and its new six must then actually pay with a survivor and cause an old loss.

| Six choices | Named watch lost by $W$ with nominee | $X$ pays with older, old loss | Any nonseparating payment followed by fresh use and old loss |
|---|---:|---:|---:|
| 110000 | $1/13494$ | $252/119995$ | $1592542973/1228172704005$ |
| 000101 | $1/40482$ | $252/119995$ | $530522514/409390901335$ |
| 010001 | $1/20241$ | $243/119995$ | $1257237851/982538163204$ |
| 010100 | $0$ | $243/119995$ | $1256452045/982538163204$ |

The two-step question in the last column refers only to the relationship between the two new payments. It requires no identifier from the preparation. Independently summing the complete one- and two-payment classes in **every** part reproduces [the primary unmarked census](../unmarked/results.json). Within the part of size $m=516$, let $t$ count its names in mixed triples and $g$ its mixed fours. All other local factors there are free singles or ordinary mixed groups. The first loss count is

\[
 t(m-t)+\binom t2-t.
\]

A cross to a triple releases its opposite pair. A double within a triple makes a separate even six and leaves its single old survivor in the other part, so no pair of old survivors separates. For the two-step event count a designated first pair and a later old partner for one specified member of its issue. A cross between distinct nontriple groups leaves the original $t$ susceptible names and creates three more for each four it shortened. A double in a three releases its six alone. A double in a four leaves a conditional two-name remainder. Any next use of its six with an outside name forces that remainder opposite. Use with a remainder name separates that whole local group with its one old tail letter. For doubles in a five or six, forcing the old remainder to mix leaves at least three names. An outside triple is still needed for a separation. When paying into the remainder itself at least two old tail letters remain, and choosing them opposite or fitting the parity with the many outside names permits a flip with the rest of the part. The count is consequently

\[
 t\left[\binom{m-t}{2}-6g\right]+12g(m-t-4)+6g(m-2).
\]

It equals $7850928,7843212,7684845,7677075$ in table order. Multiplying by $24/[932\cdot936\cdot515\cdot519]$ gives exactly the contributions reported for that large part. The physical incidence census independently checks each type in this count. After also paying $W_4$ with 267 and $W_5,W_6$ together, I found all four two-step probabilities distinct again, both unconditionally and divided by the two-step service probability. All six members of $W$ have then been spent. This is information in the surrounding relation after the registered intervention. Before the intervention these four states have the same law when matched, and the paid binary answer is the same in all four preparations. [Checks and individual odds, including full retirement](four_states.json) · [Independent implementation](four_states.py)

## A new collective choice

Let $q$ be a supported source parity at an originally fixed outside setting. Write $d$ for the parity of the next six obtained by paying the last two original names. The translated 16-payment private histories from the [physical two-contribution fixture](../../THREE-INPUTS-20261214-001/referee-R2/parity.md) give an effective $c=1$ always, and $c=0$ exactly when some private choice was A. When A occurs a single surviving $C_5$ can flip $c$ while holding the same private words fixed. In the five-payment preparation on the other side, high requires $b=1$. The disjoint low and the same-payer older alternative $B_6,P_4$ permit either $b$. For the latter, the two backward orientations flip $B_6$ and $P_4$ together and preserve $b$. The remaining two $P$ letters can be opposite, and $S$ even. The original source requires

\[
 q=1+d+b+c,\qquad (d,b,c)\ne(1,1,1).
\]

These are sums of bits modulo two. With neither high nor BB, both outgoing parities are possible for each $q$. With exactly one of those restrictions, even is possible and odd requires $q=1$. With both, the high can be paid only from $q=1$, and the outgoing six is even only. A refused high on BB at an even-only source cannot serve as a common later payment. For any viable complete current exterior the intact output condition is still mixing at its fixed parity. Thus at subsequent applications one may choose intermediate exterior words consistently with the same original exterior. A change in effective parity can require different intermediate witness words.

The physical watch is $Q_5,C_5$. It is offered before the high exactly when at least one private choice was A. At a paid high it survives exactly when it was offered and an odd input was possible. In fact keeping the other private words fixed toggles $c$ and the remaining pair parity together. At $b=1,q=0$ one of those two states is forbidden. At $q=1$, both states with equal toggling parities work. Within the old 76-name starts, AA, AB and BA permit both introductory histories. At BB, $(333,315)$ fails, while the changed $(333,334)$ is allowed and the following $(339,321)$ fails. I checked the intact and projected outgoing parities on actual physical offers after three further payments. The named comparisons consume all six originating names.

A two-round control starts with both parities. BB and high can then be paid and issue even only. Change that high to low, or change only BB to AB while retaining the high, and odd becomes possible. At a new A/high comparison the same watch is offered beforehand on all three histories. Only the first route loses it. In particular a fresh private setting can matter after a physical use. Earlier high output names may all be retired in the intervening three doubles. Under literal withholding those retirement inputs are absent. A changed payment issues the matched six and permits the retirement. The computation distinguishes both kinds of comparison. [All physical single and double rounds](collective_return.json) · [Independent code and transfer truth table](collective_return.py) · [Four collective returns with the same-payer control](retired_rivals.json)

The small construction works both from a separate even six and from the attached mixed six immediately after the seed double. On the three successful larger settings, the independent four-payment return on 327–332 converts the original/changed contrast into the corresponding two small-state types on six entirely new names. Each setting has its own path probability. None of these conditioned examples supplies an unchosen vote, and the seed introduction of a particular 76-name tape is distinct from recurrent finite trials at new independent sixes. The [free-draw review](free.md) covers the maximum over those histories.

## Reproduction

All runs used a 512 MiB address-space cap and a timeout of at most 110 seconds. The physical supplier census took 0.06 s in the pilot and 0.43 s for all choices (23,520 KiB). The collective transfer took 0.14 s then 2.45 s (51,820 KiB). The four-state census, including full retirement, took 1.63 s on one word and 7.51 s on all four (177,936 KiB). The four-block rival control took 0.11 s then 0.36 s (23,372 KiB). From this directory run `python3 -B suppliers.py`, `python3 -B collective_return.py`, `../../../.venv/bin/python -B four_states.py`, and `python3 -B retired_rivals.py`. Each accepts `--pilot`.
