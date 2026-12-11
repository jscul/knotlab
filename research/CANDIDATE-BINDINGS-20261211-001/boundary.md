# Where the two products first become distinguishable

**Result.** In the comparison between the two products of meetings at the same count, no fixed number of generations suffices. There is nevertheless a first generation that suffices at each tested return. Its value is exact for this family. Starting at a power of two T ≥ 32 it is **1 + T/8**. The observation and the meaning of a generation matter here.

[Initial question](instrument.md) · [Boundary prediction](boundary_design.md) · [Why shorter observations fail](ancestry/proof.md)

## What the reader gets

Use the two old bindings B(T/2), B(T) of the [prefix replacement proof](../RELATION-RETURNS-20261211-001/whole.md). Call the union of their names O. Give their membership, both candidates and each candidate's own producing knots. To read one generation, expose the two written knots that produced each candidate, including their two inputs and private distinction. For another generation do this for the newly exposed inputs. Keep every name shared by identity, including the finishing distinction a. Give the full set of jointly possible words on the names in view. Give no mark on an input merely because it was one of the original seeds. The calculation of actual eligibility is done separately on the full pattern.

This comparison stops after the two meetings, before their outputs are used. At the selected count T, the products X and P both use V. X also uses the arriving A or B signal Y. P also uses G. Only X can advance H. T and these roles name things for the proof. The reader has no such labels. The missing words and memberships of the old bindings [identify the H output](../RELATION-RETURNS-20261211-001/choice.md#what-the-preceding-binding-adds).

## How to choose without knowing T

Start with one generation and repeat the following test. Call a name exclusive to one candidate when it occurs in the revealed history of that candidate and does not occur in the other's.

1. If just one candidate has an exclusive name already in O, use that candidate.
2. Otherwise consider each allowed earlier word on O. Hold just that word fixed. Ask of each exclusive name in turn whether it can take **either** letter. If every exclusive name on one side can take either letter at every earlier word, while some name on the other side loses a letter at some earlier word, use the side that retains both letters.
3. If both sides still agree, look one generation further back. No chronology or count enters this decision.

An individual freedom is distinct from simultaneous freedom of all the names. We allow every other name outside O to readjust on every test. Below the stated boundary, exchanging the two histories preserves all these data, so neither of the first two tests distinguishes them. The guarantee concerns the two stipulated candidates. No way of finding the earlier lists or extracting all the relevant producers from arbitrary evidence is assumed to follow.

## The sharp boundary for T ≥ 32

Write q = T/4. The previous guide using this G is at q. From that occurrence to G at T there are (T−q)/3 = T/4 advances. Each interior advance uses its two predecessors. Thus seeing r generations including the product reaches at most 2(r−1) advances back from its input. The [exchange proof](ancestry/proof.md) shows that **every** r with 2(r−1) < T/4 permits a swap of the two candidates preserving the entire observation. This includes the old readings, all displayed private names and all shared distinctions, and works with either order of the final two productions. Hence no choice respecting renaming can work on that evidence.

At equality, r = 1 + T/8, the P side first exposes G at q. The X side reaches only the continuing Y at first count 3T/4. Neither side has yet reached an exclusive name in O. We show that test 2 now chooses X.

**A word that rules out a letter on the P side.** Choose a = 0 and put 1 on every other name in O except the first interior R of the return from q, which gets 0. This is an admitted word. The two earlier H conditions allow it. In the least completion the G seeds and initial A are false, so no R start is forced and the first interior at q cannot be derived. The measured H outputs may be true even when a premise is false. Equivalently complete the two prior implications as in the [old projection proof](../RELATION-RETURNS-20261211-001/whole.md), setting the other common name to 1. All later births preserve this word.

At q/2 there are at least two interior R signals, both 1 in this word. They force every later R of that return, including its terminal. H at q is forced by H at 1 and the measured earlier helpers through the return from q/2. The terminal and H at q supply the V signal and its advances to the guide at q. So V and X at q are both true, the latter by observation. If the now exposed G at q were true, V and G would produce P, X and P would produce Q, and Q with G would produce the R start. That start with Q forces precisely the first interior R which was set to 0. Thus G at q can only be 0. Complementing gives the other sign. The ordinary [two-knot implication](../PRODUCT-HELPER-20261211-001/logic/proof.md) is the only inference used.

**Every single exclusive name on the X side retains both letters.** Fix any allowed O word. As in [the earlier observation](../PRODUCT-HELPER-20261211-001/width/proof.md), choose the other common letter opposite a, the initial A false relative to a, and the G seeds false. The measured X products through T/2 may be supplied by their observed letters. The incoming carriers stay false because the first advance of each X also needs the preceding arrival. This permits setting the continuation after the X at T/2 false up to the displayed Y sequence. No signal on this continuation after T/2 is an ancestor of any member of O or of the shared V sequence. In particular, later Y values cannot force an earlier H.

For a single prescribed Y signal in the exclusive sequence, leave its earlier unmeasured continuation false. Its producer therefore allows either output. Complete its later consequences in order. For a private name inside this sequence, both of its actual inputs are later than T/2. They can be made unequal by leaving the earlier one false and choosing the later one true. Either private letter then works, with the output free to adjust as needed. At the final meeting, keeping Y false permits either X output. To vary the meeting's private name, make Y differ from the already completed V. Y can take either value without affecting V. This exhausts the exclusive names. Nothing in this argument stipulates that a given Y letter can be varied while holding its other visible relatives fixed.

Hence test 2 succeeds exactly at equality. The construction starts from actual legal histories in both starts, with unbounded T. This proves a lower bound and a matching decision for this comparison only. It is a statement about how much of the production history is visible, not the number of co-knotted steps from a common name.

## The three smaller counts

The first overlap with a previously observed X on the eligible side occurs at 1 + T/4 generations, since reaching the product at T/2 requires T/2 advances back from Y. At 4, 8 and 16, it is this overlap that first distinguishes the sides. At the earlier G contact the V needed for the large-size proof cannot yet be forced by two interiors at q/2. A missing premise alone would not prove symmetry. Here is the finite certificate.

On the [actual replay](boundary.py), remove just the displayed producer knots temporarily. Among their names retain all old names, the exposed inputs with undisplayed producers and every internal name still mentioned in the remaining knots. For each possible assignment on O and the remaining shared inputs, the solver verifies **every** combination of the exclusive inputs still mentioned or exposed. At 16 this includes the internal G at 4, since an old production still uses it. Ignoring this extra occurrence would invalidate the factorization. The private names attached only to the displayed producers need no test in the remainder. The following counts are per start, holding a at 0. Complementation checks the other sign.

| T | Last exchangeable generation | Earlier and shared assignments | Exclusive letters varied | First generation with an old X on one side |
| --- | --- | --- | --- | --- |
| 4 | 1 | 104 | 2 | 2 |
| 8 | 2 | 1,734 | 4 | 3 |
| 16 | 4 | 14,278 | 5 | 5 |

Putting the displayed knots back gives two matched lists of identical constraints. The program checks a concrete exchange of their complete names and private claims. Since the remainder permits every setting of the exclusive names just tested, the exchange preserves the full table. Restriction gives the same symmetry at every shallower generation. At the next generation only X has acquired a name from O besides the common finishing name. Even while ignoring tags, test 1 now identifies X.

## Reproducible checks and limits

| T | Written knots in the two starts | Last exchangeable generation | First distinguishing generation | Reason |
| --- | --- | --- | --- | --- |
| 4 | 129, 130 | 1 | 2 | Earlier product |
| 8 | 279, 280 | 2 | 3 | Earlier product |
| 16 | 505, 506 | 4 | 5 | Earlier product |
| 32 | 1,075, 1,076 | 4 | 5 | Forced letter |
| 64 | 1,949, 1,950 | 8 | 9 | Forced letter |
| 128 | 4,199, 4,200 | 16 | 17 | Forced letter |

[Certificate](boundary.json) · [Literal checker](boundary.py). All prefixes were read through 16. At larger sizes the inherited legal writer generated the prefix, the actual unordered reader recovered the unique assignment and offers, and the last four writes were checked individually in both orders. For 32 through 128 the solver checked both signs of the displayed old word, both possible letters on every exclusive name, and a swapped assignment at the preceding generation. At 128 there were 66 exclusive names per side. The all-word result there comes from the proof, not enumeration. At the smaller sizes the full boundary counts are exhaustive as described above.

The two pilots took 0.42 and 0.21 seconds. An initial check at 16 caught the use of G at 4 outside the displayed histories. The final certificate includes that name. The complete check ran in 21.29 seconds under a 768 MiB limit, with a peak of 31.1 MiB.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/CANDIDATE-BINDINGS-20261211-001/boundary.py 7
```
