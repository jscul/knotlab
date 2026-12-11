# Words and finite changes in the shared-pair construction

## Standard statement

In the construction of the [instrument](../instrument.md), let a signal's
reading be the words on its ordered names `(a,b,c)`, with every other
distinction quantified away. Every written knot extends every previously
allowed assignment. In an assembled pattern, even after one selected
physical deletion, a signal has the six mixed words exactly if it is made
by the remaining seed and producer rules. Otherwise it has all eight
words. At one common solution every actual distinction can be flipped by
a finite change, including the two names shared throughout. These
statements hold for finite pieces and an endless assembly of the stated
templates. The assembly order and the ancestry of particular products
are separate parts of the study.

## Nearest known result

The [preceding study](../../ESSENTIAL-RETURNS-20261211-001/logic/proof.md)
gave the physical deletion argument in a medium supplied in advance.
Here each new knot names one fresh distinction. The word proof uses two
shared names and the actual fresh writes. No three-part assumption is
required.

## Every old assignment extends

Each individual write is a not-all-equal rule on two previously named
distinctions and a new one. If the old values agree, give the new name the
opposite value. If they differ, either value works. No other constraint
is added in that write. Applying this argument to every next write
extends an assignment to the rest of a finite or endless sequence.
An assignment on the five seeds satisfies those seeds exactly when it
extends to the original assembled pattern. It has the same projection
after an omission that keeps the seed knots, even with all later writes
still present.

## The producer relations

Fix a previous assignment and write `s` for the value of `a`.
An advance has the knots `(a,b,e)`, `(c,e,d)` and `(d,a,r)`.
If `a=b=s`, then `e=1−s`. If also `c=1−s`, the middle knot
forces `d=s`, so the last knot forces `r=1−s`. For `c=s`,
the middle knot permits `d=1−s` and both values of `r`. When
`a,b` differ, choose `e=1−c` and `d=1−s`. Either `r` is
allowed.

A meeting has the knots `(c,f,d)` and `(d,a,r)`. With the previous
assignment fixed, it forces `r=1−s` exactly when `c=f=1−s`. Then
`d=s` is forced in the first knot. Otherwise choose `d=1−s` to
allow both values of `r`. In particular a meeting can force `r`
when `a,b` differ and both old inputs have value `1−s`. The
reading of `(a,b,r)` still admits both values of `r` for each
assignment where `a,b` differ, as proved below.

Omitting either knot that contains `d` removes the producer condition
on `r`. When the earlier knot is omitted, choose `d=1−s` to
satisfy the last knot for either `r`. When the last knot is omitted,
choose `d` for the earlier knot and let `r` take the indicated value
independently. For a meeting this deletes exactly one of its two written
knots. The other one still has its original names. The same argument
allows either of the two `d` knots of an advance to be omitted while
keeping the helper knot `(a,b,e)`.

## Exact signal readings with later writes in place

Start the least closure with the five seed signals. Include an advance
with made input and a meeting with both inputs made. Leave out the
producer rule from which a `d` knot was omitted. A made signal in
this closure is forced to `1−s` when `a=b=s`, by the seed and
producer calculations. For the converse, set `a=b=s`, all made
signals to `1−s` and all other signals to `s`. At every intact
advance use `e=1−s` and at every intact producer use `d=s` when
its input condition holds and `d=1−s` otherwise. At a weakened
producer use the preceding local completion. These choices give an
allowed state on every written knot at once, including those paid for
before the omission whose inputs subsequently cease to be made. It
realizes the prescribed all-equal word on every unmade signal at once.
Use both choices of `s` to get both words.

When `a,b` differ, the common solution and its complement below
give each orientation of `(a,b)`. Each signal flips alone at the
common solution. Complementing this flipped solution and the original
one gives both values at the other orientation. A made `(a,b,r)`
therefore has exactly the six mixed words. It is constrained as a
whole, every proper projection is free and some state is allowed
(K1–K3). An unmade signal still has the six mixed words and gains both
all-equal words, so it fails K1. The proof classifies individual
readings and gives a joint witness for the all-equal words on the
unmade signals.

