# First losses through three services of the whole family

For the two prepared fourteen losses, the exact physical prices are
\[
q_J=\frac{51872}{562419},\qquad q_P=\frac{77816}{1165593}.
\]
Here \(J=(45,51)\) leaves an opposite pair beside a sixteen, and \(P=(43,45)\) leaves an independent even six beside a twelve. Both come from the same complete preparation with \(T=(43,44)\), \(A=45,\ldots,50\) and \(B=51,\ldots,56\). The denominator of an unordered paid pair is \(M(s-1)/2\) at a service of the whole family, where \(M\) is its total number of names and \(s\) the size of the part paying. All its actual parts take part in the drawing. [Frozen test](limits.md)

## Exact menus and first-loss prices

The literal and native replay preserves each of the 91 pairs in the prepared fourteen. The 36 crosses between \(A\) and \(B\) lose 20 meetings of two old survivors and leave sizes 2 and 16. The 24 crosses between \(T\) and \(A\) or \(B\) lose 36 and leave sizes 6 and 12. The 30 doubles in \(A,B\) and the one payment of \(T\) lose no old meeting and leave a whole eighteen. At the displayed prepared cut each pair costs \(1/260\) globally. [All named pairs and menus](results.json)

| Opening | First-service tapes | Two-service tapes | Three-service tapes | First-loss tapes by three | Exact first-loss weight |
| --- | ---: | ---: | ---: | ---: | ---: |
| \(J\) | 121 | 23,055 | 6,367,275 | 778,080 | \(51872/562419\) |
| \(P\) | 81 | 10,575 | 2,056,275 | 194,040 | \(77816/1165593\) |

All counted losses occur at service three. There are no two losses on any three-service tape. This equality of expected count and loss probability is specific to these starts. For this computation, first-loss status is kept separately on each continuing family. A no-loss division leaves every daughter eligible. A first loss removes that acting part's descendants from further scoring under the old family entry, while all their actual draws still compete. At service three there are also 25,440 \(J\) tapes and 7,560 \(P\) tapes with a division and no old loss. The program and its exact weights include these outcomes. The total probability is one at every tested depth for both openings. [Complete probability counts](results.json)

The even six, twelve and sixteen, observed entirely in their own families, first lose with respective probabilities \(128/455\), \(491/4180\) and \(1621/13110\) at service three and zero at the first two. The two-name component also has zero at service three. Each nonzero first loss in the whole-family enumeration puts all three services in the same initial daughter. A component of starting size \(b\) gets all three with probability \(\prod_{i=0}^2(b+4i)/(18+4i)\). Conditional on those three component services, the internal ranked law stays unchanged. Consequently
\[
q_J=\frac{320}{429}\frac{1621}{13110},\qquad
q_P=\frac{35}{429}\frac{128}{455}+\frac{160}{429}\frac{491}{4180}.
\]
This component accounting independently checks the denominator and preserves the competition of both initial daughters. The six's price agrees with the prior exact proof, which also identifies its losing pair classes. [Component check](confirm.json) · [Prior six-name calculation](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws)

## Matched legal changes

On the same named tapes we also tested all alternative source payments, keeping the later actual payers and issue slots. The strong check fixes the source watch \((43,47)\) at \(J\) or \((44,51)\) at \(P\). Representatives are taken by unused physical issue names, with the source watch and source payers fixed. For each actual losing tape the rival permutations also fix all three actual payers and their counterparts. They therefore preserve physical presence and the entire actual set of lost meetings. Target witnesses are reduced only when the two surviving alternate names have the same issue roles, after excluding a missing endpoint. The unquotiented check tests all 90 rivals and every lost-watch pair on selected positive and negative tapes using both native factors and literal words.

| Opening | Physical first-loss tapes | Have a genuine direct link | Have a strong direct link | Exact strong-link weight |
| --- | ---: | ---: | ---: | ---: |
| \(J\) | 778,080 | 778,080 | 778,080 | \(51872/562419\) |
| \(P\) | 194,040 | 187,200 | 187,200 | \(25280/388531\) |

For example the \(J\) tape \((46,48),(49,50),(47,63)\) loses \((54,69)\), which stays offered after the rival \((52,53)\) and the same three services. For \(P\) the tape \((46,47),(44,48),(49,57)\) loses 72 old meetings. No rival through that tape restores any one of them. The entire loss of link weight at \(P\) is \(8/4719\), coming from 6,840 physical-loss tapes confined to the older twelve. On this prepared cut every actual part outside the source's whole family was already independent before the source payment, including on any legal rival. Its actual interleaving can therefore be kept without altering this family-rank link test. [Exact 481-orbit comparison](links.json) · [Unquotiented check](confirm.json)

