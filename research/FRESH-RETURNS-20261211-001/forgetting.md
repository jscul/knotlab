# What remains when the two shared distinctions are forgotten?

This is the projection in the [supplement](without_the_pair.md). It concerns triples of signals and the five signals at one selected meeting, in the same single-write histories. The general projection argument also tells us which old dependencies the measurement could possibly detect.

## Any set of signals, including the entire family

The signals here are the third names of completed primary blocks, including the five seeds. The private names e,d are forgotten, even where their value can be inferred. Fix a and initially let b differ from it. A seed permits either signal value. In an advance from c to r, e can take the value opposite c, then d the value opposite a. All three knots hold whatever c and r are. For a meeting from c,f to r, the first knot forces d to equal a if c and f both differ from a. The second then requires r to differ from a. In every other input case d can differ from a, freeing r. A physical deletion of either meeting knot removes this requirement.

Thus, for a given letter a, the set of signals differing from it must contain the output of each intact binary meeting whose two inputs it contains. This is also sufficient, since the private choices can be made separately. The case a=b adds no possible assignments of signals. Keep a, change b and rechoose the private names in advances, leaving the binary meetings alone. The same calculation holds after erasing ordinary knots on the frozen roster. It does not impose new seeds as part of this reading.

For a partial word, take the signals assigned the letter opposite a and repeatedly include every required binary output. The word extends for that a exactly when this never includes a signal assigned a. Indeed take precisely this least set to differ from a. Even for an endless history each included output has a finite derivation. The projected word fails exactly if both choices of a fail.

**Consequence for the interpretation.** Once the shared pair is forgotten, deleting even all advance knots or all seed knots on the frozen roster leaves every signal-only reading unchanged. The binary meetings use only equal counts. The choice of a can still relate readings at different counts. There is no later production to infer from that choice. In particular a five-signal relation which survives forgetting the pair cannot by itself certify dependence across successive returns.

## Four signals always admit every word

If a letter occurs at most once, choose a to be the other letter. No meeting takes a signal twice. With at most one signal in the initial set no other signal is forced. This proves all cases on at most four names except two of each letter. In that case take the two that include the latest born of the four and make that pair differ from a. Each new output in the closure of the pair comes strictly after both first members. The first new output must use both, and every later new output must either use both or use some newer output. It follows that neither remaining specified signal can enter the set. This proves the claim for every fair order and every subcollection of recorded binary meetings. The fresh-output hypothesis is essential to the argument.

## The first possible size

At a selected index write the names in the order V,Y,X,P,Q, where Y arrives, X is the new product, and the two meetings are V,Y → X and X,P → Q. The word 00110 forces the common letter a to be 0 by the first meeting and 1 by the second. Complementation gives 11001. Each four-name projection is full by the preceding argument. The local five-name proof and the direct check are in the [word study](logic/proof.md). There is a common solution with finite changes. The result is about the five **signals only**. It is compatible with three-name knots that include a,b and with the actual written three-name knots containing private names.

This five-name fact has a different arity from any one of the constituent readings. It requires its two local meetings. The test of a product needed by the next return has a different dependence, read on the triples that retain the shared pair. The two conclusions must not be combined into a claim of increasing arity at every return.

### Independent check of the four-name step

The [short enumeration](forgetting_check.py) assigns each new signal either no binary producer or one pair of earlier inputs. It checks the projected relation by intersecting masks of admitted words for either value of a, independently of the least-closure calculation. It tried every list on four to seven signals, in birth order. On seven, all 5,519,360 tests on four named positions across 9,856 lists passed. Of the 56 lists on five signals, nine lost some word on the whole. These are exhaustive counts for the ordered list test, with no claim about frequencies in growth. The small check through six took 0.004 seconds and the replay through seven took 0.13 seconds. [Counts](forgetting_check.json). Reproduce with `python3 -B research/FRESH-RETURNS-20261211-001/forgetting_check.py 7`.
