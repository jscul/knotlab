# Growing a readable record of earlier results

**Result.** One fixed preference on the present unlabelled pattern, admitting every tie, realizes the [same delayed reports](../delay/memory.md) indefinitely. It supplies a rule for which parts to examine and when, but no saved positions, past choices, or sequence of instructions arriving from outside. It can read all the free inputs. The old input to a delayed calculation is selected by the preference. The [different construction using a paid result twice](../delay/proof.md) makes a delivery physically necessary and supplies its address. These are different conclusions.

## One growing part per input

Use the [33 births](../selection/parity.md) for a physical round. A round takes a binary input $b$, computes the parity of that input with the previous physical answer, and pays the unique possible result of each matched comparison. Begin at the same zero after eight opening births. Let $k$ count completed physical rounds. The number through logical report $n$ is
\[
 f(n)=n+\max(0,\lfloor(n-2)/2\rfloor).
\]
Each input $x_i$ gets a free round. At $i=2j+2$ with $j\ge1$ follow it with one additional round whose input will be $r_j$. Only the last answer at an occasion is its report $r_i$. This pattern of returns is supplied.

A part is a connected component when names are joined by legal pairs. The separate parts used as markers below are independent factors of the missing words. A completed marker has a mixed triple, a mixed five, a mixed six, and $t$ mixed fours, constrained only by total parity $t\bmod2$. Its size is $14+4t$. A pair in two different groups can be paid. The two required orientations force mixing on each remainder, give an ordinary fresh mixed six and switch the parity. Crossing the five and the six trades them for a four, five and six. This increases $t$ by one. Every pair in the marker is legal, since two letters can change together with the required mixing and total parity. No marker letter can change with an outsider because the factor's total is fixed.

The groups within a marker are recognizable. An exchange of two names within one group preserves its missing words. To disprove an exchange across two groups, put a sole one at the departing name in the first group and a zero at the other name. A remaining mixed group can fit the total. In the initial ten of sizes four and six, choose the six mixed even and the four mixed odd with the prescribed letters, interchanging the two parities if needed. Thus the five and six in a marker, or four and six in a ten, can be used without remembering their names. A legal-pair list alone would not tell these groups apart.

After round $k$, the marker of physical input $b_i$ has size
\[
                     14+8(k-i)+4b_i,\qquad 1\le i\le k .
\]
Older means strictly larger. For the next round first pay twice in each old marker, by the five and six just specified, in **decreasing** order of current size. At birth number $s+1$ in this initial segment, $0\le s<2k$, address rank $1+\lfloor s/2\rfloor$. The next older marker has already gained eight, and no younger marker has grown yet. Rank never changes. Conversely the younger of sizes 22 and 18 would tie the older after one birth if done first. The rule uses no persistent addresses even halfway through an update.

## The preference at a single stage

If $N$ is the present number of names, use the original eight opening matches up to 40. Thereafter compute the unique $k$ with $N_k\le N<N_{k+1}$, where
\[
 N_k=40+4\big(35k+k(k-1)\big).
\]
Then $(N-N_k)/4$ indexes the current step among $2k$ marker births, 33 comparison births and two births making the new marker. Take the union of all accepted choices. The rule can be silent off its reachable states. Part sizes and exchanges come from the exact fractions on current pairs. The full relation for the finite tests is available either directly or by [reconstruction](../../OLD-MEETS-NEW-20261212-001/general/proof.md).

