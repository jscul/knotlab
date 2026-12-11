# The full set of allowed states tells which knots were written

**Claim.** On any finite intact prefix of the [rule with one reusable helper](instrument.md), the set of allowed assignments on all its named distinctions determines the entire set of written knots. No chronological order or roles are needed. The rule can therefore compute the same offers given only the names and the allowed states. The statement compares prefixes of this rule. Adding redundant constraints to a different presentation can give the same states.

The [design](states_design.md) explains why the earlier classification with at most two occurrences of a name does not suffice. We prove the present claim directly. All variables are Boolean. A knot forbids its three letters to agree.

## The test

For a name x, mark each allowed state in which changing just x is allowed. Ask whether the marked states are **exactly** the states where y and z differ, for some two other distinct names y,z. We will show that this happens precisely when x occurs once. Its only knot then has partners y,z. Remove x by projecting the relation onto all other names, set aside this one recovered knot and repeat. Finish with the last triple.

An occurrence once clearly gives the test. The work is to exclude a name used more than once and to check what remains after a removal. The proof uses a possible order of writing. The test does not receive it.

## Facts about a fresh write

The first two names are free, and all subsequent names are introduced one at a time by a knot on two old ones. Any state extends. More precisely:

1. Every pair admits every word. For an old pair this persists. For an old name and a new one, first put the parents of the new name opposite, which is possible by induction. Complement the old state as needed to give the chosen old name its desired value. Either new value is then available.
2. Each x can change alone in some state. At birth use opposite parents. Two old assignments differing only at x extend with the same new value: if a parent is x choose the opposite of the other parent, and otherwise use any common allowed value. The same applies to either of the first two names.
3. Once x has appeared in a knot there is also a state where x cannot change alone. At its introduction set its parents equal. For either of the first two names use the first knot with the other two letters equal. Extend the witness. A failure to change x alone cannot be repaired by more constraints.
4. No different pairs have identical tests of inequality on all states. Take a name in exactly one of the two pairs. Arrange for it to change alone by the second fact. One inequality changes and the other stays fixed. Thus the partners of a name used once are unique.

## A name used twice or more cannot pass

Fix such an x and take its **last** written knot, (x,w,t), where t is fresh. There is an earlier knot using x. All later knots omit x. Hence whether x can change alone in any assignment is settled just after this last knot. Subsequent assignments can be varied freely subject to their own knots without affecting that verdict.

In the preceding prefix choose a state where x can change alone. Of its two versions choose the one with x different from w. Now t can have either value. Choosing t=w prevents changing x, whereas choosing t=x still permits it. These versions, differing only at t, can be extended with all later names identical by fact 2. So any pair detecting whether x can change must contain t. Its other member q cannot be later than t: a later q could change alone in some state without affecting x's verdict. Thus q is already present before the last knot.

If x is already unable to change in some earlier state with x different from w, either value of t is possible in that state and x remains unable to change. This contradicts the proposed test using t and q. This observation covers two types of last knot.

* **Another initial knot.** Here x and w are the common names. Set them different and let an earlier third equal w. That earlier knot already prevents the change.
* **A finish.** The pair is a and a private d. Before the finish take a=0, b=1, every signal and the helper 0, and every private name 1. Then d cannot change, by its claim on two zeros. This handles x=d. For x=a change one of the initial thirds to 1. Its knot now prevents a from changing. Every claim still has at least one input 0, with private name 1. All existing finishes are mixed. In either case x differs from w.

The remaining case is a **claim**, with x,w two signals or a signal and the helper. In the same assignment just used, both are zero and either can change alone. Flip first one, and in a separate state flip just the other. In both states x differs from w, so t=w is allowed and prevents changing x. The proposed test demands q=w in each state. Since w has changed between the states, and q cannot be x, the name q must be w itself. But by fact 3 an earlier state already prevents changing x. Set t opposite w, which is always legal. The pair t,w differs while x remains unable to change. This last contradiction excludes all cases.

## Why it repeats

Keep the original order only as a witness. Maintain that each surviving name after the common pair still has its introduction, and that each remaining knot has its two earlier inputs. If any operation beyond the initial knots remains, the earliest such operation must be a claim using two distinct surviving initial thirds. A finish needs its claim. Thus at least two initial knots remain and each common name occurs more than once. Every other name used just once occurs in its introduction and is used nowhere later. Removing it and its knot leaves a sequence of the same three forms, possibly with fewer initial thirds and with unfinished claims. If there is only one initial knot left, a first claim would require two different initial thirds, so only that knot remains. A finish necessarily retains its claim. The argument used only these facts and the different inputs to each claim, so it still applies after every removal, even when this shortened list is not a reachable prefix. Projection is exact because the removed name occurs only once and its value can always be chosen. There is always a name used once, for example the last fresh name.

Consequently each legal removal recovers a real knot and the same full list is recovered in every removal order. Apply the [unordered reader](parse/proof.md) to that list. It needs no distinction to have a fixed letter. There is no assumption that merely listing all implied three-name readings would work. Already a finished advance makes a further implied reading on a,b and its output. Counting that as another written knot would give a different list with the same allowed states. The promise of an intact prefix matters.

This is an exact determination result on complete named states. It does not bound the cost of obtaining the states, reconstruct damaged lists, recover a chronology, or infer the chosen law from its products. The [primary-signal reading](logic/proof.md) forgets more than this test can afford to forget.

## Small checks of the whole procedure

The [finite check](states/check.py) tested all candidate partners at all 27 distinct prefixes on two histories. It followed 404 possible choices of a name to forget on the smaller interleaving, reaching 140 distinct projected tables. Adding an implied triple left the table fixed and changed which names occurred just once. Hiding e and the private name of one advance made the two different starting inputs indistinguishable. The latter table was also that of a different six-knot start. [Results](states/checks.json)

The [combined check](state_offers.py) takes a named table, reconstructs the knots and passes only those knots to the growth reader. It then compares with the direct reading of the original list. One write beyond the two completed meetings gives 23 names, 53,922 allowed states and 21 knots. Both readings gave the same four remaining assignments and eight legal pairs. [Results](state_offers.json)

Run from the study directory with Python 3. The smoke test for the table check took 0.002 seconds. Its full run took 0.51 seconds. The combined check took 0.02 seconds on a small input and 0.38 seconds through 23 names. Both ran under a 1 GiB cap.

```sh
python3 -B states/check.py
python3 -B state_offers.py
```
