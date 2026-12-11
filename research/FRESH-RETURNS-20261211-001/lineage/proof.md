# What a fresh-name write can force

## Standard statement

In the shared-pair construction the written producers have an exact least-closure reading when a physical knot is erased and every later write remains. More generally, for any sequence of not-all-equal knots that each introduce one name, a forced value of a particular name is equivalent to a single conjunction of conditions on the initial names and retention of the births on which it depends. This gives an exact limit on using the construction to preserve competing producers. [Frozen instrument](../instrument.md)

## Nearest known result

The preceding study proved unbounded essential ancestry in a medium supplied in advance. Its direct growth attempt could not preserve all old assignments while paying for the first advance one knot at a time. Here two shared distinctions permit each individual write to extend every old assignment. The distinction between choosing one producer and preserving all producers survives that change. [Previous decision](../../ESSENTIAL-RETURNS-20261211-001/decision.md)

## Extension and forced values for any such sequence

Let \(I\) be a set of initial names with a nonempty allowed relation \(R_0\subseteq\{0,1\}^I\). For each step \(t\) of a finite or countably endless sequence, let \(x_t,y_t\) be distinct earlier names and \(z_t\) a distinct fresh name. The only added constraint at that step is \(\operatorname{NAE}(x_t,y_t,z_t)\). Let \(T\) be a finite length or \(\omega\). Allow any subset \(E\) of its steps to have their knots erased, with all names and all other knots retained. This fixes the written pattern. For any nonempty \(C\subseteq R_0\), read only states whose initial assignment belongs to \(C\).

From any allowed assignment to a prefix, extend one step by giving \(z_t\) the opposite value if the two old values agree. In the other cases choose either value. Iterating this prescription with a fixed default gives an extension to every later finite prefix and to the endless sequence. Thus projection to any earlier prefix is exactly the allowed relation of that prefix with the same restriction on initial assignments and the same erasures in the prefix.

For an initial name \(u\) and bit \(w\), let \(L(u,w)=\{(u,w)\}\) and \(A(u)=\varnothing\). For a born name define

\[
\begin{aligned}
L(z_t,w)&=L(x_t,1-w)\cup L(y_t,1-w),\\
A(z_t)&=\{t\}\cup A(x_t)\cup A(y_t).
\end{aligned}
\]

These finite sets record required initial values and the birth steps they use. For every choice of \(T,E,C\) above, every name \(u\) present by \(T\), and each \(w\in\{0,1\}\), the following equivalence holds.

\[
\bigl[\text{every such allowed state has }u=w\bigr]
\iff
E\cap A(u)=\varnothing\quad\text{and}\quad
\forall(v,b)\in L(u,w)\;\forall\alpha\in C\;\alpha(v)=b.
\]

For a birth with its knot present, the new name is forced to \(w\) exactly when both old names are forced to \(1-w\). If either old name can be \(w\), a prefix witness of that value extends with the new name set to \(1-w\). If the knot is erased, either new value extends every old assignment. The extension property keeps each of those witnesses after all later writes. Induction now gives the equivalence, including conflicting requirements on an initial name, which cannot hold for nonempty \(C\).

In particular, if a name had a forced value before erasure, erasing any knot in \(A(u)\) leaves both values possible. The original value remains possible because erasure admits every original state. Erasing a step outside \(A(u)\) preserves the forced value. Introducing any additional names by the same rule leaves every existing reading unchanged, including the permitted word opened by an earlier erased introduction. Both statements concern all allowed states of the actual written sequence.

The equivalence rules out two independent ways to force the same value by this rule. For example, let two initial bits \(p,q\) be free, with the other initial bits fixed. If a value were forced for both inputs \((p,q)=(1,0)\) and \((0,1)\), its conjunction could require neither bit at a particular value. It would then also be forced at \((0,0)\). This precludes forcing a single new name precisely when at least one of those two independent inputs is present. Choosing a fresh name for each producer and testing whether either one is made would change the reading.

## Exact readings in the shared-pair construction

Take the five seed knots and the advances and meetings of the instrument. The emitted names of finished targets are signal names. Each advance has two private names \(e,d\) and each meeting has one private name \(d\). None serves as the input of another producer. Fix the anchors \(a,b\) and write \(s\) for the value of \(a\), with \(t_c=[c\ne s]\) for a signal name \(c\). Quantify away the private names, keeping all signal names. This gives the following complete joint relation, one factor for each intact seed or finished producer.

| Anchors | Seed at \(c\) | Advance from \(c\) to \(r\) | Meeting from \(c,f\) to \(r\) |
| --- | --- | --- | --- |
| \(a=b\) | \(t_c=1\) | \(t_c\Rightarrow t_r\) | \((t_c\land t_f)\Rightarrow t_r\) |
| \(a\ne b\) | free | free | \((t_c\land t_f)\Rightarrow t_r\) |

For an advance, if \(a=b=s\), the helper knot fixes \(e=1-s\). With \(c=1-s\) the middle knot forces \(d=s\), and the last knot forces \(r=1-s\). With \(c=s\), choose \(d=1-s\), allowing either \(r\). If the anchors differ, choose \(e=s,d=1-s\) for every \(c,r\). For a meeting, the first knot forces \(d=s\) exactly when \(c=f=1-s\). In all other cases \(d=1-s\) is possible, so either \(r\) works. This argument has the same outcome for each value of \(b\).

