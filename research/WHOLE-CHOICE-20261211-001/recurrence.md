# One initialization, then the same choice at every return

**Result.** In either start of the [specified law](../PRODUCT-HELPER-20261211-001/instrument.md), give the reader the two earlier bindings B(2) and B(4) at the finish of H₄. From then on let it inspect the unordered knots after every birth. It can give exactly the pair available for the H advance at a doubling, including the empty answer when that advance is unavailable. This holds in every legal continuation. Every fair order reaches all these choices.

This is a comparison with one part of the law's offers. The rest of growth still supplies the products, advances and meetings. The reader remembers a growing set. [Design](repeat_design.md) · [Independent argument](audit/review.md#repeating-the-choice-from-the-first-two-readings)

## What to read

1. [Recover](recovery.md) the finishing distinction a and the unordered set S of the initial A and the first two selected products from the starting evidence. Keep a and S. The two supplied lists are no longer needed.
2. At each birth find all completed outputs and their unordered making inputs from the written knots. Consider **every** ordered pair of different completed outputs outside S. Write w → c if on a, S, w, c exactly two words are missing, with a and c equal and every other letter opposite. This is the [whole binding test](relations.md). Keep products even if other births have used them.
3. Collect all ends of arrows. Discard an end if it has an arrow from another end in that original collection. Do this once. If none remains, offer nothing for this advance. Otherwise there will be one remaining product c and a single w with w → c.
4. Starting at w, examine the two inputs that made it. While one input directly helped make the other, remember the former and continue with the latter. Stop when neither directly helped make the other. Call the **last** remembered name h. Sharing an input does not suffice.
5. If h and c have no written knot together, give the pair h,c. If they already occur together in a knot, add c to S and give no pair. No other use changes S.

The test has no count, order of introductions, list of roles or signal for when to try again. It uses the actual knots to find the completed names, trace the making inputs and see the written use. Only step 3's selection from the comparisons can dispense with making inputs. It is not a bound on how much of the present pattern the reader inspects.

## Why this repeats

Use T for the current doubling count in the proof. Initially T = 4. Suppose S contains the initial A and precisely the selected products at 1, 2, 4, …, T/2. The last of these products is complete. Until the advance from H at T is claimed, no later pulse can have started. Indeed its initial V would need the corresponding H, which requires the intervening H advances in order. This remains true at the claim itself since the finish is a separate birth. [Supplies at every pulse](../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

The [classification on all completed products](proof/proof.md) therefore applies, even before the current H is present. No arrows occur until the selected product X at T is complete. X needs the current V, which already requires that H. Once X is present the only arrows are

* V → X, and
* V → W and X → W for every present positive advance W of X.

It follows that X alone survives, with unique input V in this comparison. In particular, advancing X as far as desired first gives no competing survivor. No part of this argument singles out the newest product by its time of birth.

**Finding its partner.** Write Vⱼ for the V at second count j of this pulse. The V found by the test has undergone at least two advances. For j at least two, the inputs of Vⱼ are Vⱼ₋₁ and Vⱼ₋₂. The latter helped make the former. Following the former therefore leads to V₁. Its inputs are V₀ and H at T, and that H helped make V₀. The last step remembers H. V₀ itself uses the preceding terminal R and H. Since T/2 is at least two, the terminal R used the two preceding R names, and H used the preceding H and an interior R. The two inputs of V₀ can share a maker input, but neither made the other. This is exactly where the procedure stops. The sequence is unambiguous since a product always comes after its two making inputs. No order needs to be supplied to follow direct uses.

**Knowing when to change S.** The two recovered names finish in separate knots. Their first common knot must be a claim on their pair. In the settled reading this pair has exactly one target, the next H advance, and only X can supply that advance. The first return has already fixed the initial roles. See [agreement of offers](../CANDIDATE-BINDINGS-20261211-001/saved/proof.md#offer-agreement-and-order-limits) and [uniqueness of physical pairs](../PRODUCT-HELPER-20261211-001/supply/proof.md#disjoint-offers-and-the-physical-order). In particular, a claim making Q or an advance of X can use X first without changing the answer.

The H claim adds a fresh private distinction. Every assignment on the old names still extends. The completed products and **all** the tested bindings are identical just before and just after that claim. The advance is now unavailable. This proves that those readings alone cannot tell the reader when to move on. Seeing the knot as soon as it is written suffices.

At that birth S gains X. This gives exactly the hypothesis with 2T in place of T. The new selected product cannot yet be present since the intervening H is still pending. The comparison would therefore already be empty under the new S. Repeating the argument proves the assertion at every birth. The [fairness argument](../PRODUCT-HELPER-20261211-001/supply/proof.md#disjoint-offers-and-the-physical-order) for the unchanged law guarantees eventual completion at each finite doubling. It supplies progress, whereas the comparison itself gives agreement even when progress is delayed.

## Limits

An empty answer concerns only the doubling advance. Before X arrives, H may meet a terminal R or help V advance. Between doublings an interior R can advance H. All those offers remain with the original law. This result gives a way to recognize the specified offer without guessing which products have never been used. It does not choose the next birth among all legal births, locate the first two readings, or show how to recover the remembered set after an interruption. Each return adds one remembered name.

## Checks on the starting point

The [replay](repeat/replay.md) uses two ordinary and two delayed histories, all with no pending claim at initialization. To challenge this convenience, a [separate check](pending.py) after the replay inserted each other possible claim singly just before the finish of H₄. There were 12 such claims in each start. In all 24 cases the two readings and unordered knots still gave the same three earlier requirements and the right empty answer. The proof above allows arbitrary pending claims. The calculation is a check on the examples.

```sh
prlimit --as=402653184 env PYTHONPATH=tools .venv/bin/python -B research/WHOLE-CHOICE-20261211-001/pending.py
```
