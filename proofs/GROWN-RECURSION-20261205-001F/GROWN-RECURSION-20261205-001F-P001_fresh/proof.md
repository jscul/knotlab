# Exactly when one fresh distinction preserves the ternary word test

**Standard statement.** Start with a finite Boolean constraint system whose three-variable projections realize every locally permitted word. Add one new variable in a single not-all-equal constraint with two old variables. There is an exact test on the written old constraints for whether the enlarged system still realizes all its locally permitted three-variable words.

**Nearest known result.** This equivalence and its three-knot obstruction were already used by the registered growth sampler. The all-grown experiment later stated the criterion in prose. This proof gives the complete classification of projections involving the new distinction, treats the overlap cases, and specifies which implication survives for a holder that already occurs. [Local prior work and background](../../../research/GROWN-RECURSION-20261205-001F/prior.md)

## Definitions and theorem

Let `V` be a finite set of at least two distinct names. Let `H` be a set of unordered three-element subsets of `V`, called the written knots. A state assigns zero or one to every name and satisfies `H` if no written knot has three equal values. A word on three **ordered, distinct** names is possible if some satisfying state takes those three values in that order. A word is *mixed* if its three values are not all equal.

The roster `(V,H)` is **faithful** if each written triple has exactly its six mixed words and each unwritten triple has all eight words. A pair is **held** if its two names occur together in a written knot. Whether a pair is held is a separate payment test in the growth rule.

**Theorem.** Suppose `(V,H)` is faithful. Take distinct `p,q` in `V` and a new name `h` outside `V`. Form `V⁺=V∪{h}` and `H⁺=H∪{{p,q,h}}`. The enlarged roster is faithful if and only if **no pair of distinct old names `u,v` has both `{u,v,p}` and `{u,v,q}` in `H`**. In particular, on a held pair this condition exactly decides the additional word test for a paid fresh write.

More precisely, all old projections are unchanged, and the written triple `(p,q,h)` has its six mixed words. For any other pair `u,v` of old names, `(u,v,h)` has all eight words unless both displayed old knots are present. In that exceptional case it has exactly the six words obtained by removing `001` and `110` from the eight. The order of these bits is `(u,v,h)`. Those two absent words are mixed. A pair witnessing the exception is automatically disjoint from `{p,q}`, since every written knot has three distinct names.

## Proof

**Old states and old pairs.** Every enlarged state restricts to an old satisfying state. Conversely every old satisfying state `s` extends by taking `h=1−s(p)`, regardless of `s(q)`. Restriction from the enlarged state set onto the old state set is therefore surjective. In particular, the sets of possible words on every old triple agree exactly.

Every old pair realizes all four binary words. If at least three names are present, choose a third old name. The projection of either the six mixed words or the eight unrestricted words on any two positions is all four words. If there are precisely two old names, no written triple is possible, so every assignment to them is a state. This also covers the smallest universe for the purely semantic assertion. A held paying pair itself entails that a third old name exists.

**What two old pins can force.** Fix distinct old names `u,v` with prescribed values `d,e`. There is at least one old state satisfying these pins. For any outside old name `w` the possible values of `w` in these states follow directly from the old triple `(u,v,w)`:

| Old pins | Old triple | Values of `w` |
|---|---|---|
| `d≠e` | Written or unwritten | Both values |
| `d=e` | Unwritten | Both values |
| `d=e` | Written | Only `1−d` |

For `w=u` or `w=v`, its value is simply its pin. The table claims separate possibilities for one outside name at a time. The proof below needs no simultaneous choice of values for two outside names.

**Which values of `h` can disappear?** For any bit `b`, an old state with the pins extends with `h=b` precisely when at least one of `p,q` has value `1−b`. Thus `(d,e,b)` on `(u,v,h)` is absent exactly when **every** old state with these pins has `p=b` and `q=b`. Equivalently, the pins individually force both names to `b`. If either name can take `1−b`, its witnessing old state already suffices.

There are three ways the tested old pair can meet `{p,q}`.

