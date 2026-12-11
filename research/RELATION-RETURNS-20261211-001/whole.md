# What one binding can replace

**Theorem.** In every fair history of either [unchanged rule](../PRODUCT-HELPER-20261211-001/instrument.md) from one knot, one emergent binding can replace **all** the knots written up to its completion when computing the next binding in this sequence. This holds at every step of the same sequence. Each step adds indispensable names. The earlier output is hidden in the new binding. This is equality of particular sets of allowed words. It does not reconstruct the earlier history or determine the next offer.

## A first example

Write a for the distinction used in every finish. Read it as an ordinary letter, allowed either value. H₁, H₂, … are successive signals grown by the rule. X₁, X₂, X₄, … are products of its selected meetings. R(2,1) is a signal made on the return from the second meeting. The [supply proof](../PRODUCT-HELPER-20261211-001/supply/proof.md) gives the actual producers, for every fair order. These names describe the history. They are never written as instructions into its knots.

| At completion | Read in this order | Missing words |
| --- | --- | --- |
| H₂ | a, H₁, X₁, H₂ | 0110 and 1001 |
| H₄ | a, H₁, X₁, X₂, R(2,1), H₄ | 011110 and 100001 |
| H₈ | a, H₁, X₁, X₂, R(2,1), X₄, R(4,1), R(4,2), H₈ | 011111110 and 100000001 |

Take the first missing word at H₄. In any attempt to realize it, a is 0 and H₁ and X₁ are 1. The four-name binding rules out 0 for H₂. With H₂ now necessarily 1, X₂ forces H₃ to 1, then R(2,1) forces H₄ to 1. This contradicts the final 0. Exchanging 0 and 1 gives the other sign. No one supplied a value for H₂. In other words the earlier binding forbids exactly the escape the later writes would have permitted. The very same six-name binding then plays this role at H₈.

## Why it repeats without a last step

Let T be a power of two starting at 2. Write G(p) for the short **list** consisting of Xₚ and the first two interior R(p,t) with t less than p, or as many as exist. This list has lengths 1, 2, 3, 3, … . M(T) concatenates G(p) for p from 1 up to but excluding T, in doubling order. This notation for a list is separate from the rule's G signals. Read

* B(T) on a, H₁, M(T), H_T.
* C(T) on a, H_T, G(T), H₂T, where H₂T means H at count 2T.

These readings share exactly a and H_T. For any choice of a call its opposite letter true. Then the two readings are precisely

    B(T)    H₁ and all of M(T) true   imply H_T true.
    C(T)    H_T and all of G(T) true   imply H₂T true.

**Exactness.** Each production writes two actual not-all-equal knots (c,u,d) and (d,a,r) with a private d. Forgetting d forbids precisely c = u opposite a with r = a. Other assignments admit a choice of d. The [physical proof](../PRODUCT-HELPER-20261211-001/logic/proof.md) allows us to take the other common name opposite a and any initial helper equal to a. The smallest set of true signals closed under the resulting implications gives a completion whenever it does not force an observed false name.

No observed product starts the arriving stream by itself. Its first advance still needs its arriving parent, all the way back to the initial A, which stays false in that smallest set. No hidden G seed starts, so the first R at each meeting stays false. Each of the first two interiors needs that first R unless observed. Thus all observed X and interior inputs are free. H₁ requires the unobserved H seed. In C(T) the earlier X₁ and H₁ are absent from the observations, so H_T is a free input as well. Giving the output true has no backward effect. The only way to force it is by the indicated H advances. Each requires its partner, including every listed interior. Two successive interiors supply each later interior because its parents are the two preceding R signals. This proves both directions of the displayed descriptions. The [earlier observation](../PRODUCT-HELPER-20261211-001/width/proof.md) used this same independence.