With both inputs of a meeting still made, a one-clause omission can
expose just one all-equal output word. For output letter `s`,
`a=b=r=s` forces `d=1−s` in the last knot, so the first knot
would have word `(1−s,1−s,1−s)`. If weakening the last knot
instead, the intact first knot forces `d=s`, so the last knot would
have word `(s,s,s)`. Erasing the clause rejecting one of those words
permits its corresponding orientation only. The intact complementary
clause forbids the other orientation.

## One common solution supplies finite changes

Set `a=0`, `b=1`, every signal and helper `e` to zero and
every `d` to one. Every seed, helper, first private knot and last
private knot then has a mixed word.

- Flip `a` alone. Each seed and helper has the word `110` and
  each last knot `110` in the order `(d,a,r)`.
- Flip `b` by also flipping `a`. Each seed and helper has the
  word `100`, and the same last knots are still mixed. These two
  witnesses can touch unboundedly many knots by changing only the one
  or two shared distinctions.
- Flip any signal or helper alone. A first knot has its original
  `d=1` and at least one of its two distinct inputs still zero.
  A last knot keeps `d=1,a=0`, and a seed or helper knot keeps
  `a=0,b=1`.
- To flip the `d` of an advance, also flip its private `e` and
  its output `r`. Its own first and last constraints hold. Outside
  that advance the effect is that of flipping its output alone.
- To flip the `d` of a meeting, also flip one input and its output.
  Its first and last knots are mixed. In any other meeting the two
  flipped signals would be a problem only if the other meeting
  consumes exactly that pair. Choose the old carrier for either
  product meeting, giving kinds `{A,B}`. At the four return meetings
  in their stated order, choose their first inputs, giving
  `{Gₑ,Pₑ}`, `{Xₑ,Qₑ}`, `{Qₑ,Rₑ}` and `{Rₑ,V}`.
  None of these unordered pairs is an input pair anywhere in the
  roster. An advance reads one signal and its own helper, so cannot
  read both flipped signals. The three flips therefore suffice.

All of these witnesses are allowed before an omission and survive when
constraints are removed. They prove the finite-change source test at
one common solution. They also check the six mixed words on every
written physical triple in the entire assembly. For a seed or helper,
use the common solution, the single flip of `a` and the single
flip of its third distinction. For a first private knot, flip each
input separately. For a last knot, flip `a` or `r` separately.
Each group has three mixed words and their complements give the other
three. Every surviving written knot still forbids both all-equal words.

## What the shared names do

The common pair supplies the same test `a=b` to every signal. In
that sector, implications run through the shared names. For a single
made signal the result cannot be an intersection of pair relations on
`a,b,r`: all three pair projections are full, while the triple
excludes two words. A pairwise common hub on those three visible names
would leave some proper projection constrained. Also, with `d`
quantified away and `a` fixed, the isolated meeting allows all
triples of `(c,f,r)` except the one with both inputs `1−a` and
the output `a`. Its effect in that sector uses both inputs.

The shared pair is still part of the supplied construction. In the
whole assembly the relation on three distinct signals with `a,b`
forgotten is full: the common solution, the three one-signal flips and
their complements give all eight words. So the tests on signal triples
`(a,b,r)` and on written knots establish neither a contact among
three signal names by themselves nor independently sourced recurrences
for the shared pair. No result here turns the claimed targets and fair
completion records into distinctions the knots can themselves read.

## Five signals after forgetting the shared pair