1. **Both names coincide as a pair.** Here the new triple is exactly the written `(p,q,h)`, up to order. Either mixed old pair word allows both values for `h`. Each constant old pair word allows just the opposite value. All four old pair values are realized, so the new knot realizes exactly six mixed words.
2. **One common name.** Relabel within the two pairs so `u=p` and `q` is outside `{u,v}`. A missing `h=b` would require `d=b`. If `e≠d`, the first row of the table gives an old state with `q=1−b`. If `e=d=b`, the other two rows both permit `q=1−b`, independent of whether `{u,v,q}` was written. Either state extends with `h=b`. This unwritten triple therefore has all eight words.
3. **Disjoint pairs.** On mixed pins, neither `p` nor `q` is forced. On equal pins `d=e`, each can be forced only to `1−d`, and exactly when its own triple with `u,v` is written. The only absent word is consequently `(d,d,1−d)` for each `d` when both triples are written. If either is missing from the roster, the needed opposite-valued witness for at least one name exists. This gives all eight words in the latter case and exactly the claimed six in the former case.

These cases exhaust all projections containing `h`. Together with preservation of old projections they prove both directions of the theorem. ∎

## Permanent obstruction

Let any Boolean roster, with any further constraints, retain the three not-all-equal knots `{u,v,p}`, `{u,v,q}`, `{p,q,h}` on five distinct names. If `u=v=d`, the first two knots force `p=q=1−d`, and the third forces `h=d`. Hence `001` and `110` on `(u,v,h)` are impossible in every extension retaining those three knots. Every faithful roster requires both mixed words on every triple, even a written one. This refusal holds if `h` already had occurrences or gains more of them. It also holds when another constraint has eliminated the equal pin assignments themselves. The corollary uses the three written constraints alone and requires no hypothesis about the faithfulness of some earlier roster. ∎

## Boundary cases

The theorem supplies an obstruction to some later old-name writes, but absence of that obstruction on the chosen paying pair only suffices for a fresh `h`. Both identity conditions can be checked on small faithful rosters. For the following examples, any roster whose written triples all contain a single name `u` is faithful. If `u` is pinned in a locally permitted triple, set all other unpinned names opposite `u`. The only possible offending pair of other names would have been pinned equal to `u` in a written triple. If three other names are pinned, give `u` a bit occurring at most once among the three. Giving the remaining names its opposite again satisfies every knot.

* **An old holder can still fail.** Start with `{u,a,h}`, `{u,b,v}`, `{u,a,b}` on five distinct names. They share `u`, so this starting roster is faithful. Pair `{a,b}` is held, and no old pair has both `a` and `b` as written thirds. Now write `{a,b,h}` using the existing `h`. If `a=h=0`, the old first knot forces `u=1`, the added knot forces `b=1`, and the old second knot forces `v=0`. The required mixed word `001` is lost on `(a,h,v)`. This disproves the old-holder converse.
* **The tested third must be distinct from the blocking pair.** On four names `u,v,p,q`, start with `{u,v,p}`, `{u,v,q}`, `{v,p,q}`. The roster is faithful by the preceding common-name argument and holds `{p,q}`. Add `{p,q,u}`, using `u` itself. All four possible triples are now written. The satisfying states have exactly two ones, and every mixed word on any three names extends uniquely to such a state. This write is faithful even though the first two knots have common pair `{u,v}` and thirds `p,q`. Here `(u,v,u)` is not a triple of distinct names.

The result decides one local change given a faithful old roster. It makes no assumption about how the old roster was generated and proves no claim about which successive writes a random growth process selects.

## Independent checks

Separate reviewers checked the fixed-pin argument and its boundary examples. An independent truth-table program examined all 1,048,576 rosters on six old names. Among the 8,809 faithful rosters it examined 86,625 fresh introductions on held pairs. The 66,255 accepted and 20,370 refused introductions all agreed with the criterion, including the precise missing words. These counts corroborate the symbolic proof at one width. [Boundary review](independent/referee.md) · [Six-name audit](../../../research/GROWN-RECURSION-20261205-001F/independent/audit.md) · [Complete six-name receipt](../../../research/GROWN-RECURSION-20261205-001F/independent/width6.json)
