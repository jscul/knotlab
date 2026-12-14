# Recursive orientation masks for three physical payments

The recursive first-input substitution gives the exact existence of a
missing word after three retained payments, with or without a required
two-name flip. The result is an existence test for one specified watch
at a time. The test uses the original missing relation and the span of
the three paid masks and the watch mask.

## Why the old masks suffice

Assign each old name its own unit mask. When a payment creates a six,
give each of its new names the mask of the first paid input, using
the substitution already recorded if that input was itself issued.
A pair contributes the sum modulo two of its members' masks.

Reverse the three payments in order. At a payment on inputs $a,b$
with receipt $W$, let $\delta_W$ be the sum of the changes of the
six receipt bits from their base values. We can orient the two old
fillings by a bit $e$, putting
$$
\delta_a=\delta_W+e,\qquad \delta_b=e .
$$
The requirement that the paid pair sum be one plus the receipt sum is
then preserved, and the two values of $e$ give both old fillings.
This pushes each receipt change back to the first input, while the
payment's orientation bit pushes back a flip of both inputs. A
proposed watch contributes one more independent bit. Repeating the
substitution sends all those bits to exactly the stated span on the
original names. Every physical watch therefore requires one original
word whose entire translate by this span is in the old missing
relation. The same argument with a zero watch mask treats payment
legality. [Physical two-completion rule](../../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

For the converse, take such an original word and choose each receipt's
base values in forward order. Its required parity is fixed by its
inputs' base values. The orientation formula fixes the changes on its
six positions across every reverse branch, independently of the base
values. Two positions with identical changes can be given opposite
base letters. They then stay opposite on every branch. One of the four
other positions can set the required base parity.

The third receipt has only the watch to vary its slots. The second
receipt can supply at most two slots to the last payment and at most
two to the watch. Both therefore have at least two slots with zero
change. For the first receipt the following cases exhaust the possibilities.

- If at most four positions can change, take two unchanged positions.
- If the watch uses two surviving positions from the first receipt,
  take those two. Each changes only with the watch.
- Otherwise, five varying positions require that both later payments
  double inside the first receipt and that the watch use one surviving
  position of that receipt. The other watch position can belong to
  the second or third receipt, or to neither. Since the third payment
  uses two names from the first receipt, it does not affect the second
  receipt's parity. The watch can therefore change the parity of at
  most one of the two later receipts. For the other double, both
  inputs change together on every branch. Take that double's two
  inputs as the opposite pair.

These choices give a mixed six of the required base parity at every
payment. The old word test then supplies all the required original
words under the reverse orientations. The fixed opposite pair can
depend on the proposed watch. Both letters of that pair can change
together without losing mixing.

## Physical comparison

Use the four actual prepayment tables obtained by the undivided
moves from the prepared twenty-two. For each table take five
three-payment tapes. They include two consecutive doubles in the
first receipt, a double in the second receipt, a cross from the
second receipt back into the first, a second payment crossing out of
the first receipt, and a third payment in a part just separated by a
losing second payment. [Source census](../check.md)

The old mask test uses a literal binary list of missing words. The
comparison applies each physical payment to the full missing relation
by cofactoring the two paid inputs and fitting the new receipt
parity. It then checks two-name support directly on the resulting
decision diagram. Before each payment and after the last one it
compares every named pair, including pairs between separate parts.
Neither evaluator imports price code. For every proposed pair the
audit also computes the old masks by sending independent symbolic
change bits backwards, and checks equality with the recursive
first-input masks. [Checker](check.py)

The second comparison leaves out only 35 while retaining the three
payments and their physical names. At the initial cut the exterior
conditions on the twenty-two depend only on its total parity. The
checker proves this by factoring the full omitted relation at each
of the two parities. Every backward orientation in a watch has the
same total parity on the original twenty-two. It can therefore
extend at one common exterior assignment. This justifies the
projected omitted table used in the exact comparison.

All **62,080** pair tests agreed over the 20 tapes and both
histories. This includes **22,440** pair tests after the third
payment. Seven tapes give different final menus in the actual and
omitted histories. Full physical replay from the eight-name seed
confirms a watch on each side of one such difference. Removing the
last payment's orientation from the mask test gives **72** false
offers on the actual tapes. The audit explicitly lifts an old
witness for each of the opposite-pair cases it encounters and checks
every original word in that lift. [Exact results and lift receipts](results.json)

The tight one-tape pilot took 2.63 s at 65 MiB. The full comparison
took 29.43 s at 70 MiB under a 1 GiB cap.

~~~sh
set -eo pipefail
part=research/PAYING-TWENTY-TWO-20261214-001/reaches/triple
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 75s \
  .venv/bin/python -B "$part/check.py" --pilot >/dev/null
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 140s \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
~~~