Erasing the first knot of a meeting leaves \(d=1-s\) available for every input and output word. Erasing the last knot gives a free output and leaves the first knot separately satisfiable. Erasing either one therefore removes the meeting factor in both anchor cases. The same conclusion holds for any of the three knots of an advance. Erasing the helper knot allows the choice \(e=s,d=1-s\), erasing the middle knot allows \(d=1-s\) regardless of \(e\), and erasing the last knot leaves \(r\) free. If a seed knot is erased its constraint is removed. Each partial producer at a finite prefix has only private additions, which extend any earlier state. All of these arguments hold jointly because the private names of each producer appear only in that producer. Countably many local choices can be made by taking the first allowed tuple in a fixed enumeration of bits for each occurrence.

In either equal-anchor case let \(F\) be the least closure of the retained seeds and the producer implications of the remaining written pattern. Every model of the implications has \(t_c=1\) for each \(c\in F\). Conversely set precisely those \(t_c\) to 1. This assignment obeys every implication and has a completion to the actual written knots by the preceding calculation. In particular all \(t_c\) for lost signals can be zero together even with every later write present. The predicate \(\operatorname{NAE}(a,b,r)\) holds automatically when the anchors differ, so it is entailed exactly for \(r\in F\). The individual readings for members of \(F\) have six words and finite source witnesses. Signals outside \(F\) gain both all-equal words by using the two equal-anchor witnesses here and keep the six mixed words. [Word and finite-change proof](../logic/proof.md)

For an isolated meeting the three indicators \(\operatorname{NAE}(a,b,c)\), \(\operatorname{NAE}(a,b,f)\), \(\operatorname{NAE}(a,b,r)\) have the seven words of the two-input implication. The equal-anchor cases give those words, and the unequal-anchor cases give the word 111. At a certified signal the indicator is fixed. The six-word assertion for its three actual names describes a different relation.

Forgetting both anchors from the full signal relation leaves the union of just two conditions. A word on all signal names is allowed if and only if one value of \(a\) makes every retained binary implication in the table true. One direction drops the seed and advance conditions from a witness. For the other take the indicated \(a\) and choose the opposite \(b\). This can leave joint constraints among signals. Two binary occurrences on disjoint signal triples cannot simultaneously take the words 110 and 001, in input-input-output order, since they require opposite choices of \(a\). Thus even after forgetting the anchors the shared control has a precise effect. This reading uses the supplied names and templates.

## Competing producers and the price of selection

Each finished target in the instrument has one written producer. The equal-anchor theorem therefore determines which target readings are lost under erasure of its chosen inputs. Necessity in the original medium requires a comparison with all producers. Let \(G\) contain all original producers, and let \(S\subseteq G\) contain just the producers chosen by a completed assembly. Compare closures with the same seeds, retaining the selected occurrences and their names after erasure. For an occurrence \(g\in S\), the written closure with its private knot erased is the closure under \(S\setminus\{g\}\), a subset of the original closure under \(G\setminus\{g\}\). A target proved absent in the latter is absent for the written reading. Absence solely in the written reading may result from the selection. A new assembly can assign a different producer or a different name to the same labelled target. The erasure comparison fixes the original names and every other write.

As a control, seed two separate signals \(p,q\) and allow both advances \(p\to r\) and \(q\to r\) in the original rule list. Both seeds initially make \(r\). If the writing chooses the first producer, removing just the seed on \(p\) leaves the original conclusion via \(q\). The written reading loses \(r\), witnessed by \(a=b=p=r=0,\ q=e=d=1\). The opposite producer choice has the symmetric failure. Retaining both producer factors on the same named output would require the final knot of the second producer to constrain that old output. With the first two knots of the second advance added, the witness extends with \(e'=1,d'=0\). The last knot \(\operatorname{NAE}(d',a,r)\) excludes that assignment on existing names, so it fails the extension test.

The preceding regular-gap control gives the same distinction with streams. After deleting the first block A(2,3), the original meeting with B and V at (3,4) still makes A(3,4). Writing only its advance from A(2,3) would lose A(3,4). [Regular-gap control](../../ESSENTIAL-RETURNS-20261211-001/lineage/proof.md#pulse-spacing-controls)

The \(S_0\) seed knots, \(U\) complete advance producers and \(M\) complete meeting producers use \(S_0+3U+2M\) knots and \(2+S_0+3U+2M\) distinctions. Among these, \(S_0+U\) knots use the pair \(\{a,b\}\), and the last knot of every producer uses \(a\) as well. A prefix with unfinished producers includes their private names and knots already written. The price includes the shared pair, the supplied roles and counts, a record of which target is claimed, and permission to write repeatedly on the shared pair. The supply argument and the comparison with all producers for the selected returns are separate obligations. The theorem here applies to the specified one-fresh-name rule and its actual retained writes.

## Finite checks

The checker enumerates assignments to the written knots. It recovered the two producer relations, including all five one-knot omissions. On a three-write trace it checked every nonempty restriction of four initial assignments and every subset of erased knots, with 480 projection comparisons and 1,440 forced-value comparisons. It found both opposite-polarity exclusions when masking the anchors of the two-meeting control. In the rival-producer control, adding the second producer's final knot on existing names excluded 20 prior assignments for each producer choice. A direct change removing the final meeting knot made the intact-factor check fail, and the single-input cases rejected the proposed disjunction reading. These are distinct finite calculations within the same study, class V1. The short rehearsal took 0.01 seconds and the full check took 0.04 seconds with Python 3.13.3. [Checker](check.py) · [Results](checks.json)
