# A rule that reads the present pattern and repeats the choice

**Standard statement.** Start with a single eight-name relation that admits both constants and every odd word. Conjoin one copy per step, using two available inputs and six fresh names, and forget the two inputs. A step must leave a nonempty, nonfull relation whose proper projections are full. There is a single permutation-equivariant preference on these legal steps, determined by the current relation alone, that reaches and then repeats a genuine choice in every order of its ties. Two steps prepare each choice and one resolves it. Along each such run, withholding any one of the earlier resolutions restores joint permission to both final offers under the original growth law.

**Nearest known result.** [The previous renewal proof](../../CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md) prescribed thirteen preparatory births, the target group and the choice of two particular offers. Here we need no input names, time index, chronological record, exterior assignment or supplied grouping. The preference itself is a choice about which legal births to take. A [separate theorem](random.md) removes that preference for every finite length under a specified weighting.

## The one rule

Write $H$ for the missing words on all available names. Two names can meet if two words in $H$ differ exactly there. Form the components linked by such meetings. Within a component put two names together if transposing just them preserves $H$. This is an equivalence because a transposition of two names can be expressed using two transpositions through a third. Compute both tests from the current table. The [physical criterion](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) proves that these are actual offers.

1. Among components with offers, prefer sizes not divisible by four, the increase in available names at a birth. Among those take the largest. If every eligible size is divisible by four take the largest overall.
2. Within a selected component with one class, take any offer. With a unique smallest class of more than two names, take any offer within that class. Otherwise take offers joining the two smallest classes, allowing all ties.
3. Return the union of the indicated offers. If empty, return all legal offers. This fallback is never used on the histories proved below.

Every nonempty finite set of offers is read again after a single birth. In particular, the bar on a birth that frees the whole binding never changes. This preference may leave other components unused forever. It is a global reading of the current state and makes no claim to be local or fair among **all** legal offers. The preferred pairs are a set. Their names are not numerically ordered.

## Reading the opening

Let $M_n$ mean all mixed words on a particular group of $n$ names. A product of such conditions below also has a stated total parity. For groups of size at least three, all unspent names in the product can meet one another. For a cross between groups, keep both remainders mixed and fit total parity with the two marked letters. Within a group use opposite letters and fit total parity on the others. This is the [mixed-group calculation](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another).

The transposition classes here are precisely the indicated groups. Within-group swaps preserve the word list. To separate groups use a word with the sole one of one group at a marked name and a zero at the other marked name. Make the second group mixed and fit total parity with its remaining letters. A swap spoils the first group's mixing. At the final separation the same argument applies to the group of four sixes. Distinct components that support internal offers cannot have an interchanging transposition of single names, since that would create a cross offer.

| Already written beyond the seed | Groups in the selected component | Selected pairs | Reason |
| ---: | --- | ---: | --- |
| 0 | 8 | 28 | All seed names interchangeable |
| 1 | 6,6 | 36 | The two smallest tie |
| 2 | 5,5,6 | 25 | Shorten both fives |
| 3 | 4,4,6,6 | 16 | Shorten both fours |
| 4 | 3,3,6,6,6 | 9 | Shorten both triples |
| 5 | Two separate mixed pairs are tied | 2 | Each has size two against 24 |
| 6 | One independent mixed even six | 15 | Size six takes priority over two |

Indeed, the opening birth gives $M_6 M_6$ of odd total parity. Crossing different groups shortens each by one and introduces a fresh $M_6$, reversing the total parity. Both values of a removed letter are required, so each shortened group must still be mixed. A mixed pair has fixed odd parity and separates completely. After four such crosses there are two independent mixed pairs and a single component of 24, four mixed sixes of odd total parity. Spending either mixed pair produces all mixed even words on a new six, denoted here by $E_6$. Its allowed reading taken alone is free, just as for every proper subset. This statement concerns a factor of the **missing** list.

## Reading a whole round

The unselected components have sizes two and 24, and after $i$ completed rounds there are $i$ further components of size twelve. At every step exactly one active component has size six, ten or fourteen. It wins under the same rule above.

- From $E_6$ take any of the fifteen pairs. There remain four original letters and a fresh six $A$, both mixed, of odd total parity. To see the mixing of the original four, a constant four would require both equal completions of the used pair, one of which was constant on the original six. The two classes have sizes four and six. The six pairs within the four are all preferred.
- A second birth from those four makes $B$, leaving two names $R$. Put $a=p(A), b=p(B), r=p(R)$, where $p$ is parity. The exact condition on the 14 letters is

$$
       M(A)M(B),\qquad r+a+b=0\pmod2,\qquad ab=0.
$$

  The [two-step calculation](../criterion/proof.md) gives this also from any supported entrance. All 91 pairs are legal. For a change across $A,B$ use $a,b=1,0$ and then $0,1$, keeping $R$ opposite. For $R,A$ keep $b=0$ and interchange $a=0,1$ with $r=0,1$. For $R,B$ reverse the roles. Internal meetings follow by swapping opposite letters. All letters outside the tested inputs can be fixed in each witness. The transposition classes have sizes two, six and six. A swap involving $A$ and a name outside it can spoil a singleton one in $A$ by using a mixed even $B$ and opposite $R$ with the other marked name zero. The argument for $B$ is the same.
- Therefore the rule offers the 24 pairs from $R$ to either six. Take a name of $R$ and one of $A$. Both values of the marked $A$ letter are required, so $b=0$. Conversely $b=0$ suffices for those two completions whenever the remaining five in $A$ and the fresh six are mixed and the new total is odd. The entire missing list on this part is the product of $E_6$ on $B$ and an odd-total relation on the other twelve names. The latter consists of the one remaining name of $R$, the mixed five and the new mixed six. They form one complete component by keeping the two group remainders mixed, using the spare letter for parity when needed. The same conclusion holds after exchanging $A,B$.

This restores the claimed list of components for $i+1$. No tie requires distinguishing equivalent names, and the rule never comes to an end on any of its admitted histories from the seed.

## What the choice changes

At the fourteen-name stage, call the chosen pair $X$. Its six disjoint preferred rivals each use the other name of $R$ and a name of the opposite six. Each rival can be used alone. Any one of them is refused after $X$ even though both of its names are still available. In the same way, taking that rival first prevents $X$. If the same two preparatory births begin with an odd mixed six instead, the condition $ab=0$ disappears and both offers work. This establishes what a change of entrance does.

The six untouched by $X$ now has only mixed even words in the missing list. With $X$ pending it can still be odd. Hold the following preparatory births fixed in the two histories, spending just four of these six letters. The two next competing proposals can both be taken in either order when $X$ is withheld. Taking $X$ removes this possibility. These are genuine legal continuations under the underlying eight-place law. The preference itself would have chosen a cross while $X$ was pending. The matched delay is a control on legality, not a claim about the preference admitting both orders.

The [finite induction](../criterion/proof.md) works on every route the preference permits. Any selected earlier decision may be omitted with all the others kept. The last two trials can then be taken together, and the omitted decision fails if tried last. This establishes repeated dependence even though the same kind of six recurs. We have not shown a succession of new kinds of readings.

The [independent review](../review/main.md) shows that two preparations are minimal starting within an isolated $E_6$, and checks other final pairs. The previous thirteen-birth route leaves a different 14-name part behind. Its ambiguity does not occur under this shorter rule from the seed. On arbitrary starts identical independent sixes can still be exchanged. Neither a remembered route nor the actual past is an input to this construction.

[Checks on all ties by symmetry and on physical histories](check.md) · [Frozen instrument](../instrument.md)
