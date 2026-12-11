# Asking the same question of the matches themselves

Take a, the earlier products and the initial A from [the two old readings and the knots](recovery.md). Call the set of those products and A together S. Include every completed output outside the two readings. Keep a product on the list even when another birth has used it.

For two different listed names w and c ask whether **a, S, w, c** form the required binding. The only missing words must have a and c equal and all intervening letters opposite. Write w → c if so. An arrow records this test on allowed words. It says nothing on its own about a production or a pair offered by the law.

1. Collect every name at the end of an arrow. These are the matches.
2. Discard a match if any arrow into it comes from another match. Use the *original* set of matches throughout this step.
3. Read the result only if one name remains. Compare this with the actual partners separately. Also test a time before the eligible product finishes, when there should be no partner.

Neither producing inputs of the candidates nor birth order enter these three steps. The decision uses joint states on named sets. Their computation can read the whole stage. No bound on the amount of information inspected is asserted.

## First example

In the five-knot start at count 4 the disclosed requirements are 5, 21 and 65. Distinction 1 is the common finishing name. Immediately after the meeting and also in the middle of the intervening use, there is just one arrow, 125 → 129. In particular, the candidate 129 stays present after it appears in the claim using 129 and 131.

The first advance of 129 makes 163. There are now three arrows.

    125 → 129
    125 → 163
    129 → 163

The first and last of those use an actual input of the candidate in question. For all three, exactly 011110 and 100001 are absent. Both 129 and 163 finish a binding of that form. Only 163 can be reached by starting with another match. The rule offers 129 with 77 and refuses 163. After the next advance both 125 and 129 also lead to 165, and the choice stays 129. These are the names in [the retained comparison](relations.json). Renaming them makes no difference.

## Exact check of the words

Fix a and call the opposite letter true. For a set of required true names L let F(L) be all the signals forced true. By [the literal two-knot calculation](../PRODUCT-HELPER-20261211-001/logic/proof.md#old-assignments-and-the-exact-relation), take the other original common name opposite a, leave other initial inputs false unless required, and apply the two-input implications in any order respecting their actual producers. The resulting true set is contained in every allowed state satisfying L and is itself feasible. The construction works for either sign of a. Pending claims impose no extra condition on signals.

Set L = S together with w. These tests are necessary and sufficient.

* c belongs to F(L).
* For every member u of L, c is absent from F(L without u).
* For every member u of L, u is absent from F((L without u) together with c).

The first excludes the designated combination. The next two are required because every other combination must be available. For sufficiency, consider a different word. If c is false, some premise u is false as well. Its true premises are contained in L without u, so c is not forced. For each false premise, the set of all requested true letters lies in the set used for that premise in the last test. It therefore stays false in the least allowed completion. This constructs all other words, including those with several false premises. Reversing a gives exactly the complementary exclusion. Forgetting any one name permits every word on the rest, since the exclusions disagree in every position. The readings are nonempty and pass K1–K3. They use the [common finite-change sources](../PRODUCT-HELPER-20261211-001/logic/proof.md#finite-changes-at-one-solution).

## Replays

The [checker](relations.py) batches conclusions by extra input and checks every ordered pair. It also enumerates every word of each positive reading on the raw not-all-equal knots and runs the canonical knot check once per distinct resulting relation. A permutation of the names preserves the arrows and the choice. The unchanged reader supplies offers separately. The saved prefixes are drawn from the earlier writer, and each intervening write is checked on its immediate prefix.

| Count | Candidates at saved choice | Binding width | Missing words | Correct stages across both starts |
| --- | ---: | ---: | --- | ---: |
| 4 | 56 | 6 | 011110, 100001 | 28 of 28 |
| 8 | 128 | 7 | 0111110, 1000001 | 28 of 28 |
| 16 | 238 | 8 | 01111110, 10000001 | 28 of 28 |

The 84 stages include 6 correct empty answers before the corresponding product finished and 78 correct single choices. They contain 2,139,392 ordered pairs in total, counting repeated queries on different prefixes. There were 138 positive comparisons, counting repetitions. The histories are prescribed controls and supply no frequency estimate. The smallest replay took 0.13 seconds. The full replay took 1.02 seconds with a 384 MiB cap, using less than 26 MiB.

```sh
prlimit --as=402653184 env PYTHONPATH=tools .venv/bin/python -B research/WHOLE-CHOICE-20261211-001/relations.py
```

The [independent replay](referee/review.md) includes six additional earlier stages. The [comparison](compare.py) checks the stages in common, their full positive lists, the offered pairs, and the separate [maker tests](replay/replay.md). All 84 agree. The [repeated test](recurrence.md) instead admits earlier H and R names too and updates the earlier requirements after each intended use.
