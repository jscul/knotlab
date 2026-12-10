# Part 1: the structure with no order, and what the gate's order adds

*Revised after the referee (R1): Lemma 3's last case corrected, Lemma 2′ added, Proposition 6's wording and seven-name census added. The version frozen with the instrument is in the repository's history.*

**Setting.** A stage T is a set of not-all-equal knots on names; Sol(T) is its set of allowed states. For a set W of names, T's words on W are the restrictions of Sol(T) to W. Up to the global flip the words on three names (a, b, c) fall in four classes: one colour (a = b = c), and three mixed classes (b = a ≠ c, c = a ≠ b, a ≠ b = c). T is **faithful** when some state is allowed, no pair is tied, each knot shows exactly its three mixed classes, and every other three names show all four classes. This is what the archived gate tests (`growth.ModelBank.check`, with `bad_fan` refusing only certified unfaithful stages and fresh births accepted only where faithfulness is proved to hold).

## Lemma 0. A faithful stage is fixed by its allowed states

The knots of a faithful T are exactly the triples on which Sol(T) misses the one-colour class. So two faithful stages on the same names with the same allowed states have the same knots. ∎

## Lemma 1. Facts belong to the stage

Every fact T holds on W (its words on W) is a function of the set of knots alone, not of any order in which they were written. If T ⊆ T′ (every knot of T is a knot of T′), every state of T′ restricted to T's names is a state of T, so T′'s words on W are among T's. Hence along every chain of stages, a fixed set's words only shrink and the bits it hides only grow, whatever the chain. ∎

This is the order-free form of the emergent-rate study's lemma ("a birth leaves old words unchanged and an old write only removes words"), which was stated for law A's histories.

## Lemma 2. The gate and the order

Let T be faithful and k₁, …, k_m an order of its knots in which each kᵢ (i ≥ 2) holds a pair held by k₁, …, kᵢ₋₁. Write Pᵢ = {k₁, …, kᵢ}. Every Pᵢ is faithful (passes the gate) **if and only if** no kⱼ is implied by Pⱼ₋₁ (Pⱼ₋₁ misses the one-colour class on kⱼ).

*If.* Fix i. Restricting Sol(T) to Pᵢ's names gives states of Pᵢ, so every word T shows on Pᵢ's names, Pᵢ shows. A knot of Pᵢ is a knot of T, shows T's three mixed classes, and cannot show the one-colour class. A triple of Pᵢ's names not in T shows all four classes in T, so in Pᵢ. A triple u = kⱼ with j > i shows T's three mixed classes; if Pᵢ missed its one-colour class, then so would Pⱼ₋₁ ⊇ Pᵢ, and kⱼ would be implied by Pⱼ₋₁. No pair is tied in T, so none in Pᵢ, and Sol(T) is not empty.

*Only if.* If kⱼ is implied by Pⱼ₋₁, all three of its names are in Pⱼ₋₁ (a name in no knot of Pⱼ₋₁ is free), so Pⱼ₋₁ has an unwritten triple missing the one-colour class and is not faithful. ∎

**Corollaries.**
- A knot of T is **redundant** when the other knots imply it. If T has no redundant knot, no knot is implied by any part of the others (fewer knots allow more states), so every order holding a pair at each step passes the gate. Two orders of one stage differ at the gate only through its redundant knots.
- If every knot of T is redundant, T has no order at all: whichever knot comes last is implied by those before it.
- More strongly, if a set C of knots on names N has every knot implied by the others, no gated history ever holds all of C, nor all of C but one: with all but one present, the missing one is implied and unwritten, and the stage is not faithful. (Knots on other names only remove states, so this holds inside any larger stage.)

## Lemma 3. Two kinds of refusal

Let S be faithful and k an offer the gate refuses at S.

- **Structural**: S + k has no state, or ties a pair, or misses a mixed class on some three names. Every stage T′ ⊇ S + k misses the same words (Lemma 1), and a tie or a missing mixed class is unfaithful whether or not those three names are a knot of T′. So **no faithful stage, reached in any order, contains S + k.**
- **Not structural**: otherwise. Then S + k misses only one-colour classes, on some unwritten triples I. Writing them too does not change the allowed states (each is implied), so S + k + I is faithful: every knot shows exactly its mixed classes and every other triple all four. The whole S + k + I holds together, and the gate refused k only because a knot's fact appeared before it was written. Such a refusal falls in one of three cases (the stand-in advisor's split; *the first draft of this lemma, frozen with the instrument, said that writing I first always lets k pass, which is false*):
  - **avoidable:** the knots of I and k can be peeled off S + k + I back to S, each not implied by the rest, so writing I first in that order and then k passes (held pairs aside);
  - **not through S:** S + k + I has a single-write order, but none that runs through S;
  - **blocked for ever:** S + k + I holds a self-implying set (below), so no single-write history ever holds S + k, in any order. Example: S is the 6-name stage of Proposition 6 without (0, 1, 2) and (3, 4, 5); S is faithful, S + (0, 1, 2) forces only (3, 4, 5), and S + (3, 4, 5) forces (0, 1, 2) just as well.