## What the prices give in the prepared many-fourteen family

Let \(N=14m+22\) for the family of the prepared \(e\) with \(m\) separate fourteens and the independent six and sixteen. For one fourteen, the chance of at least one service by rank three is
\[
a_m=1-\prod_{j=0}^2\left(1-\frac{14}{N+4j}\right).
\]
Its ranked choices are independent of the number of services allocated to it since each service adds four to that whole family. Conditional on its first service, the \(J\) and \(P\) fractions are \(36/91\) and \(24/91\). The exact second-generation contribution from these first services is
\[
m a_m\,\frac{36q_J+24q_P}{91}.
\]
No independence of the service counts between the fourteen families is required. A first service losing a meeting already scores once and removes its descendant families from further first-loss scoring for \(e\).

The first service of a fourteen fails to lose a meeting in the other \(31/91\) of its menu. The expected number of services beyond a fourteen's first one is \(42/N-a_m\). At most three further first losses can follow any one delayed initial loss. The six and sixteen in the other 22 contribute only if all three services select the same one of those families. They also have at most three first losses after their one initial loss. Thus a uniform upper price for the full second generation at this prepared source is
\[
m a_m\frac{36q_J+24q_P}{91}
+\frac{93}{91}m\left(\frac{42}{N}-a_m\right)
+\frac{3\left(840\cdot128/455+7680\cdot1621/13110\right)}{N(N+4)(N+8)}.
\]
Write the bound as \(F(m)=U(m)/(116170769 D(m))\), where \(D(m)=(14m+22)(14m+26)(14m+30)\). The coefficients of \(U\), in ascending order, are
\[
(413304063744,\ 2132637283728,\ 1396987185384,\ 51730979328).
\]
Writing \(m=2+x\), the coefficients of \(U(m)D(m+1)-U(m+1)D(m)\) are
\[
(92352410822427840,\ 279811466088678720,\ 172485985320157824,\
 39214293208949376,\ 3042469624727232).
\]
They are positive, so this bound decreases from \(m=2\). Direct substitution gives \(F(1)<F(2)=89003126728/151602853545<3/5\). The actual expected count can be smaller. The first-service formula limits to \(3(36q_J+24q_P)/91=131966784/813195383\). The remaining terms vanish, since \(m(42/N-a_m)\le756m/[N(N+4)]\) by counting pairs of ranks that select the same fourteen. Their rank allocation is exchangeable because each family gains four names whenever it pays.

Every initial daughter has at most 16 names. Even in the largest possible continuations in the two windows, the first and second loss can act on parts of size at most 24 and 36, respectively. In particular the latter cannot already match the original \(e\) type of size \(14m+18\) for \(m\ge2\). A reusable price would need coverage of the new types that actually occur. [Prepared entrance and previous first-window estimate](../../PAY-THE-FAMILY-20261215-001/costs/forks.md#an-actual-opening-exceeding-one-in-two-whole-family-services)

## Reproduce

The two-turn pilot took 0.16 seconds and 32,324 KiB. The complete physical menus took 4.34 seconds and 175,620 KiB. The link pilot took 4.68 seconds and 162,036 KiB. The full linked count took 18.54 seconds and 203,128 KiB. The unquotiented pilot took 1.05 seconds and 108,540 KiB, and the five complete controls took 3.45 seconds and 183,652 KiB. All runs used a 2 GiB memory cap and at most 120 seconds per command.

    ulimit -v 2097152
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 30s python3 -B research/NEXT-THREE-20261215-001/replay/firsts.py --pilot 2 --output research/NEXT-THREE-20261215-001/replay/pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 60s python3 -B research/NEXT-THREE-20261215-001/replay/firsts.py --output research/NEXT-THREE-20261215-001/replay/results.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 50s python3 -B research/NEXT-THREE-20261215-001/replay/firsts.py --link-pilot 5 --output research/NEXT-THREE-20261215-001/replay/link-pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 120s python3 -B research/NEXT-THREE-20261215-001/replay/firsts.py --links --output research/NEXT-THREE-20261215-001/replay/links.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 35s python3 -B research/NEXT-THREE-20261215-001/replay/confirm.py --pilot --output research/NEXT-THREE-20261215-001/replay/check-pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 90s python3 -B research/NEXT-THREE-20261215-001/replay/confirm.py --output research/NEXT-THREE-20261215-001/replay/confirm.json