Use the [supplement's reading](../without_the_pair.md) on the five
ordered signals `V,Y,X,P,Q` at a selected product. Its two completed
meetings are `V,Y → X` and `X,P → Q`. The incoming `Y` is
seeded or supplied by an advance, `V` is supplied by an advance, and
the only producer of `P` is `G,V → P` with `G` an unmeasured
seed or advance. These are facts about the selected lineage. The
word argument applies whenever these completed producers occur.

In the sector `a≠b` fix the value of `a` and let `D` contain
exactly the signals with value `1−a`. Advances can realize either
output and the seeds impose no restriction in this sector. The
producer calculation shows that each binary meeting requires `D`
to contain the output if it contains both inputs. Conversely such a
closed set gives an assignment on the whole assembled pattern. Use
the local helper and private completions at each gate. To allow a
requested word, start the closure from just the measured signals
assigned to `D` and check that the closure avoids those assigned
its complement.

No rule can add the unmeasured `G` to this closure. Its writing
history is made of seeds and advances, and there is no binary
producer for its kind. Thus no binary rule can newly add `V,Y,P`
among the five. The completed meetings for `X,Q` are their
one producers, so no other binary rule can newly add either of them.
It follows that for fixed `a` this reading fails exactly when

```text
V=Y=1−a and X=a, or
X=P=1−a and Q=a.
```

For both assignments of `a` to fail, one meeting must reject one
assignment and the other reject its complement. The only such words
on `(V,Y,X,P,Q)` are `00110` and `11001`. The same two
exclusions follow directly from the two physical producers for
any assignment of `a`, including when `a=b`. Every other word
extends in the already sufficient `a≠b` sector. Thus the whole
reading has 30 words. Forgetting any one of its five names leaves
every word, since the two forbidden words differ at every place.
This is a genuine K1–K3 reading on the five signals with a common
finite-change source. It does not depend on keeping either shared
name in the measured set. Complementing the letters at `X` and
`P` sends the two excluded words to the all-equal words, giving the
not-all-equal relation on five distinctions in that recoding.

More generally every reading of at most four signals is full. If
one of the two letters is used fewer than twice in the requested
word, choose `1−a` equal to that letter. The initial `D` has
fewer than two signals and no binary producer can add anything.
The remaining case uses two zeros and two ones. If both choices of
`a` failed, the closure of the two zeros would have to reach one
of the observed ones later in the assembly than both zeros. The
closure of the two ones would have to reach one of the observed
zeros later than both ones. These strictly later positions cannot
coexist. The fresh target appears after its two inputs, giving the
strict comparison at any first derived observation.

Omitting either physical knot of either of the two local meetings
leaves one binary condition on the five names. Every word now
extends under some choice of `a`: if the remaining meeting has
equal inputs, set `a` to their letter. Omitting a different
written knot keeps both local exclusions. All the originally
allowed words still extend because the new system only has fewer
constraints. In particular the five-name reading remains at a later
index when a selected earlier omission stops its pulse from being
made, as long as the two later producers remain physically present.
This tests a wider reading of the existing program. The shared names,
roles and rule for which targets are written are still supplied.

## Finite replay

The [checker](check.py) tests every prior assignment in the two local
write patterns and every five-seed word in the finite assembled piece.
The separate allowed-state solver checks every signal and written
physical triple through 17 comparisons on a piece with 71 signals and
189 knots. It also checks the 1,365 readings of four among the 15 measured
signals and the finite-change witnesses for all 191 actual distinctions.
The largest support has three changes.

The whole-piece solver and the canonical `knotlab check` on the raw
local clauses agree on the five-name reading at all three tested guide
indices. At `i=1,2,4`, the intact reading has 30 words and passes
K1–K3. Each of the four possible local single-knot omissions gives
32 words and fails only K1. Either single-knot omission of the first
product leaves only pulse 1 made and keeps exactly 30 words at both
later guide indices. Restoring the next pulse alone gives pulses 1 and
2, and restoring the product instead gives pulses 1, 2 and 4. The
matching omissions of a different productive meeting and of an
unrelated advance keep all three five-name readings.

A local raw comparison gives six words at an intact binary output,
eight with one knot omitted, and seven with only one clause omitted.
An intact rival producer restores the six-word restriction even when
the selected producer is broken. This last test shares an existing
output with a second producer and serves as the comparison relation for
the fresh rule. It illustrates why a single selected producer by itself
cannot establish necessity against rivals.

Run from the repository root to reproduce the [recorded words and
controls](checks.json).

```sh
PYTHONPATH=tools .venv/bin/python -B research/FRESH-RETURNS-20261211-001/logic/check.py
```