∎

## Lemma 2′. Which stages have an order (the stand-in advisor's statement, proved by the referee)

Call a set C of knots **self-implying** when each knot of C is implied by the other knots of C. Ignoring the held-pair condition, a faithful stage T has a single-write order (every prefix faithful) **exactly when it holds no non-empty self-implying set.**
- *Only if.* The last-written knot of a self-implying set is implied by the knots of the set written before it.
- *If.* If T holds no self-implying set, some knot of T is not implied by the rest (else T itself would be one). Removing it leaves a faithful stage (as in Lemma 2's "if") with no self-implying set. Recurse, and reverse the peeling.
- *Peeling is confluent.* A union of self-implying sets is self-implying, so T has a largest one, M. Peeling never removes a knot of M, since the rest of M implies it, and it stops only on a self-implying set, so it stops exactly at M.

**With held pairs, open.** A pair-joined faithful stage with at most one redundant knot has an order: start at the redundant knot and add the rest in any pair-joined order (a knot the others do not imply is implied by no part of them). Beyond that case a counterexample would be a faithful, pair-joined stage with no self-implying set in which every knot is either implied by the rest or needed to keep the rest pair-joined. The referee found none: exhaustively on 7 names or fewer, every pair-joined faithful stage holding a redundant knot also holds a self-implying set (15 of 6,258 on 6 names, 2,625 of 424,672 on 7), and 872 peelings of grown stages at 150 and 300 names, uniform and adversarial, never got stuck.

## Lemma 4. A knot with a name of its own says nothing about the other names

If a name x is in exactly one knot (p, q, x) of T, every state of the other knots extends to x (x ≠ p when p = q, anything otherwise). So T's words on any set of other names are those of T without that knot. ∎

This is the order-free core of the relation study's theorem that no newborn first forces a parity on old names: at its birth, a newborn is a name in one knot.

## Proposition 5. The stall is a closed whole

Every stalled law-A history regrown here, and every one the five-name study's referee regrew, stops on the four knots of four names {0, 1, 2, 3}. No faithful stage linked through shared pairs strictly contains it. Proof: such a stage has a knot sharing a pair (p, q) with the four, and since every triple of the four names is already written, its third name n is new. With r, s the other two names, the knots (p, r, s) and (q, r, s) give r = s ⇒ p = q = ¬r, and then (p, q, n) gives n = r. So the words with r = s ≠ n are missing on (r, s, n): a mixed class, which no faithful stage allows (Lemma 3). ∎

So law A's stalls (4,456 of 10,000 histories in the five-name study's sample) are not an accident of the order: the four-knot whole admits no joined extension in any order. Which share of histories reach it is the law's weighting.

## Proposition 6. A coherent whole that no single-write reading builds (computed)

On six names, the eight triples taking one name from each of the pairs {0, 5}, {1, 4}, {2, 3} (the literature's octahedron, named once as the literature's) form a faithful, pair-joined stage with 18 allowed states, and each of its eight knots is implied by the other seven (checked by enumerating all 64 states). By Lemma 2's corollaries, no gated history ever holds seven or eight of its knots on these names. The exact census of Part 2 finds it is the only such stage up to renaming on six names or fewer. Its three four-name sets made of two of the fixed pairs each hold 12 of their 16 words with every part free.

- **It is the closure of four knots no two of which share a pair** (the stand-in advisor's link, checked by enumeration): the halves (0,1,2), (0,3,4), (1,3,5), (2,4,5) and (0,1,3), (0,2,4), (1,2,5), (3,4,5) each allow the same 18 states and each implies the other; in design theory's words (the literature's), each half is a Pasch configuration and the pair is its smallest trade. So any faithful stage holding one half holds the whole, and has no single-write order.
- **On seven names** (the referee's exhaustive census): every pair-joined faithful stage without an order holds the 6-name stage, and the largest self-implying sets there are the 6-name stage (2,520 stages) or the twelve triples taking one name from each of {0, 6}, {1, 5} and {2, 3, 4} (105 stages), which hold three copies of it.
