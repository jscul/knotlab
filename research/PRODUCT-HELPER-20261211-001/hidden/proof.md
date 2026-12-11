# A wider knot that needs the products to be made

**The question.** In the [first reading](../width/proof.md) each selected A or B product contributes a letter. Once those letters are given, omitting a product's birth leaves the forbidden pair unchanged. Is there a reading in which the products themselves are hidden and each has to be made as well as used?

**Yes.** In either version of the [same law](../instrument.md), every fair history supplies a knot on 2m+5 distinctions for each m ≥ 1. It needs each of m+1 successive selected products, from the first to the one at T = 2^m. Removing either written knot that makes any one of those products frees every word. So does removing either knot that uses it to advance H. In each comparison all other knots and names stay in place. This is the [separate control](../hidden_design.md) motivated by the first reading.

## The seven-name example

Take these letters in order. The two counts identify the signal being read.

| Name | Signal |
| --- | --- |
| 1 | H(1,0) |
| 2 | The initial A(1,5) |
| 3 | V(1,5) |
| 4 | V(2,14) |
| 5 | H(3,0) |
| 6 | R₁(3,7) |
| 7 | H(4,0) |

The missing words are **1111001 and 0000110**. The first four letters, when true in the calculation below, force H(3,0). In doing so they make the hidden B(1,5), advance it to B(2,14) and make the hidden A(2,14). The first product is needed by H(2,0), the second by H(3,0). H(3,0) together with R₁(3,7) then forces H(4,0). Dropping any one letter leaves all combinations on the other six possible.

## The general reading

Take p through 1, 2, 4, …, T. Write Xₚ for the selected meeting product and Yₚ for its arriving A or B. Write Vₚ for V at that meeting, so its two counts are p and gp, with g alternating between 5 and 7. Write R(p,t) for the returning signal t advances after its guide, at first count p+t, second count g(p−t). Abbreviate H(h,0) by H(h). Use the following list S.

* H(1) and the initial A, which is Y₁.
* V₁, V₂ and, if T ≥ 4, V₄.
* For each p < T, the first two available **interior** R(p,t). None at 1, just R(2,1) at 2, then two at each later p.

Follow S by the three letters U = H(T+1), D = R(T,1), W = H(T+2). These are distinct, since T ≥ 2. Neither a nor b, nor any Xₚ, is observed. For m = 1 there are four names in S. For m ≥ 2 there are 2 + 3 + 1 + 2(m−2) = 2m+2. Thus in every case the width is 2m+5.

## Exactly two conditions at a fixed value of a

Use the [physical projection](../logic/proof.md) and [supply and uniqueness proof](../supply/proof.md). Fix a letter for the shared name a. Call the opposite letter true. For any given observed true inputs, close them under the implications of the actual written productions. Leave b opposite a and E, if present, equal to a. This gives the fewest forced signals. It extends to all the private names. So an observed word is possible at this value of a precisely if the closure misses every observed false letter.

The full test on this list is

```text
all of S true    → U true
U and D true     → W true.
```

**Which inputs are independent?** In the least closure the unobserved G seeds stay false, and G advances cannot start. So the first R(p,0) at each guide stays false. R(p,1) needs that initial R, and R(p,2) needs both previous R. These first two each stay false unless supplied by observation. This includes D. The unobserved H(0) and V(1,0) remain false. H(1), the initial A and V₁ cannot be supplied by anything else in this closure.

The terminal R(1,1) cannot be made, since no interior R is available there. Neither can R(2,2), since the one available interior R(2,1) would still need R(2,0). Thus V₂ and V₄ cannot be reached from the start of their streams. They remain independent observations when included. Later observed H values cannot supply any of these missing inputs. These arguments use the actual introductions. In particular there is no extra reverse meeting writing the already present A seed.