1. Exclude the unique largest part from marker selection. Identify the $k$ old markers by the largest remaining sizes. Age them as above. Each is now at least 22. During the following 33 births exclude exactly these markers from the [present table test](../selection/parity.md). Require its continuing local part to lie in the largest part. The remaining exterior includes every other ordinary part, even detached pairs and sixes. In the test for the running bit replace the previous ten count by the number of old markers with $t$ odd **plus** the number of current tens. Before the free comparison no ten remains, afterward there is one just when $b=1$.
2. At a new raw decision admit both competing inputs of each matching. At the additional decision after raw input $2j+2$, admit only the input equal to the parity of the odd markers among ranks 1 through $f(j)$ **inclusive**. These ranks exist and are strictly older than the current round. This is one count in the present pattern. It is the parity of all physical inputs through report $j$, thus $r_j$. At either type of decision both inputs were physically possible. Every delivery and the final result still require actual physical permission.
3. Immediately after payment, if there is a ten use that ten. It is exactly a mixed four and six with odd total. Cross the four and six to make a fourteen and cross its five and six to make an eighteen. If there is no ten, double in any independent even six, then cross the four and six of the resulting ten. This makes a fourteen. The double has that stated effect by the [extra-double calculation](../parity/proof.md). There is always an independent even six in the zero case, in particular the disabled last alternative. Require this factor test. After the first of the two births the current ten or fourteen is unique below 22 among these sizes. The first marker also works with no old markers.

In a match changing roles between two births, the parity of actual paid inputs before the current choice and the new ten count still give the correct running bit. When $b$ is taken it adds exactly $b$ tens irrespective of matching. A birth cannot count for both input values since its successor has only one ten count. Afterward all permitted matches agree on the result, even if earlier individual roles cannot be reconstructed. The last payment leaves the next ready comparison and the exterior flip of its receipt intact. Creating the newest marker uses an independent separate factor, and neither the comparison nor that flip changes. Thus the same induction applies at the next round. Every raw word still occurs. For each match exactly one of its opposed final pairs is legal. There need not be just one physical pair in the union over matches.

## Why the largest part stays identifiable

At the opening it has 38 names, the other two forming an opposite pair. For each transition of the [four local records](../selection/check.json), subtract the sum of the separate local sizes from $23+4s$ at each end and take the difference. This is the actual change of the continuing part. The two exterior sections are both supported. Every outside-only joint flip survives, and an outside name admitting a single exterior flip remains attached to the continuing part through the parity bit. Local independent factors have no such attachment. These statements follow from the [two-section argument](../selection/parity.md), so older outside names cannot silently break away. A new separate part at any cut of a matching can only be a pair, an even six or the identified ten. The local table with its two sections checks this even at the first cut of a replacement match. Indeed any outside name with a one-letter exterior change must meet the continuing part, and outside-only pairs lift in both directions. Hence detached outside factors are unchanged. The first time a six is chosen for marking, the explicit independence test in step 3 also excludes any accidental substitute.

Take the minimum change at each step separately over the four records, allowing the match to switch. The cumulative lower bounds from step zero to 33 are

~~~text
0 4 8 12 14 18 22 20 18 22 26 30 34 38 30 32 34
38 42 46 48 46 44 48 50 48 46 48 50 54 58 56 54 56
~~~

So the largest part has at least $38+56k$ names throughout the next round, exceeding even $18+8k$. Outside the comparison the independent marker operations leave it unchanged. This proves the selection invariant starting with no markers. [Arithmetic and transition checks](check.md) · [Independent review](../review/ages.md)

## What carries the old information?

At completed round $k$ there are $4k^2+10k+4\sum_i b_i$ marker names. Their sizes in order recover every $b_i$, including each raw choice. Every delayed input is therefore available from the current unlabelled state. At a logical cut $n$ this separates all $2^n$ raw words, even though only $n-\max(0,\lfloor(n-2)/2\rfloor)$ bits are needed to predict all later reports at known $n$. The preference performs an explicit read and chooses what to feed in again. It is stronger than checking only the permitted pairs. Its time for recognizing a comparison can be large.

For **110** versus **011**, the unmodified ready relations [agree up to renaming](../memory/proof.md) at cut three. The growing records there have sizes **34, 26, 14** versus **30, 26, 18**. After an additional raw zero, the oldest markers still give opposite values for the delayed input. Withhold the size test there. *Both* inputs remain legal in each case. The earlier factors cannot physically meet the new ones. The later comparison really excludes a rival once that input has been paid. The older result reaches the comparison through the choice made by this preference. Physical delivery without an old name supplied is the remaining issue.