Each relation therefore excludes just the two words with the first and last letters the same and all intervening letters opposite. It is nonempty and losing even one letter frees every remaining combination. These are knots under the allowed-state test. Their names inherit the [finite changes at a common solution](../PRODUCT-HELPER-20261211-001/logic/proof.md#finite-changes-at-one-solution) of the endless system. The argument describes each finite observation inside that system. Every earlier state extends through further writes.

**The point in the order matters.** Take the entire prefix through the finish of H_T. The initial signal V(T,0) of the next interval needs H_T. The next selected X_T needs the V stream it starts. P at that meeting needs the same V, Q needs the product, and the returning R needs Q. All their requisite claims and finishes, and every H step from H_T to H₂T, are strictly later. This remains true with other offers interleaved. Thus the later writes alone enforce C(T). Conversely they admit at least the intact words of C(T), by deletion. Equality follows. Choosing a point after the first new H advance could leave some needed R advances in the discarded prefix.

**Exact substitution.** Remove all earlier knots and reinstate only B(T), on the original names. Every intact state still works. For either sign of a, B(T) followed by C(T) excludes both previously missing words of B(2T). There are no further exclusions. Indeed the two bindings alone suffice,

    B(2T) = forget H_T from [ B(T) and C(T) ].

If all old inputs are true, H_T must be true. Otherwise take it false. This also constructs the required witness for every allowed later word. The width goes from 4 to 6 to 9, and then up by three each time. Once a step is finished, its result is exactly the input relation of the next step. One can perform the substitution successively, or replace the earlier prefix once and keep all the later writes through any further endpoint.

**Controls.** Without B(T), choose H_T false. With no prefix left, none of the later writes can supply it. The earlier inputs can be set as requested, the same independence argument applies, and the later reading is free. Equivalently for the two missing words, every earlier input has the true letter and the requested output has the false one. Set new measured inputs true and all H signals from H_T on false, and take the least completion. Since every intact word remains possible, this suffices. Forgetting any name of B(T) returns the very same failure. Removing either actual knot of the final H_T advance alone also releases both signs, without having to remove the entire prefix. For the two-binding comparison, C(T) alone allows H_T false, B(T) alone allows H_T true. Weakening either to a proper projection therefore fails. Keeping only one excluded word recovers only its own sign. The X products appear as letters here. This test needs their use on H. For a test of their actual creation see the [separate comparison](supply/proof.md).

## What happens when a is hidden?

There is a second exact composition, with a different dependence. Start at T = 4. Use the [seven-name reading and its extension](symbolic/proof.md) L(T) on S, U, D, the lists G(p) for 4 ≤ p < T, and H_T. Here S is H₁, the initial A and the first two guide V signals, U is H₃, and D is R(2,1). Define J(T) on S, U, H_T, G(T), H₂T. Neither observes a. Both exclude exactly the pair with S and the last letter equal and all other letters opposite.

For L(T) this is the [two-sign argument](symbolic/proof.md), which accounts for possible extra implications at a fixed value of a. For J(T), S forces U and H_T with G(T) forces H₂T. In the least completion D stays false, shutting off all later H advances from U. R(2,2) has no source, so V₄ cannot start. If T is greater than 4 no earlier X₄ is given either, so the arriving parent cannot reach T. For T = 4 the observed X₄ still needs V₄ to be derived. Thus H_T, X_T and the two interior R inputs are independent here. Exactly the two indicated implications remain at fixed a. They can fail at opposite values of a precisely on the stated missing pair.

    L(2T) = forget H_T from [ L(T) and J(T) ].

On a missing word of L(2T), the first binding excludes one choice of H_T and the second excludes the other. All intact words extend because the two are actual projections. This gives widths 7, 10, 13, 16, … . Both bindings reuse the same early implication from S to U. They do not count as two independently grown parts.

**The important difference.** Replacing the prefix by L(T) alone and keeping only the actual later writes fails. At the positive missing word choose a = 0, give S the letter 1, U and the measured guards 0, H_T the letter 0 and H₂T the letter 1. L(T) accepts. The early implication to U has been removed. Later H advances cannot force a conflict, and the new product and R inputs need not be true. The opposite word follows by complementation. J(T) is an intact reading that reuses earlier work, so reinstating J(T) is stronger than leaving just the later writes. This is why the two tests must be reported separately.

## Physical check

[Design](whole_design.md) · [Checker](whole.py) · [Exact results](whole.json)

The smaller run through H₈ took 0.80 seconds. The full check through H₃₂ took 24.51 seconds and under 52 MiB with a 768 MiB limit. It checked every offered pair used after the first knot, 570 and 571 on the two starts, and all words at every reported width, through 16. It also checked the projected exclusions with knotlab. The table gives the five-knot start. The comparison has one more old knot each time.

| Earlier output | Earlier knots erased | Later knots retained | Width with a | Width hiding a |
| --- | --- | --- | --- | --- |
| H₂ | 27 | 48 | 4 → 6 | — |
| H₄ | 75 | 72 | 6 → 9 | 7 → 10 |
| H₈ | 147 | 166 | 9 → 12 | 10 → 13 |
| H₁₆ | 313 | 258 | 12 → 15 | 13 → 16 |

Each displayed step passes the two-relation test and either single physical omission. Only the column with a passes the entire-prefix test. All choices of a are allowed throughout that comparison. No assignment is provided from outside.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RELATION-RETURNS-20261211-001/whole.py 5
```