**Why S suffices.** Starting with Y₁, each guide Vₚ makes Xₚ from Yₚ. The first advance of Xₚ also has its helper Yₚ, so this product supplies the next Y. At H(p), Xₚ supplies the first H advance. For p < T the measured interiors supply all the intervening H advances to H(2p). Indeed at p ≥ 4, R(p,1) and R(p,2) propagate together to every later R up through R(p,p). At p = 1 and 2 the shorter list covers every interior step directly. For p ≥ 4, the terminal R just obtained meets H(2p), making V(2p,0). With that H present its V stream can make its first advance, then all the rest up to V at the next guide. This is why the list stops supplying V after 4. Induction now gives every selected X through T and hence U.

**Why every member of S is needed.** Suppose U is derived without being given. Trace its actual H predecessors back to H(1). Each step needs its particular partner. This includes every observed interior R in S and each Xₚ. The selected X have only their actual meeting producers. These need Y₁ and all the observed guide V letters along the way. Every one of the indicated inputs was proved independent above. Hence all of S must have been given. Reading U itself as true creates no such backward requirement. W's only producer uses U and D, and there is no other observed output left to check. This proves exactness, including the transitive consequence for W. It applies already to any prefix containing these observed signals and their introductions, and after any further legal writes. Future births preserve every old state.

## Forgetting a and testing each physical omission

For a given word each condition can fail at only one of the two choices of a. A word therefore fails at both choices just when the two conditions fail at opposite choices. Exactly the words with all of S and W equal to one letter and U and D equal to the other are forbidden. Every other word extends. Changing any one specified letter of a forbidden word suffices to extend it. Thus the whole is constrained, every proper part is free and the reading is nonempty. This proves K1–K3. The [common solution](../logic/proof.md#finite-changes-at-one-solution) witnesses a finite change at every observed name in the endless history. This is a native reading at that solution.

For each p ≤ T omit either physical knot making Xₚ. That X is unobserved and no remaining rule can supply it in the least closure, so the H advance that needs it cannot fire. Omit either knot of that H advance instead and the very same step is missing. Neither omission can introduce a new way of forcing any observed input. In either case U must now be given if true. Only the second condition remains. Every word satisfies it for some choice of a. In contrast, omitting a use of Xₚ in Q retains the whole derivation from S. No G was available and the measured interior R did the necessary work. This last control distinguishes this reading from the [two inputs to a return](../supply/proof.md#cuts-and-repairs), where Q matters.

Adding V at the guide at 8 when T ≥ 8 is unnecessary. Forgetting it still leaves this entire constrained reading. In particular a larger measured list alone is insufficient. Width counts indispensable names in this specified reading, without an optimality claim. The two words remain one complementary pair, and exchanging the letters on U and D puts them in all-equal form. The kind of relation repeats even as the number of names required grows.

## Cross-check by two methods

The [coordinator's check](../hidden_audit.py) reads both physical starts built by the [independent reviewer](../referee/replay.py) with the [unmarked reader](../finite/reader.py). At fixed a it propagates minimal sufficient sets exactly as in the [first check](../crosscheck.md). It then checks the two letters of a, uses knotlab on the projected relation, and separately solves every possible word on the original physical knots. With each physical omission the old allowed words must remain allowed, so testing the two previously missing words suffices.

| T | Selected products hidden | Names read | Allowed | Single omissions freeing every word | Comparison omissions keeping the forbidden pair |
| --- | --- | --- | --- | --- | --- |
| 2 | 2 | 7 | 126 | 8 | 4 |
| 4 | 3 | 9 | 510 | 12 | 6 |
| 8 | 4 | 11 | 2,046 | 16 | 8 |
| 16 | 5 | 13 | 8,190 | 20 | 10 |
| 32 | 6 | 15 | 32,766 | 24 | 12 |

The counts are **per start**, the same in both. Each product has two knots for its birth, two for its H use and two for its Q use. At T = 32 the histories had 1,215 and 1,216 knots. The [raw results](../hidden_audit.json) give the names and missing words. A second [physical replay](replay.md) checks the first four sizes. The proof covers the continuing system independently of the sizes checked.

The pilot through T = 4 took 0.22 seconds. The full check took 8.94 seconds, using less than 33 MiB under a 768 MiB cap. Run from the repository root.

```sh
PYTHONPATH=tools prlimit --as=805306368 -- .venv/bin/python -B research/PRODUCT-HELPER-20261211-001/hidden_audit.py
```
